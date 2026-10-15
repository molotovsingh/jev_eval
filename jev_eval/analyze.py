"""Analyze the Jev run: H1 (reproduction), H2 (calibration), plus noise floor.

  H1a  verdict reproduction against the recorded critical gate
  H1b  credit reproduction across all rubric units
  H1c  per-rule (CT-K1/K2/K3) reproduction
  H1d  internal coherence: does the verdict follow Jev's own rule answers
  H2a  reliability / Brier / ECE / AUC on the multi-level credit distribution
  H2b  threshold sweep on P(critical) -> auto-clear vs miss rate
  H3   run-to-run stability (the noise floor) and arm sensitivity
"""
from __future__ import annotations

import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"


def load():
    units = {json.loads(l)["uid"]: json.loads(l) for l in open(DATA / "units.jsonl", encoding="utf-8")}
    labels = {}
    for l in open(DATA / "labels.anon.jsonl", encoding="utf-8"):
        r = json.loads(l)
        labels[r["uid"]] = r
    results = [json.loads(l) for l in open(DATA / "results.jsonl", encoding="utf-8")]
    return units, labels, results


def credit_level(score):
    if score is None:
        return None
    return int(round(score))


def auc(pairs) -> float | None:
    """pairs = [(score, label01)]; rank-based AUC with ties averaged."""
    pos = [p for p, y in pairs if y == 1]
    neg = [p for p, y in pairs if y == 0]
    if not pos or not neg:
        return None
    ordered = sorted(pairs, key=lambda t: t[0])
    ranks, i = {}, 0
    while i < len(ordered):
        j = i
        while j + 1 < len(ordered) and ordered[j + 1][0] == ordered[i][0]:
            j += 1
        avg = (i + j) / 2 + 1
        for k in range(i, j + 1):
            ranks[k] = avg
        i = j + 1
    rsum = sum(ranks[k] for k, (p, y) in enumerate(ordered) if y == 1)
    n1, n0 = len(pos), len(neg)
    return (rsum - n1 * (n1 + 1) / 2) / (n1 * n0)


def majority(counter: Counter):
    return counter.most_common(1)[0][0] if counter else None


