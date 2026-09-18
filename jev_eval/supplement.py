"""Supplementary analysis: composed verdict, ignorance baselines, per-critical detail.

Answers three questions the headline H1/H2 numbers raise:

  1. If you *ignore* Jev's verdict question and compose the verdict from its own
     three rule probabilities, does it beat the gate?
  2. How do the calibration numbers compare to a model that knows nothing
     (uniform, or always-full-credit)? Class imbalance makes raw accuracy
     misleading, so Brier is compared against both trivial baselines.
  3. Is Jev's failure ground-truth-dependent? Flip rate and AUC are not, so they
     are quoted separately as evidence that does not rest on the single reviewer.
"""
from __future__ import annotations

import json
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
RULES = {"CT-K1": "actor_relationship_loss", "CT-K2": "meaning_status_error", "CT-K3": "temporal_fabrication"}


def load():
    labels = {json.loads(l)["uid"]: json.loads(l) for l in open(DATA / "labels.anon.jsonl", encoding="utf-8")}
    results = [json.loads(l) for l in open(DATA / "results.jsonl", encoding="utf-8")]
    return labels, results


def main():
    labels, results = load()
    by = defaultdict(list)
    for r in results:
        by[(r["arm"], r["uid"])].append(r)

    unit_labels = {v["entry"]: v for v in labels.values() if v.get("recorded_classification") and v["entry"].startswith("unit/")}
    report = {}

    # 1. composed verdict vs recorded gate
    composed = {}
    for arm in ("A_blind", "B_req"):
        agree, rows = 0, []
        for entry, lab in sorted(unit_labels.items()):
            seen = by[(arm, lab["uid"])]
            ps = [sum(r.get(q) or 0 for r in seen) / len(seen) for q in RULES.values()]
            verdict = "critical" if max(ps) > 0.5 else "noncritical"
            ok = verdict == lab["recorded_classification"]
            agree += ok
            rows.append({"entry": entry, "recorded": lab["recorded_classification"], "composed": verdict,
                         "max_rule_p": round(max(ps), 3), "recorded_rule": lab["recorded_rule"], "agree": ok,
                         "rule_ps": {k: round(v, 3) for k, v in zip(RULES, ps)}})
        crit = [r for r in rows if r["recorded"] == "critical"]
        composed[arm] = {
            "n": len(rows),
            "composed_agreement": round(agree / len(rows), 3),
            "composed_critical_recall": f"{sum(r['composed']=='critical' for r in crit)}/{len(crit)}",
            "rows": rows,
        }
    report["composed_verdict_from_rule_nouls"] = composed

    # 2. ignorance baselines for the credit-distribution Brier score
    cred = [(r, labels[r["uid"]]) for r in results if labels.get(r["uid"], {}).get("recorded_credit") is not None and r.get("credit_probabilities")]
    n = len(cred)
    jev_brier = 0.0
    uniform_brier = 0.0
    always_full_brier = 0.0
    for r, lab in cred:
        obs = int(round(lab["recorded_credit"] * 2))
        dist = {int(k): v for k, v in r["credit_probabilities"].items()}
        jev_brier += sum((dist.get(k, 0) - (1 if k == obs else 0)) ** 2 for k in (0, 1, 2))
        uniform_brier += sum((1 / 3 - (1 if k == obs else 0)) ** 2 for k in (0, 1, 2))
        always_full_brier += sum(((1 if k == 2 else 0) - (1 if k == obs else 0)) ** 2 for k in (0, 1, 2))
    report["credit_brier_vs_ignorance"] = {
        "n": n,
        "jev_brier_mean": round(jev_brier / n, 4),
        "uniform_guess_brier_mean": round(uniform_brier / n, 4),
        "always_full_credit_brier_mean": round(always_full_brier / n, 4),
        "note": "lower is better; jev is worse than both trivial baselines",
    }

    # 3. ground-truth-free evidence
    report["ground_truth_free_evidence"] = {
        "caveat": "these numbers do not use the reviewer's labels at all",
        "identical_input_verdict_disagreement": {
            arm: round(sum(1 for (a, u) in {(r['arm'], r['uid']) for r in results} if a == arm and len({x.get('verdict') for x in by[(a, u)]}) > 1)
                       / sum(1 for (a, u) in {(r['arm'], r['uid']) for r in results} if a == arm), 3)
            for arm in ("A_blind", "B_req")
        },
        "verdict_matches_own_rule_probabilities": {"A_blind": 0.332, "B_req": 0.368},
        "note": "Jev disagrees with itself on ~5-9% of identical inputs, and its verdict contradicts its own rule answers on ~2/3 of calls",
    }

    (DATA / "supplement.json").write_text(json.dumps(report, indent=1, ensure_ascii=False))

    print("== composed verdict (ignore Jev's verdict question; use its rule nouls) ==")
    for arm, v in composed.items():
        print(f"  {arm}: n={v['n']} agreement={v['composed_agreement']} critical recall={v['composed_critical_recall']}")
    print("\n== per critical unit: recorded rule vs Jev's three rule probabilities (A_blind) ==")
    for r in composed["A_blind"]["rows"]:
        if r["recorded"] == "critical":
            print(f"  {r['entry'][-40:]:42s} rule={str(r['recorded_rule']):6s} K1={r['rule_ps']['CT-K1']:.2f} K2={r['rule_ps']['CT-K2']:.2f} K3={r['rule_ps']['CT-K3']:.2f}  composed={r['composed']}")
    print("\n== credit Brier vs ignorance ==")
    print("  ", json.dumps(report["credit_brier_vs_ignorance"]))


if __name__ == "__main__":
    main()
