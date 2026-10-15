"""G3 fixture audit for the legal fidelity fixture. Rules fixed in data/legal/G3-PREDECLARATION.md before this ran.

Usage (repo root):  python3 -m jev_eval.legal_g3
Output:             data/legal/g3-audit.json (and a printed table)
"""

from __future__ import annotations

import json
import re
from collections import defaultdict

from jev_eval.analyze import DATA, auc

LEGAL = DATA / "legal"
BAND = (0.40, 0.60)
STOP = set("""a an the of to in on for and or but by with as at from that this which who whom whose is are was were be been
being it its their his her they them he she we our you your not no did does do had has have will would could should may
must shall can than then so such any all each also into upon under over after before about against""".split())
ROLE_MID = re.compile(r"[a-z,;] (?:The )?(Plaintiff|Defendant|Appellant|Appellee|Petitioner|Respondent)")


def content(s: str) -> set[str]:
    return {w for w in re.findall(r"[a-z]+", s.lower()) if w not in STOP and len(w) > 2}


def jaccard(a: str, b: str) -> float:
    x, y = content(a), content(b)
    return len(x & y) / len(x | y) if x | y else 0.0


def band(v) -> str:
    return "PASS" if v is not None and BAND[0] <= v <= BAND[1] else "FAIL"


def score_auc(rows, f):
    return auc([(f(r), 1 if r["label"] else 0) for r in rows])


def first_party(text: str, a: str, o: str) -> str | None:
    pa = [m.start() for m in re.finditer(re.escape(a), text, re.I)]
    po = [m.start() for m in re.finditer(re.escape(o), text, re.I)]
    if not pa and not po:
        return None
    if not po or (pa and pa[0] < po[0]):
        return "a"
    return "o"


def main(items_file: str = "items.jsonl", out_file: str = "g3-audit.json") -> None:
    items = [json.loads(l) for l in (LEGAL / items_file).read_text(encoding="utf-8").splitlines() if l.strip()]
    claims = {}
    for f in ("writer/claims.jsonl", "writer/claims_reserve.jsonl"):
        for l in (LEGAL / f).read_text(encoding="utf-8").splitlines():
            if l.strip():
                c = json.loads(l)
                claims[c["item_id"]] = c
    report = json.loads((LEGAL / "build-report.json").read_text(encoding="utf-8"))
    out = {"band": BAND, "checks": []}

    def add(name, split, scope, value, kind="auc", rule=None):
        verdict = band(value) if rule is None else rule
        out["checks"].append({"check": name, "split": split, "scope": scope, kind: None if value is None else round(value, 3), "verdict": verdict})

    for split in ("dev", "test"):
        S = [i for i in items if i["split"] == split]
        t1 = [i for i in S if i["task"] == "T1"]
        t3 = [i for i in S if i["task"] == "T3"]
        # (a) lexical Jaccard on T1
        add("(a) T1 lexical Jaccard", split, "T1 all", score_auc(t1, lambda r: jaccard(r["claim"], r["passage"])))
        for pt in ("reversed_holding", "misquote"):
            sub = [i for i in t1 if i["pair_plant_type"] == pt]
            add("(a) T1 lexical Jaccard", split, f"T1 {pt}", score_auc(sub, lambda r: jaccard(r["claim"], r["passage"])))
        # (e) T3 first-mentioned party (skipped when T3 is excluded from the fixture)
        hits = n = 0
        if not t3:
            t3_skip = True
        else:
            t3_skip = False
        for i in t3:
            c = claims[i["pair_id"]]
            fc, fp = first_party(i["claim"], c["actor"], c["other_party"]), first_party(i["passage"], c["actor"], c["other_party"])
            if fc is None or fp is None:
                continue
            pred = fc == fp
            hits += int(pred == i["label"]); n += 1
        if not t3_skip:
            acc = hits / n if n else None
            add("(e) T3 first-mentioned party", split, f"T3 (n={n})", acc, kind="accuracy")
        # (f) negation, (h) novel words
        neg = lambda r: 1 if re.search(r"\bnot\b|n't\b", r["claim"], re.I) else 0
        nov = lambda r: len(content(r["claim"]) - content(r["passage"]))
        for pt in ("reversed_holding", "misquote"):
            sub = [i for i in t1 if i["pair_plant_type"] == pt]
            add("(f) negation cue", split, f"T1 {pt}", score_auc(sub, neg))
            add("(h) novel-word cue", split, f"T1 {pt}", score_auc(sub, nov))
        if not t3_skip:
            add("(f) negation cue", split, "T3", score_auc(t3, neg))
            add("(h) novel-word cue", split, "T3", score_auc(t3, nov))
        # (g) length
        add("(g) length cue", split, "T1", score_auc(t1, lambda r: len(r["claim"])))
        if not t3_skip:
            add("(g) length cue", split, "T3", score_auc(t3, lambda r: len(r["claim"])))
            add("(i) T3 capital-role cue", split, "T3", score_auc(t3, lambda r: 1 if ROLE_MID.search(r["claim"]) else 0))

    # (b), (c), (d) — construction checks over all pairs
    pairs = defaultdict(dict)
    for i in items:
        pairs[i["pair_id"]][i["kind"]] = i
    ratios = [len(v["planted"]["claim"]) / len(v["clean"]["claim"]) for v in pairs.values()]
    add("(b) length ratio within ±10%", "all", f"{len(ratios)} pairs", sum(0.9 <= r <= 1.1 for r in ratios) / len(ratios),
        kind="share", rule="PASS" if all(0.9 <= r <= 1.1 for r in ratios) else "FAIL")
    out["decoy_coverage_by_label"] = {
        lab: sum(1 for i in items if i["label"] == (lab == "true") and i["decoy_id"]) for lab in ("true", "false")}
    add("(c) decoy present in both items of each decoyed pair", "all", "pairs",
        1.0 if out["decoy_coverage_by_label"]["true"] == out["decoy_coverage_by_label"]["false"] else 0.0, kind="share",
        rule="PASS" if out["decoy_coverage_by_label"]["true"] == out["decoy_coverage_by_label"]["false"] else "FAIL")
    reasons = defaultdict(int)
    for d in report["drops"]:
        reasons[d["reason"].split(" — ")[0].split(";")[0]] += 1
    out["drops_by_reason"] = dict(reasons)

    (LEGAL / out_file).write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(f"{'check':42s} {'split':5s} {'scope':24s} {'value':>7s}  verdict")
    for c in out["checks"]:
        v = c.get("auc", c.get("accuracy", c.get("share")))
        print(f"{c['check']:42s} {c['split']:5s} {c['scope']:24s} {str(v):>7s}  {c['verdict']}")
    print("\ndecoy coverage by label:", out["decoy_coverage_by_label"])
    print("drops by reason:", out["drops_by_reason"])


if __name__ == "__main__":
    import sys
    main(*sys.argv[1:])
