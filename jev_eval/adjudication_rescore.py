"""Offline gate rescore of every stored case-timeline run against the owner-adjudicated key (data/adjudication/).

The original key (labels.anon.jsonl) is not edited. Only the gate classification of adjudicated units changes; the owner
did not judge credit, so credit is not rescored. "limitation" is scored as not-critical, matching the original key's
binary use of the 20 gate units.

    python3 -m jev_eval.adjudication_rescore
"""

from __future__ import annotations

import json
from pathlib import Path

from jev_eval.analyze import DATA
from jev_eval.suite import fixtures, scoring

CHANGES = {  # unit uid -> owner gate class (binary: critical / noncritical)
    "vegavid:relationship_qualifier_preservation:E01": "critical",
    "vegavid:relationship_qualifier_preservation:E05": "noncritical",          # owner: limitation
    "leapfocus:relationship_qualifier_preservation:M12": "noncritical",
    "leapfocus:relationship_qualifier_preservation:IO2-K06": "noncritical",
    "vegavid:relationship_qualifier_preservation:E08": "noncritical",          # owner: limitation
}


def gate(by, gate_labels, uids):
    ok = crit = caught = false = 0
    for u in uids:
        truth = gate_labels[u]
        pred = scoring.ct_gate_pred(by[u])
        ok += pred == truth
        crit += truth == "critical"
        caught += truth == "critical" and pred == "critical"
        false += truth != "critical" and pred == "critical"
    return {"agreement": round(ok / len(uids), 3), "caught": f"{caught}/{crit}", "false_criticals": false}


def main(mode="req"):
    fx = fixtures.get("case_timeline_v1")
    out = {}
    for d in sorted((scoring.RUNS / "case_timeline_v1").glob(f"*/{mode}")):
        if (d / "INCOMPLETE.md").exists() or not (d / "results.jsonl").exists():
            continue
        labels, by, _, gate_rows, gate_uids = scoring.ct_units(fx, scoring.read_rows(d))
        orig = {u: gate_rows[u]["recorded_classification"] for u in gate_uids}
        adj = {**orig, **{u: c for u, c in CHANGES.items() if u in orig}}
        n = len(gate_uids)
        out[d.parent.name] = {"original_key": gate(by, orig, gate_uids), "owner_key": gate(by, adj, gate_uids),
                              "baseline_always_noncritical": {"original_key": round(sum(v != "critical" for v in orig.values()) / n, 3),
                                                              "owner_key": round(sum(v != "critical" for v in adj.values()) / n, 3)}}
    p = DATA / "adjudication" / f"rescore-01-{mode}.json"
    p.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    return out


if __name__ == "__main__":
    res = main()
    b = next(iter(res.values()))["baseline_always_noncritical"]
    print(f"baseline (always non-critical): original key {b['original_key']}, owner key {b['owner_key']}")
    print(f"{'model':24s} {'ORIGINAL key':>24s} {'OWNER key':>24s}")
    for m, r in sorted(res.items(), key=lambda kv: (-kv[1]["owner_key"]["agreement"], kv[1]["owner_key"]["false_criticals"])):
        f = lambda g: f"{g['agreement']:.2f}  {g['caught']:>4s}  fc={g['false_criticals']}"
        print(f"{m:24s} {f(r['original_key']):>24s} {f(r['owner_key']):>24s}")
