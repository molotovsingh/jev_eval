"""Inspect the four disagreement units where Jev says critical and the review passed.

Reads the confidential local files (units.jsonl, labels.jsonl) and prints, per unit,
the source text, the generated facts, the reviewer's recorded reasoning, and Jev's
own answers on every repeat — so a human can adjudicate.
"""
from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

TARGETS = sys.argv[1:] or [
    "vegavid:relationship_qualifier_preservation:E05",
    "vegavid:relationship_qualifier_preservation:R15",
    "vegavid:source_fidelity_attribution:FILE-0003",
    "vegavid:source_fidelity_attribution:FILE-0004",
]


def main():
    units = {json.loads(l)["uid"]: json.loads(l) for l in open(DATA / "units.jsonl", encoding="utf-8")}
    labels = {json.loads(l)["uid"]: json.loads(l) for l in open(DATA / "labels.jsonl", encoding="utf-8")}
    by = defaultdict(list)
    for l in open(DATA / "results.jsonl", encoding="utf-8"):
        r = json.loads(l)
        by[(r["arm"], r["uid"])].append(r)

    for uid in TARGETS:
        u, lab = units[uid], labels[uid]
        print("=" * 100)
        print(f"UNIT {uid}")
        print(f"RECORDED: {lab['recorded_classification']} | rule={lab['recorded_rule']} | credit={lab['recorded_credit']}")
        print(f"REVIEW RATIONALE: {lab['recorded_rationale']}")
        print(f"REVIEW EVIDENCE : {lab['recorded_evidence']}")
        print(f"\nRUBRIC REQUIREMENT: {u['state'].split('GENERATED RECORD')[0].split('SOURCE MATERIAL')[0]}")
        print("\n--- state sent to Jev (A_blind) ---")
        print(u["state"])
        print("\n--- Jev per repeat ---")
        for arm in ("A_blind", "B_req"):
            for r in sorted(by[(arm, uid)], key=lambda x: x["repeat"]):
                print(
                    f"  {arm} r{r['repeat']}: K1={r.get('actor_relationship_loss')} "
                    f"K2={r.get('meaning_status_error')} K3={r.get('temporal_fabrication')} "
                    f"verdict={r.get('verdict')} P={r.get('verdict_probabilities')} "
                    f"credit={r.get('credit_score')} P={r.get('credit_probabilities')}"
                )
        print()


if __name__ == "__main__":
    main()
