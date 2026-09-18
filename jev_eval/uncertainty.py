"""Unit-level uncertainty, separating discrimination, calibration and threshold utility.

The headline H2 numbers pooled 753 call-level samples (251 units x 3 repeats) and
treated them as independent. They are not: the three repeats belong to the same unit.
This module collapses to one observation per unique unit and puts a cluster bootstrap
over units on every statistic, so the intervals reflect unique-unit uncertainty.

Also reports the gate (n=20 units) with the same treatment, where the intervals are
expected to be wide enough to make the point that no rate should be quoted.

Run: python3 -m jev_eval.uncertainty
Writes data/uncertainty.json
"""
from __future__ import annotations

import json
import random
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
RULES = ("actor_relationship_loss", "meaning_status_error", "temporal_fabrication")
BOOT = 4000
SEED = 20260918


def load():
    labels = {json.loads(l)["uid"]: json.loads(l) for l in open(DATA / "labels.anon.jsonl", encoding="utf-8")}
    results = [json.loads(l) for l in open(DATA / "results.jsonl", encoding="utf-8")]
    return labels, results


def build_units(results):
    """One record per (arm, uid): majority credit level, mean credit distribution, mean P(critical)."""
    by = defaultdict(list)
    for r in results:
        by[(r["arm"], r["uid"])].append(r)
    units = {}
    for (arm, uid), seen in by.items():
        dists = [{int(k): v for k, v in (r.get("credit_probabilities") or {}).items()} for r in seen if r.get("credit_probabilities")]
        mean_dist = {k: sum(d.get(k, 0) for d in dists) / len(dists) for k in (0, 1, 2)} if dists else None
        levels = [round(r["credit_score"]) for r in seen if r.get("credit_score") is not None]
        vc = Counter(levels).most_common()
        verdicts = Counter(r.get("verdict") for r in seen if r.get("verdict"))
        pe = [r.get("verdict_probabilities") or {} for r in seen]
        units[(arm, uid)] = {
            "n_repeats": len(seen),
            "credit_level": vc[0][0] if vc else None,
            "credit_level_unanimous": len(vc) == 1 and bool(vc),
            "mean_credit_dist": mean_dist,
            "p_critical": sum(p.get("critical", 0) for p in pe) / len(pe) if pe else None,
            "verdict": verdicts.most_common(1)[0][0] if verdicts else None,
            "verdict_unanimous": len(verdicts) == 1 and bool(verdicts),
            "max_rule_p": max((sum(r.get(q) or 0 for r in seen) / len(seen)) for q in RULES),
            "rule_ps": {q: sum(r.get(q) or 0 for r in seen) / len(seen) for q in RULES},
        }
    return units


def auc(pairs):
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
    return (rsum - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg))


def credit_metrics(rows, obs_key="credit_level"):
    """rows: list of (n, observed_level, dist, chosen_level)."""
    n = len(rows)
    correct = sum(1 for _, obs, _, ch in rows if ch == obs)
    top1 = correct / n if n else None
    dists = [d for _, _, d, _ in rows if d]
    brier = sum(sum((d.get(k, 0) - (1 if k == obs else 0)) ** 2 for k in (0, 1, 2)) for _, obs, d, _ in rows if d) / len(dists) if dists else None
    pairs, rel = [], defaultdict(lambda: [0, 0])
    for _, obs, d, ch in rows:
        if not d:
            continue
        conf = d[ch]
        pairs.append((conf, int(ch == obs)))
        b = min(int(conf * 5), 4)
        rel[b][0] += int(ch == obs)
        rel[b][1] += 1
    a = auc(pairs) if pairs else None
    ece = None
    if pairs:
        ece = sum(abs(v[0] / v[1] - (b * 0.2 + 0.1)) * v[1] for b, v in rel.items() if v[1]) / len(pairs)
    # ignorance baselines under the same unit-level grouping
    uni = sum(sum((1 / 3 - (1 if k == obs else 0)) ** 2 for k in (0, 1, 2)) for _, obs, _, _ in rows) / n if n else None
    full = sum(sum(((1 if k == 2 else 0) - (1 if k == obs else 0)) ** 2 for k in (0, 1, 2)) for _, obs, _, _ in rows) / n if n else None
    return {
        "n_units": n,
        "top1_accuracy": top1,
        "auc": a,
        "brier": brier,
        "brier_uniform_baseline": uni,
        "brier_always_full_credit_baseline": full,
        "ece": ece,
        "reliability": {f"{b*20}-{b*20+20}%": {"n": v[1], "observed": (v[0] / v[1]) if v[1] else None} for b, v in sorted(rel.items())},
    }


def ci(samples, lo=2.5, hi=97.5):
    s = sorted(x for x in samples if x is not None)
    if not s:
        return None
    return [round(s[int(len(s) * lo / 100)], 4), round(s[int(len(s) * hi / 100)], 4)]


