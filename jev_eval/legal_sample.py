"""Seeded sampling of public US federal appellate passages for the legal fidelity contract (v2).

Local to the CourtListener REST API (token from ~/.config/courtlistener/token, mode 600). No Jev calls, no model calls.

Frozen procedure (LEGAL-CONTRACT-v2 §2, §3.2):
  1. Courts: ca1-ca11, cadc, cafc. Dates: filed 2015-01-01 to 2025-12-31.
  2. Candidates: CourtListener search, type=o, one query per court (dispositional phrases), page size 20.
     Candidate list is written to data/legal/candidates.jsonl and its sha256 recorded before sampling.
  3. Sampling: random.Random(20261014); shuffle the sorted candidate ids; take opinions in that order.
  4. Passage: one paragraph per opinion, 300-900 characters, containing a disposition word
     (granted|denied|affirmed|reversed|dismissed|remanded) for T1, or a party role plus a motion/appeal verb
     for T3. Headers, captions and footnote markers are rejected.
  5. Output: data/legal/sources/passages.jsonl (one row per passage, with opinion id, URL, retrieval date, sha256 of raw text).

Usage (repo root):  python3 -m jev_eval.legal_sample
"""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import random
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from jev_eval.analyze import DATA

BASE = "https://www.courtlistener.com/api/rest/v4"
TOKEN_FILE = Path.home() / ".config" / "courtlistener" / "token"
COURTS = ["ca1", "ca2", "ca3", "ca4", "ca5", "ca6", "ca7", "ca8", "ca9", "ca10", "ca11", "cadc", "cafc"]
QUERY = '"motion to dismiss" granted OR denied OR affirmed OR reversed OR remanded'
SEED = 20261014
DISPOSITION = re.compile(r"\b(granted|denied|affirmed|reversed|dismissed|remanded)\b")
PARTY_ROLE = re.compile(r"\b(Plaintiff|Defendant|Appellant|Appellee|Petitioner|Respondent)s?\b")
MOTION_VERB = re.compile(r"\b(moved|filed|appealed|sought|argued|petitioned)\b")
HEADER_MARKERS = re.compile(r"NOT FOR PUBLICATION|UNITED STATES COURT OF APPEALS|FILED|Argued|Submitted", re.I)


def _token() -> str:
    return TOKEN_FILE.read_text().strip()


def _get(url: str) -> dict:
    """GET with a fixed pause between calls and backoff on HTTP 429 (CourtListener rate limit)."""
    req = urllib.request.Request(url, headers={"Authorization": f"Token {_token()}"})
    for attempt in range(8):
        time.sleep(4)
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code != 429:
                raise
            # Token quota is 50 requests/hour; honour the server's Retry-After instead of guessing.
            wait = int(e.headers.get("retry-after", "60")) + 5
            time.sleep(min(wait, 3700))
    raise RuntimeError(f"rate limited after retries: {url[:120]}")


def candidates() -> list[dict]:
    rows = []
    for court in COURTS:
        params = urllib.parse.urlencode({
            "q": QUERY, "type": "o", "court": court,
            "filed_after": "2015-01-01", "filed_before": "2025-12-31", "page_size": 20,
        })
        data = _get(f"{BASE}/search/?{params}")
        for r in data.get("results", []):
            for o in r.get("opinions", []):
                rows.append({"court": court, "opinion_id": o["id"], "case": r.get("caseName"), "date": r.get("dateFiled")})
    seen, unique = set(), []
    for r in sorted(rows, key=lambda x: x["opinion_id"]):
        if r["opinion_id"] not in seen:
            seen.add(r["opinion_id"])
            unique.append(r)
    return unique


def paragraphs(text: str) -> list[str]:
    out = []
    for p in re.split(r"\n\s*\n", text):
        p = " ".join(p.split())
        if 300 <= len(p) <= 900 and not HEADER_MARKERS.search(p):
            out.append(p)
    return out


def pick(text: str, task: str, rng: random.Random) -> str | None:
    cands = [p for p in paragraphs(text)]
    if task == "T1":
        cands = [p for p in cands if DISPOSITION.search(p)]
    else:
        cands = [p for p in cands if PARTY_ROLE.search(p) and MOTION_VERB.search(p)]
    return rng.choice(cands) if cands else None


def main() -> None:
    cand_path = DATA / "legal" / "candidates.jsonl"
    cand_path.parent.mkdir(parents=True, exist_ok=True)
    if cand_path.exists():  # frozen candidate list: reuse, do not re-search
        cands = [json.loads(l) for l in cand_path.read_text(encoding="utf-8").splitlines() if l.strip()]
    else:
        cands = candidates()
        cand_path.write_text("\n".join(json.dumps(c, ensure_ascii=False) for c in cands) + "\n", encoding="utf-8")
    cand_sha = hashlib.sha256(cand_path.read_bytes()).hexdigest()
    print(f"candidates={len(cands)} sha256={cand_sha}")

    rng = random.Random(SEED)
    order = [c["opinion_id"] for c in cands]
    rng.shuffle(order)
    by_id = {c["opinion_id"]: c for c in cands}

    # Incremental and resumable: every accepted passage is appended at once, and reruns skip done opinions.
    src = DATA / "legal" / "sources"
    src.mkdir(parents=True, exist_ok=True)
    out_path = src / "passages.jsonl"
    done_rows = [json.loads(l) for l in out_path.read_text(encoding="utf-8").splitlines() if l.strip()] if out_path.exists() else []
    need = {"T1": 80, "T3": 40}
    for r in done_rows:
        need[r["task"]] -= 1
    done_ids = {r["opinion_id"] for r in done_rows}
    today = dt.date.today().isoformat()
    print(f"resume: have={len(done_rows)} need={need}", flush=True)

    fetched = 0
    for oid in order:
        if all(v <= 0 for v in need.values()):
            break
        if oid in done_ids:
            continue
        op = _get(f"{BASE}/opinions/{oid}/?fields=id,plain_text")
        fetched += 1
        text = op.get("plain_text") or ""
        if not text:
            continue
        for task in ("T1", "T3"):
            if need[task] <= 0:
                continue
            para = pick(text, task, rng)
            if para:
                row = {
                    "task": task, "opinion_id": oid, "court": by_id[oid]["court"], "case": by_id[oid]["case"],
                    "date_filed": by_id[oid]["date"], "source_url": f"https://www.courtlistener.com/opinion/{oid}/",
                    "retrieved": today, "raw_sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
                    "passage": para,
                }
                with out_path.open("a", encoding="utf-8") as fh:
                    fh.write(json.dumps(row, ensure_ascii=False) + "\n")
                done_ids.add(oid)
                need[task] -= 1
                print(f"accepted {task} {oid} need={need} fetched={fetched}", flush=True)
                break
    print(f"finished: need={need} fetched_this_run={fetched}", flush=True)


if __name__ == "__main__":
    main()
