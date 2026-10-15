"""Unit-level reanalysis of the Jev and ScaleDown arms. Local only: no provider calls.

Why this exists: analyze.py counts every repeat as an independent sample (753 "units"
for 251 cases). AGENTS rule 5 forbids treating repeats as independent. Here each unit
contributes ONE value per metric (its repeats averaged), and every interval is a
percentile bootstrap over units with a fixed seed.

Readings fixed before this run (see data/SCALEDOWN-ARM-CONTRACT.md, Amendment 1):
  credit, primary    exact: round(credit_score) == recorded level, per repeat, averaged per unit
  credit, secondary  top1: argmax(credit_probabilities) == recorded level, same averaging
  gate               modal verdict over repeats; a tie goes to critical iff mean P(critical) >= 0.5
  coherence          per repeat: (max rule probability > 0.5) == (verdict == critical), averaged per unit

Calibration: ECE on unit-level (mean top probability vs mean top1 hit), 5 equal bins.
AUC is NOT recomputed: it needs one binary outcome per unit, and the repeat-level AUC in
analyze.py is pseudo-replicated. It is reported as not re-established.

Gate set: the 20 unit-entry labels analyze.py uses. The five "#legacy" label rows are excluded,
as analyze.py excludes them.

Usage (repo root):  python3 -m jev_eval.reanalyze_unit   (arms missing from results.jsonl are skipped)
Output:             data/analysis_unit_level.json
"""

from __future__ import annotations

import json
import random
from collections import Counter, defaultdict

from jev_eval.analyze import DATA, load

ARMS = ["A_blind", "B_req", "C_classify1", "D_classify1_req", "E_decider", "F_decider_req"]
PAIRS = [
    ("A_blind", "B_req"),
    ("A_blind", "C_classify1"),
    ("A_blind", "D_classify1_req"),
    ("C_classify1", "D_classify1_req"),
    ("B_req", "D_classify1_req"),
    ("A_blind", "E_decider"),
    ("B_req", "F_decider_req"),
    ("E_decider", "F_decider_req"),
]
RULE_KEYS = ["actor_relationship_loss", "meaning_status_error", "temporal_fabrication"]
B = 10_000
ALPHA = 0.05
SEED = 20261014


def mean(xs):
    return sum(xs) / len(xs)


def boot(n, stat, seed=SEED):
    """Percentile bootstrap over unit indices. stat(idx_list) -> float."""
    rng = random.Random(seed)
    vals = sorted(stat([rng.randrange(n) for _ in range(n)]) for _ in range(B))
    return round(vals[int(B * ALPHA / 2)], 4), round(vals[int(B * (1 - ALPHA / 2)) - 1], 4)


def ece(conf, acc, bins=5):
    n = len(conf)
    total = 0.0
    for b in range(bins):
        # round before binning: a mean of exactly 0.8 computed as 0.7999999999999999 fell a bin low (B_req ECE
        # was published as 0.0776; correct 0.0807). Old output kept as analysis_unit_level.v1-float-binning-bug.json.
        idx = [i for i, c in enumerate(conf) if min(int(round(c, 9) * bins), bins - 1) == b]
        if idx:
            total += len(idx) / n * abs(mean([conf[i] for i in idx]) - mean([acc[i] for i in idx]))
    return total


