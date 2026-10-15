"""Seeded passage sampling from COLD Cases (offline) for LEGAL-CONTRACT-v2. Replaces legal_sample.py.

Why: the CourtListener REST token is capped at 50 requests/hour and 125/day, which made per-opinion fetching
unworkable. COLD Cases is Harvard LIL's CC0 reformatting of CourtListener's own bulk data, pinned here to a fixed
dataset revision, so after one shard download nothing is rate-limited and every step is reproducible offline.

Frozen procedure:
  Source    harvard-lil/cold-cases @ 5d8d0d8457ef63b6463af9737da21d3badd924ad, shards 11 and 9 of 32
            (first two distinct draws of random.Random(20261014).randrange(32)); shard 9 added when shard 11 alone
            could not fill T3 under the stricter actor rule. sha256 of each shard recorded at run time.
  Filter    court_type == "F" (federal appellate), the 13 circuits only (Supreme Court excluded),
            precedential_status == "Published", date_filed 2000-01-01..2023-12-31 (briefly widened to 1980 while a header-filter bug starved T3; reverted),
            majority opinion text only (types 010combined, 015unamimous, 020lead).
  Order     decision ids sorted, then shuffled with random.Random(20261014).
  Passage   one paragraph per decision, 300-900 characters, no header/caption/footnote markers, no running
            page headers, no line-break hyphenation, not a footnote or citation list, at least two sentences.
            T1: contains a disposition word.  T3: two distinct party roles, one of which is the subject of a
            motion/appeal verb in the same sentence. No footnote reference digits. Inline citations are kept as source text.
            T1 and T3 never share a decision. Quotas: T1 80, T3 40.

Usage (no repo imports; run isolated, pass paths):
  /tmp/legal-venv/bin/python -I jev_eval/legal_sample_cold.py <out passages.jsonl> 11:<shard11.parquet> 9:<shard9.parquet>
"""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import random
import re
import sys
from collections import Counter

import pyarrow.parquet as pq

DATASET = "harvard-lil/cold-cases"
REVISION = "5d8d0d8457ef63b6463af9737da21d3badd924ad"
SHARD_INDICES = (11, 9)  # random.Random(20261014): first two distinct draws of randrange(32)
SEED = 20261014
CIRCUITS = {
    "First Circuit", "Second Circuit", "Third Circuit", "Fourth Circuit", "Fifth Circuit", "Sixth Circuit",
    "Seventh Circuit", "Eighth Circuit", "Ninth Circuit", "Tenth Circuit", "Eleventh Circuit",
    "D.C. Circuit", "Federal Circuit",
}
MAJORITY_TYPES = {"010combined", "015unamimous", "020lead"}
QUOTA = {"T1": 80, "T3": 40}
RESERVE = {"T1": 10, "T3": 20}  # continues the same seeded order after QUOTA fills; used only for logged replacements
DISPOSITION = re.compile(r"\b(granted|denied|affirmed|reversed|dismissed|remanded|vacated)\b")
PARTY_ROLES = re.compile(r"\b(plaintiff|defendant|appellant|appellee|petitioner|respondent)s?\b", re.I)
MOTION_VERB = re.compile(r"\b(moved|filed|appealed|sought|petitioned)\b")
# Case-sensitive on purpose: a case-insensitive "FILED|Argued|Submitted|Counsel" rejected every paragraph containing
# the ordinary words "filed", "argued", "submitted" or "counsel" (bug found 2026-10-14, fixed before any writer call).
HEADER_MARKERS = re.compile(
    r"NOT FOR PUBLICATION|UNITED STATES COURT OF APPEALS|\bFILED\b|Argued and Submitted|ARGUED|SUBMITTED|Before:|"
    r"\*\d|\[\d+\]|"
    # Caption, panel, author and counsel blocks (G4 hand-check 2026-10-14 found these in 7 of 10 passages):
    r"\bBefore [A-Z]|Circuit Judges?\b|District Judge\b|\bMEMORANDUM\b|\bPER CURIAM\b|\bOPINION\b|"
    r"\bAttorneys?\b,|With (?:him|her|them) on the|\bargued for\b|\bfor (?:the )?(?:plaintiff|defendant|petitioner|respondent)s?-"
)
CAPS_NAMES = re.compile(r"\b[A-Z]{5,}\b.*\b[A-Z]{5,}\b")  # two all-caps words: judge or party names in a caption
FOOTNOTE_REF = re.compile(r"[a-z.)\"\u201d]\d{1,2}(?=\s|$)")        # "granted.4 For", "(the ABC).1"
ACTOR_ACT = re.compile(r"\b(?:plaintiff|defendant|appellant|appellee|petitioner|respondent)s?\b[^.;]{0,60}?\b(?:moved|filed|appealed|sought|petitioned)\b", re.I)


# Rejected, never repaired, so every passage stays verbatim source text (G4).
RUNNING_HEADER = re.compile(r"\b[A-Z][A-Z.,&'\- ]{2,} [Vv]\. [A-Z][A-Z.,&'\- ]{2,}\b")  # "PLATA V. BROWN"
LINE_HYPHEN = re.compile(r"[a-z][-\u2010\u2011] [a-z]")                                               # "determi- nations"
FOOTNOTE_START = re.compile(r"^(?:\d|(?:[A-Z]|[IVXL]+)\.\s)")                         # "51 Ins.", "7 2.", "C. The Verdict"
REPORTER_CITE = re.compile(r"\b\d{1,4} (?:[A-Z][\w.]*\s?){1,4}\d{1,4}\b")