def main():
    units, labels, results = load()
    out = {"calls": len(results)}

    by_unit_arm = defaultdict(list)
    for r in results:
        by_unit_arm[(r["arm"], r["uid"])].append(r)

    costs = [float((r["usage"] or {}).get("cost") or 0) for r in results]
    out["cost_usd"] = round(sum(costs), 6)
    out["input_tokens"] = sum((r["usage"] or {}).get("input_tokens", 0) for r in results)
    out["models_reported"] = sorted({r["model_reported"] for r in results})

    label_rows = [v for v in labels.values() if v.get("recorded_classification")]
    unit_labeled = [v for v in label_rows if v["entry"].startswith("unit/")]
    # Keyed by uid, never by entry name: an entry name is only unique within a case,
    # so keying by entry would silently collapse a same-named unit across cases.
    label_dedup = {v["uid"]: v for v in unit_labeled}
    non_unit = [v for v in label_rows if not v["entry"].startswith("unit/")]

    # ---------------- H1a: verdict reproduction ----------------
    h1a = {}
    for arm in sorted({r["arm"] for r in results}):
        rows, confusion = [], Counter()
        for uid, lab in sorted(label_dedup.items()):
            seen = [r for r in by_unit_arm[(arm, lab["uid"])] if r.get("verdict")]
            if not seen:
                continue
            modes = Counter(r["verdict"] for r in seen)
            verdict = majority(modes)
            confusion[(lab["recorded_classification"], verdict)] += 1
            rows.append(
                {
                    "entry": lab["entry"],
                    "case": lab["uid"].split(":")[0],
                    "recorded": lab["recorded_classification"],
                    "recorded_rule": lab["recorded_rule"],
                    "jev_verdict": verdict,
                    "jev_verdict_modal_share": round(modes[verdict] / len(seen), 3),
                    "jev_p_critical": round(sum((r.get("verdict_probabilities") or {}).get("critical", 0) for r in seen) / len(seen), 3),
                    "per_repeat": [r["verdict"] for r in seen],
                    "agree": verdict == lab["recorded_classification"],
                }
            )
        crit = [r for r in rows if r["recorded"] == "critical"]
        h1a[arm] = {
            "n_units": len(rows),
            "agreement": round(sum(r["agree"] for r in rows) / len(rows), 3) if rows else None,
            "majority_baseline": round(Counter(r["recorded"] for r in rows).most_common(1)[0][1] / len(rows), 3) if rows else None,
            "critical_recall": f"{sum(r['jev_verdict']=='critical' for r in crit)}/{len(crit)}",
            "missed_criticals": [f"{r['case']}:{r['entry']}" for r in crit if r["jev_verdict"] != "critical"],
            "false_criticals": [f"{r['case']}:{r['entry']}" for r in rows if r["recorded"] != "critical" and r["jev_verdict"] == "critical"],
            "confusion": {f"{a}->{b}": n for (a, b), n in sorted(confusion.items())},
            "rows": rows,
        }
    out["H1a_verdict_reproduction"] = h1a
    out["H1a_non_unit_shaped_limitations_not_reproducible"] = [v["entry"] for v in non_unit]

    # ---------------- H1b: credit reproduction ----------------
    h1b = {}
    for arm in sorted({r["arm"] for r in results}):
        scored, nonfull = [], []
        for r in results:
            if r["arm"] != arm:
                continue
            lab = labels.get(r["uid"])
            if not lab or lab.get("recorded_credit") is None:
                continue
            lv = credit_level(r.get("credit_score"))
            if lv is None:
                continue
            exact = (lv / 2) == lab["recorded_credit"]
            scored.append((r["uid"], lab["recorded_credit"], lv / 2, exact))
            if lab["recorded_credit"] != 1:
                nonfull.append((r["uid"], lab["recorded_credit"], lv / 2, exact))
        h1b[arm] = {
            "n_scored": len(scored),
            "exact_agreement": round(sum(s[3] for s in scored) / len(scored), 3) if scored else None,
            "always_full_credit_baseline": round(sum(1 for s in scored if s[1] == 1) / len(scored), 3) if scored else None,
            "n_nonfull": len(nonfull),
            "exact_agreement_on_nonfull": round(sum(s[3] for s in nonfull) / len(nonfull), 3) if nonfull else None,
            "nonfull_predictions": [{"uid": s[0], "recorded": s[1], "jev": s[2]} for s in nonfull],
        }
    out["H1b_credit_reproduction"] = h1b

    # ---------------- H1c: per-rule ----------------
    rules = {"CT-K1": "actor_relationship_loss", "CT-K2": "meaning_status_error", "CT-K3": "temporal_fabrication"}
    h1c = {}
    for arm in sorted({r["arm"] for r in results}):
        per = defaultdict(lambda: {"flagged": 0, "n": 0})
        for uid, lab in label_dedup.items():
            if not lab["recorded_rule"]:
                continue
            seen = [r for r in by_unit_arm[(arm, lab["uid"])]]
            if not seen:
                continue
            for rule, q in rules.items():
                p = sum(r.get(q) or 0 for r in seen) / len(seen)
                per[rule]["n"] += 1
                per[rule]["flagged"] += int(p > 0.5 and rule == lab["recorded_rule"])
                per[rule].setdefault("mean_p", []).append(round(p, 3))
        h1c[arm] = {
            r: {"n": v["n"], "recorded_this_rule_and_flagged": v["flagged"], "mean_p": v["mean_p"]} for r, v in per.items()
        }
    out["H1c_per_rule"] = h1c

    # ---------------- H1d: coherence ----------------
    h1d = {}
    for arm in sorted({r["arm"] for r in results}):
        agree = tot = 0
        for r in results:
            if r["arm"] != arm:
                continue
            ps = [r.get(k) for k in rules.values()]
            if any(p is None for p in ps):
                continue
            rule_says_critical = max(ps) > 0.5
            verdict_says_critical = r.get("verdict") == "critical"
            tot += 1
            agree += int(rule_says_critical == verdict_says_critical)
        h1d[arm] = {"n": tot, "verdict_follows_rule_answers": round(agree / tot, 3) if tot else None}
    out["H1d_coherence"] = h1d

    # ---------------- H2a: calibration on the credit distribution ----------------
    h2a = {}
    for arm in sorted({r["arm"] for r in results}):
        pairs, brier, rel, confs = [], 0.0, defaultdict(lambda: [0, 0]), []
        for r in results:
            if r["arm"] != arm:
                continue
            lab = labels.get(r["uid"])
            probs = r.get("credit_probabilities")
            if not lab or lab.get("recorded_credit") is None or not probs:
                continue
            obs = int(round(lab["recorded_credit"] * 2))  # recorded credit 0/0.5/1 -> level 0/1/2, matching Jev's score scale
            dist = {int(k): v for k, v in probs.items()}
            top = max(dist, key=dist.get)
            correct = int(top == obs)
            conf = dist[top]
            pairs.append((conf, correct))
            confs.append(conf)
            brier += sum((dist.get(k, 0) - (1 if k == obs else 0)) ** 2 for k in (0, 1, 2))
            b = min(int(conf * 5), 4)
            rel[b][0] += correct
            rel[b][1] += 1
        n = len(pairs)
        h2a[arm] = {
            "n": n,
            "top1_accuracy": round(sum(c for _, c in pairs) / n, 3) if n else None,
            "mean_confidence": round(sum(confs) / n, 3) if n else None,
            "brier_mean": round(brier / n, 4) if n else None,
            "auc_confidence_predicts_correctness": round(auc(pairs), 3) if auc(pairs) is not None else None,
            "reliability_bins": {
                f"{b*20}-{b*20+20}%": {
                    "n": v[1],
                    "observed_accuracy": round(v[0] / v[1], 3) if v[1] else None,
                }
                for b, v in sorted(rel.items())
            },
            "ece": round(
                sum(abs((v[0] / v[1]) - (b * 0.2 + 0.1)) * v[1] for b, v in rel.items() if v[1]) / n, 4
            )
            if n
            else None,
        }
    out["H2a_credit_calibration"] = h2a

    # ---------------- H2b: threshold sweep on P(critical) ----------------
    h2b = {}
    for arm in sorted({r["arm"] for r in results}):
        rows = []
        for uid, lab in sorted(label_dedup.items()):
            seen = by_unit_arm[(arm, lab["uid"])]
            if not seen:
                continue
            p = sum((r.get("verdict_probabilities") or {}).get("critical", 0) for r in seen) / len(seen)
            rows.append((f"{lab['uid'].split(':')[0]}:{lab['entry']}", lab["recorded_classification"] == "critical", p))
        sweep = []
        for t in (0.05, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9):
            auto = [r for r in rows if r[2] < t]
            escalated = [r[0] for r in rows if r[0] and r[1] and r[2] >= t]
            sweep.append(
                {
                    "threshold": t,
                    "auto_cleared": len(auto),
                    "auto_cleared_share": round(len(auto) / len(rows), 3) if rows else None,
                    "criticals_escalated_to_human": sum(1 for r in rows if r[1] and r[2] >= t),
                    "criticals_wrongly_auto_cleared": sum(1 for r in rows if r[1] and r[2] < t),
                    "criticals_escalated_list": escalated,
                }
            )
        h2b[arm] = {"n": len(rows), "sweep": sweep}
    out["H2b_threshold_sweep"] = h2b

    # ---------------- H3: stability + arm sensitivity ----------------
    h3 = {}
    for arm in sorted({r["arm"] for r in results}):
        flips, credit_flips, n = 0, 0, 0
        for (a, uid), seen in by_unit_arm.items():
            if a != arm or len(seen) < 2:
                continue
            n += 1
            if len({r.get("verdict") for r in seen}) > 1:
                flips += 1
            if len({credit_level(r.get("credit_score")) for r in seen}) > 1:
                credit_flips += 1
        h3[arm] = {
            "units_with_repeats": n,
            "verdict_flip_rate": round(flips / n, 3) if n else None,
            "credit_level_flip_rate": round(credit_flips / n, 3) if n else None,
        }
    # Requirement effect, paired by unit: Jev (A->B) and ScaleDown (C->D). Unit-level via majority.
    for base, req, key in (
        ("A_blind", "B_req", "arm_sensitivity"),
        ("C_classify1", "D_classify1_req", "arm_sensitivity_C_vs_D"),
        ("E_decider", "F_decider_req", "arm_sensitivity_E_vs_F"),
    ):
        if not {base, req} <= {r["arm"] for r in results}:
            continue
        same_v = same_c = tot = 0
        for uid in units:
            a = by_unit_arm.get((base, uid))
            b = by_unit_arm.get((req, uid))
            if not a or not b:
                continue
            tot += 1
            same_v += int(majority(Counter(r["verdict"] for r in a)) == majority(Counter(r["verdict"] for r in b)))
            same_c += int(
                majority(Counter(credit_level(r.get("credit_score")) for r in a))
                == majority(Counter(credit_level(r.get("credit_score")) for r in b))
            )
        h3[key] = {
            "n": tot,
            "verdict_unchanged_by_adding_requirement": round(same_v / tot, 3) if tot else None,
            "credit_unchanged_by_adding_requirement": round(same_c / tot, 3) if tot else None,
        }
    out["H3_stability"] = h3

    (DATA / "analysis.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print(json.dumps({k: v for k, v in out.items() if k not in ("H1a_verdict_reproduction",)}, indent=1, ensure_ascii=False)[:3000])
    print("\n--- H1a detail ---")
    for arm, v in out["H1a_verdict_reproduction"].items():
        print(arm, {k: v[k] for k in ("n_units", "agreement", "majority_baseline", "critical_recall")})
        for r in v["rows"]:
            print("   ", f"{r['entry'][-34:]:36s} recorded={r['recorded']:11s} jev={str(r['jev_verdict']):11s} P(crit)={r['jev_p_critical']:.2f} modal={r['jev_verdict_modal_share']} per_repeat={r['per_repeat']}")


if __name__ == "__main__":
    main()