def main():
    units, labels, results = load()
    by = defaultdict(list)
    for r in results:
        by[(r["arm"], r["uid"])].append(r)

    credit_uids = sorted(u for u in units if labels.get(u, {}).get("recorded_credit") is not None)
    gate = {u: v for u, v in labels.items() if v.get("recorded_classification") and v["entry"].startswith("unit/")}
    gate_uids = sorted(gate)
    n_gate_crit = sum(gate[u]["recorded_classification"] == "critical" for u in gate_uids)

    def credit_row(arm, uid):
        rs = by[(arm, uid)]
        obs = round(labels[uid]["recorded_credit"] * 2)
        probs = [{int(k): v for k, v in r["credit_probabilities"].items()} for r in rs]
        return {
            "exact": mean([round(r["credit_score"]) == obs for r in rs]),
            "top1": mean([max(d, key=d.get) == obs for d in probs]),
            "brier": mean([sum((d.get(k, 0) - (k == obs)) ** 2 for k in (0, 1, 2)) for d in probs]),
            "conf": mean([max(d.values()) for d in probs]),
            "coherence": mean([
                (max((r.get(k) or 0) for k in RULE_KEYS) > 0.5) == (r.get("verdict") == "critical") for r in rs
            ]),
            "verdict_flip": len({r.get("verdict") for r in rs}) > 1,
            "credit_flip": len({round(r["credit_score"]) for r in rs}) > 1,
        }

    def gate_pred(arm, uid):
        rs = by[(arm, uid)]
        counts = Counter(r["verdict"] for r in rs)
        top = counts.most_common()
        pc = mean([(r.get("verdict_probabilities") or {}).get("critical", 0) for r in rs])
        if len(top) > 1 and top[0][1] == top[1][1]:
            return "critical" if pc >= 0.5 else "noncritical"
        return top[0][0]

    per = {arm: {uid: credit_row(arm, uid) for uid in credit_uids} for arm in ARMS}
    gate_agree = {arm: {u: gate_pred(arm, u) == gate[u]["recorded_classification"] for u in gate_uids} for arm in ARMS}
    gate_pos = {arm: {u: gate_pred(arm, u) for u in gate_uids} for arm in ARMS}

    out = {
        "method": {
            "units_credit": len(credit_uids),
            "units_gate": len(gate_uids),
            "gate_critical_units": n_gate_crit,
            "bootstrap": {"resamples": B, "interval": "percentile", "alpha": ALPHA, "seed": SEED, "unit_of_resampling": "case unit"},
            "credit_primary": "exact: round(credit_score) == recorded level, repeats averaged per unit",
            "credit_secondary": "top1: argmax(credit_probabilities) == recorded level",
            "gate_tie_rule": "modal verdict; tie -> critical iff mean P(critical) >= 0.5",
            "not_recomputed": ["AUC (no binary outcome per unit)"],
            "caveat": "gate intervals rest on 20 units with 7 criticals; percentile bootstrap undercovers at this n",
        },
        "arms": {},
        "paired": [],
    }

    for arm in ARMS:
        rows = per[arm]
        ids = credit_uids
        conf = [rows[u]["conf"] for u in ids]
        acc = [rows[u]["top1"] for u in ids]
        ag = [gate_agree[arm][u] for u in gate_uids]
        rec = [gate_pos[arm][u] for u in gate_uids]
        tp = sum(p == "critical" and gate[u]["recorded_classification"] == "critical" for p, u in zip(rec, gate_uids))
        fp = sum(p == "critical" and gate[u]["recorded_classification"] != "critical" for p, u in zip(rec, gate_uids))
        out["arms"][arm] = {
            "gate_agreement": {"point": round(mean(ag), 3), "ci": boot(len(gate_uids), lambda ix: mean([ag[i] for i in ix]))},
            "gate_critical_recall": f"{tp}/{n_gate_crit}",
            "gate_critical_precision": round(tp / (tp + fp), 3) if tp + fp else None,
            "credit_exact": {
                "point": round(mean([rows[u]["exact"] for u in ids]), 3),
                "ci": boot(len(ids), lambda ix: mean([rows[ids[i]]["exact"] for i in ix])),
            },
            "credit_top1": {
                "point": round(mean(acc), 3),
                "ci": boot(len(ids), lambda ix: mean([acc[i] for i in ix])),
            },
            "credit_brier_lower_better": {
                "point": round(mean([rows[u]["brier"] for u in ids]), 4),
                "ci": boot(len(ids), lambda ix: mean([rows[ids[i]]["brier"] for i in ix])),
            },
            "credit_ece_lower_better": {
                "point": round(ece(conf, acc), 4),
                "ci": boot(len(ids), lambda ix: ece([conf[i] for i in ix], [acc[i] for i in ix])),
            },
            "coherence": {
                "point": round(mean([rows[u]["coherence"] for u in ids]), 3),
                "ci": boot(len(ids), lambda ix: mean([rows[ids[i]]["coherence"] for i in ix])),
            },
            "verdict_flip_rate": round(mean([rows[u]["verdict_flip"] for u in ids]), 3),
            "credit_flip_rate": round(mean([rows[u]["credit_flip"] for u in ids]), 3),
        }

    def paired(a, b, label, getter, ids, lower_better=False):
        da = [getter(a, u) for u in ids]
        db = [getter(b, u) for u in ids]
        diff = [x - y for x, y in zip(da, db)]
        lo, hi = boot(len(ids), lambda ix: mean([diff[i] for i in ix]))
        return {
            "metric": label,
            "pair": f"{a} minus {b}",
            "lower_better" if lower_better else "higher_better": True,
            "mean_diff": round(mean(diff), 4),
            "ci": [lo, hi],
            "excludes_zero": lo > 0 or hi < 0,
        }

    for a, b in PAIRS:
        out["paired"].append(paired(a, b, "credit_exact", lambda arm, u: per[arm][u]["exact"], credit_uids))
        out["paired"].append(paired(a, b, "credit_top1", lambda arm, u: per[arm][u]["top1"], credit_uids))
        out["paired"].append(paired(a, b, "credit_brier", lambda arm, u: per[arm][u]["brier"], credit_uids, lower_better=True))
        out["paired"].append(paired(a, b, "coherence", lambda arm, u: per[arm][u]["coherence"], credit_uids))
        out["paired"].append(paired(a, b, "gate_agreement", lambda arm, u: float(gate_agree[arm][u]), gate_uids))

    (DATA / "analysis_unit_level.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))

    print(f"units: credit={len(credit_uids)} gate={len(gate_uids)} (criticals={n_gate_crit})")
    print(f"\n{'arm':16s} gate_agree (95% CI)       recall  credit_exact (95% CI)     top1          brier         ECE (95% CI)          coherence")
    for arm in ARMS:
        o = out["arms"][arm]
        print(f"{arm:16s} {o['gate_agreement']['point']:.2f} {str(o['gate_agreement']['ci']):20s} {o['gate_critical_recall']:6s}  "
              f"{o['credit_exact']['point']:.3f} {str(o['credit_exact']['ci']):18s} {o['credit_top1']['point']:.3f}  "
              f"{o['credit_brier_lower_better']['point']:.4f}  {o['credit_ece_lower_better']['point']:.4f} {str(o['credit_ece_lower_better']['ci']):18s} "
              f"{o['coherence']['point']:.3f}")
    print("\npaired differences (95% bootstrap CI over units; excludes zero?):")
    for p in out["paired"]:
        print(f"  {p['pair']:34s} {p['metric']:15s} diff={p['mean_diff']:+.4f} CI={p['ci']} excludes0={p['excludes_zero']}")


if __name__ == "__main__":
    main()