def prose_ok(p: str) -> bool:
    if not re.match(r"[\"\u201c]?[A-Z]", p):  # must open a sentence, not continue one from a page break
        return False
    if not re.search(r"[.?!][\"\u201d)]?$", p):  # must end a sentence, not stop at a page break
        return False
    if "\u201d" in p and ("\u201c" not in p or p.index("\u201d") < p.index("\u201c")):  # starts inside a quotation
        return False
    if re.search(r"\bPage \d+\b|\bNo\. \d{2}-\d{3,}", p):  # page footer or docket-number line
        return False
    if re.search(r"\bThe panel\b", p):  # Ninth Circuit staff summary ("no part of the opinion")
        return False
    if RUNNING_HEADER.search(p) or LINE_HYPHEN.search(p) or FOOTNOTE_START.match(p) or CAPS_NAMES.search(p) or FOOTNOTE_REF.search(p):
        return False
    if len(REPORTER_CITE.findall(p)) >= 3 or p.count(" v. ") >= 3:
        return False
    return len(re.findall(r"[a-z\)][.?!][\"\u201d]?(?:\s|$)", p)) >= 2  # at least two sentences


def paragraphs(text: str) -> list[str]:
    out = []
    for p in re.split(r"\n\s*\n", text):
        p = " ".join(p.split())
        if 300 <= len(p) <= 900 and not HEADER_MARKERS.search(p) and prose_ok(p):
            out.append(p)
    return out


def eligible(p: str, task: str) -> bool:
    if task == "T1":
        return bool(DISPOSITION.search(p))
    roles = {m.lower().rstrip("s") for m in PARTY_ROLES.findall(p)}
    # Option A: a party role must act (role ... verb in one sentence), and a second distinct role must appear.
    return len(roles) >= 2 and bool(ACTOR_ACT.search(p))


def main(out_path: str, shard_args: list[str]) -> None:
    cols = ["id", "court_type", "court_short_name", "precedential_status", "date_filed", "case_name", "opinions"]
    t, shard_sha = [], {}
    for arg in shard_args:  # "INDEX:PATH"
        idx, path = arg.split(":", 1)
        assert int(idx) in SHARD_INDICES, f"undeclared shard {idx}"
        shard_sha[int(idx)] = hashlib.sha256(open(path, "rb").read()).hexdigest()
        for r in pq.read_table(path, columns=cols).to_pylist():
            r["_shard"] = int(idx)
            t.append(r)
    pool = [
        r for r in t
        if r["court_type"] == "F" and r["court_short_name"] in CIRCUITS and r["precedential_status"] == "Published"
        and r["date_filed"] is not None and dt.date(2000, 1, 1) <= r["date_filed"] <= dt.date(2023, 12, 31)
    ]
    pool.sort(key=lambda r: r["id"])
    rng = random.Random(SEED)
    rng.shuffle(pool)

    today = dt.date.today().isoformat()
    main_need, main_rows = dict(QUOTA), []
    reserve_need, reserve_rows = dict(RESERVE), []
    need, out = main_need, main_rows
    for r in pool:
        if all(v == 0 for v in need.values()):
            if need is reserve_need:
                break
            need, out = reserve_need, reserve_rows  # main set is complete; it is never touched again
        text = "\n\n".join(o.get("opinion_text") or "" for o in (r["opinions"] or []) if o.get("type") in MAJORITY_TYPES)
        paras = paragraphs(text)
        for task in ("T1", "T3"):
            if need[task] == 0:
                continue
            cands = [p for p in paras if eligible(p, task)]
            if cands:
                out.append({
                    "item_id": f"cold:{r['id']}:{task}",
                    "task": task,
                    "decision_id": r["id"],
                    "court": r["court_short_name"],
                    "case": r["case_name"],
                    "date_filed": r["date_filed"].isoformat(),
                    "source": {"dataset": DATASET, "revision": REVISION, "shard_index": r["_shard"], "shard_sha256": shard_sha[r["_shard"]]},
                    "retrieved": today,
                    "opinion_text_sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
                    "passage": rng.choice(cands),
                    **({"reserve": True} if out is reserve_rows else {}),
                })
                need[task] -= 1
                break  # one passage per decision; T1 and T3 never share a decision

    with open(out_path, "w", encoding="utf-8") as fh:
        for row in main_rows:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    with open(out_path.replace(".jsonl", "_reserve.jsonl"), "w", encoding="utf-8") as fh:
        for row in reserve_rows:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(json.dumps({
        "pool_decisions": len(pool),
        "passages": len(main_rows),
        "by_task": Counter(r["task"] for r in main_rows),
        "unmet": main_need,
        "reserve": len(reserve_rows),
        "reserve_by_task": Counter(r["task"] for r in reserve_rows),
        "reserve_unmet": reserve_need,
        "by_court": Counter(r["court"] for r in main_rows).most_common(),
        "shard_sha256": shard_sha,
        "passages_sha256": hashlib.sha256(open(out_path, "rb").read()).hexdigest(),
    }, indent=1, default=str))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