def main():
    labels, results = load()
    units = build_units(results)
    rng = random.Random(SEED)
    out = {
        "note": "One observation per unique unit. Intervals are cluster bootstraps over units, resampling units with their repeats intact.",
        "bootstrap_iters": BOOT,
        "reconciliation": {
            "calls": len(results),
            "receipts": sum(1 for arm in ("A_blind", "B_req") for _ in (DATA / "receipts" / arm).glob("*.json")),
            "unique_units": len({uid for _, uid in units}),
        },
    }

    credit_rows = {arm: [] for arm in ("A_blind", "B_req")}
    for (arm, uid), u in units.items():
        lab = labels.get(uid)
        if not lab or lab.get("recorded_credit") is None or not u["mean_credit_dist"]:
            continue
        credit_rows[arm].append((uid, int(round(lab["recorded_credit"] * 2)), u["mean_credit_dist"], u["credit_level"]))

    out["credit"] = {}
    for arm, rows in credit_rows.items():
        point = credit_metrics(rows)
        boot = defaultdict(list)
        for _ in range(BOOT):
            samp = [rows[rng.randrange(len(rows))] for _ in rows]
            m = credit_metrics(samp)
            for k in ("top1_accuracy", "auc", "brier", "ece"):
                boot[k].append(m[k])
        out["credit"][arm] = {
            "point": point,
            "ci95": {k: ci(v) for k, v in boot.items()},
            "auc_ci_includes_chance": (ci(boot["auc"]) or [0, 1])[0] < 0.5,
        }

    # gate, at unit level
    gate = {arm: [] for arm in ("A_blind", "B_req")}
    for (arm, uid), u in units.items():
        lab = labels.get(uid)
        if not lab or not lab.get("recorded_classification"):
            continue
        if not lab["entry"].startswith("unit/"):
            continue
        gate[arm].append((uid, lab, u))

    out["gate"] = {}
    for arm, rows in gate.items():
        agree = sum(1 for _, lab, u in rows if u["verdict"] == lab["recorded_classification"]) / len(rows)
        crit = [(lab, u) for _, lab, u in rows if lab["recorded_classification"] == "critical"]
        recall = sum(1 for lab, u in crit if u["verdict"] == "critical") / len(crit)
        boot_a, boot_r = [], []
        for _ in range(BOOT):
            samp = [rows[rng.randrange(len(rows))] for _ in rows]
            boot_a.append(sum(1 for _, lab, u in samp if u["verdict"] == lab["recorded_classification"]) / len(samp))
            cs = [(lab, u) for _, lab, u in samp if lab["recorded_classification"] == "critical"]
            if cs:
                boot_r.append(sum(1 for lab, u in cs if u["verdict"] == "critical") / len(cs))
        out["gate"][arm] = {
            "n_units": len(rows),
            "n_critical": len(crit),
            "agreement": round(agree, 4),
            "agreement_ci95": ci(boot_a),
            "critical_recall": f"{sum(1 for lab, u in crit if u['verdict']=='critical')}/{len(crit)}",
            "critical_recall_ci95": ci(boot_r),
            "repeats_unanimous_verdict": round(sum(1 for _, _, u in rows if u["verdict_unanimous"]) / len(rows), 3),
        }

    # threshold utility at unit level, with the honest denominator
    sweep = []
    for arm in ("A_blind",):
        rows = gate[arm]
        for t in (0.1, 0.2, 0.3, 0.4, 0.5, 0.6):
            auto = [r for r in rows if r[2]["p_critical"] < t]
            sweep.append({
                "arm": arm,
                "threshold": t,
                "auto_cleared": len(auto),
                "of_units": len(rows),
                "criticals_auto_cleared": sum(1 for r in rows if r[1]["recorded_classification"] == "critical" and r[2]["p_critical"] < t),
                "criticals_total": sum(1 for r in rows if r[1]["recorded_classification"] == "critical"),
            })
    out["threshold_utility_unit_level"] = sweep

    # stability, restated descriptively
    out["stability_descriptive"] = {
        "verdict_flip_rate": {},
        "credit_flip_rate": {},
        "framing": "Descriptive run-to-run instability on identical input. Not a confidence interval, not applicable to metrics that do not repeat.",
    }
    for arm in ("A_blind", "B_req"):
        n = sum(1 for (a, _) in units if a == arm)
        vf = sum(1 for (a, _), u in units.items() if a == arm and not u["verdict_unanimous"])
        cf = sum(1 for (a, _), u in units.items() if a == arm and not u["credit_level_unanimous"])
        out["stability_descriptive"]["verdict_flip_rate"][arm] = round(vf / n, 3)
        out["stability_descriptive"]["credit_flip_rate"][arm] = round(cf / n, 3)

    (DATA / "uncertainty.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))

    print(json.dumps(out["reconciliation"], indent=1))
    print("\n== credit, one observation per unit, cluster bootstrap over units ==")
    for arm, v in out["credit"].items():
        p, c = v["point"], v["ci95"]
        print(f"  {arm}  n={p['n_units']} units")
        print(f"    top1  {p['top1_accuracy']:.3f}  CI {c['top1_accuracy']}")
        print(f"    AUC   {p['auc']:.3f}  CI {c['auc']}   {'<-- includes chance' if v['auc_ci_includes_chance'] else ''}")
        print(f"    Brier {p['brier']:.3f}  CI {c['brier']}   (uniform {p['brier_uniform_baseline']:.3f}, always-full {p['brier_always_full_credit_baseline']:.3f})")
        print(f"    ECE   {p['ece']:.3f}  CI {c['ece']}")
        print(f"    reliability {p['reliability']}")
    print("\n== gate, one observation per unit ==")
    for arm, v in out["gate"].items():
        print(f"  {arm}: n={v['n_units']} criticals={v['n_critical']} agreement={v['agreement']} CI {v['agreement_ci95']} recall={v['critical_recall']} CI {v['critical_recall_ci95']}")
    print("\n== threshold utility (unit level, A_blind) ==")
    for s in out["threshold_utility_unit_level"]:
        print(f"  t={s['threshold']:.1f} auto-cleared {s['auto_cleared']}/{s['of_units']} criticals missed {s['criticals_auto_cleared']}/{s['criticals_total']}")
    print("\n== stability (descriptive) ==")
    print(" ", json.dumps({k: v for k, v in out["stability_descriptive"].items() if k != "framing"}))


if __name__ == "__main__":
    main()
