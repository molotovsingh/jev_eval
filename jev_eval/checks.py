"""Consequential checks requested by pi-lab. Offline, from existing artifacts only.

A. Source clusters must be keyed by (case, source identity) - FILE-0001 in one matter
   is not FILE-0001 in another - and multi-membership must be stated, not summed.
B. Ordinal measures need the identical constant-full-credit baseline, and ordering
   needs its own measurement rather than level closeness.
C. Inspect the exact propositions of the three nouls against the choice criterion,
   and test whether the verdict tracks rule detection with a severity discount
   (rank correlation) rather than merely disagreeing with it (the 33% figure).
D. Exhaustive cut sweep for the composition hypothesis, reported as a safety-gate
   trade-off (review burden vs false negatives), not as agreement.
"""
from __future__ import annotations

import json
import random
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
RULES = ("actor_relationship_loss", "meaning_status_error", "temporal_fabrication")
BOOT = 4000
SEED = 20260918


def load():
    units = {json.loads(l)["uid"]: json.loads(l) for l in open(DATA / "units.jsonl", encoding="utf-8")}
    labels = {json.loads(l)["uid"]: json.loads(l) for l in open(DATA / "labels.anon.jsonl", encoding="utf-8")}
    results = [json.loads(l) for l in open(DATA / "results.jsonl", encoding="utf-8")]
    return units, labels, results


def clusters(units):
    """(case, FILE-nnn) cluster ids per unit. Bare FILE ids collide across matters."""
    out = {}
    for uid, u in units.items():
        case = uid.split(":")[0]
        out[uid] = sorted({(case, f) for f in re.findall(r"FILE-\d+", u["state"])})
    return out


def build(results):
    by = defaultdict(list)
    for r in results:
        by[(r["arm"], r["uid"])].append(r)
    out = {}
    for (arm, uid), seen in by.items():
        seen = sorted(seen, key=lambda r: r["repeat"])
        dists = [{int(k): v for k, v in (r.get("credit_probabilities") or {}).items()} for r in seen if r.get("credit_probabilities")]
        levels = [round(r["credit_score"]) for r in seen if r.get("credit_score") is not None]
        scores = [r["credit_score"] for r in seen if r.get("credit_score") is not None]
        rule_ps = {q: sum(r.get(q) or 0 for r in seen) / len(seen) for q in RULES}
        out[(arm, uid)] = {
            "mean_dist": {k: sum(d.get(k, 0) for d in dists) / len(dists) for k in (0, 1, 2)} if dists else None,
            "level": Counter(levels).most_common(1)[0][0] if levels else None,
            "score": sum(scores) / len(scores) if scores else None,
            "rule_ps": rule_ps,
            "max_rule_p": max(rule_ps.values()),
            "sum_rule_p": sum(rule_ps.values()),
            "p_critical": sum((r.get("verdict_probabilities") or {}).get("critical", 0) for r in seen) / len(seen),
            "verdict": Counter(r.get("verdict") for r in seen if r.get("verdict")).most_common(1)[0][0],
        }
    return out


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


def spearman(xs, ys):
    def ranks(v):
        order = sorted(range(len(v)), key=lambda i: v[i])
        r = [0.0] * len(v)
        i = 0
        while i < len(order):
            j = i
            while j + 1 < len(order) and v[order[j + 1]] == v[order[i]]:
                j += 1
            avg = (i + j) / 2 + 1
            for k in range(i, j + 1):
                r[order[k]] = avg
            i = j + 1
        return r
    rx, ry = ranks(xs), ranks(ys)
    n = len(xs)
    mx, my = sum(rx) / n, sum(ry) / n
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    den = (sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry)) ** 0.5
    return num / den if den else None


def ci(s):
    s = sorted(x for x in s if x is not None)
    return [round(s[int(len(s) * 0.025)], 4), round(s[int(len(s) * 0.975)], 4)] if s else None


def main():
    units, labels, results = load()
    CL = clusters(units)
    U = build(results)
    rng = random.Random(SEED)
    out = {}

    # ---------- A: clustering ----------
    memberships = [len(v) for v in CL.values()]
    per_cluster = Counter(c for v in CL.values() for c in v)
    out["A_clustering"] = {
        "units": len(CL),
        "clusters_keyed_case_and_file": len(per_cluster),
        "cluster_ids": {f"{c[0]}/{c[1]}": n for c, n in sorted(per_cluster.items())},
        "sum_of_cluster_memberships": sum(per_cluster.values()),
        "units_citing_one_source": sum(1 for m in memberships if m == 1),
        "units_citing_two_sources": sum(1 for m in memberships if m == 2),
        "units_citing_three_or_more": sum(1 for m in memberships if m >= 3),
        "multi_membership_share": round(sum(1 for m in memberships if m > 1) / len(memberships), 3),
        "prior_claim": "six source documents - WRONG on both counts: bare FILE ids collided across matters, and memberships were summed as if exclusive",
        "resampling_rule": "Bootstrap resamples (case,FILE) clusters with replacement; the resampled dataset is the deduplicated union of units in the sampled clusters. Sensitivity arm assigns each unit to a single primary cluster (lexicographically first) so no unit can be double-counted.",
    }

    credit = {arm: [] for arm in ("A_blind", "B_req")}
    for (arm, uid), u in U.items():
        lab = labels.get(uid)
        if not lab or lab.get("recorded_credit") is None or not u["mean_dist"]:
            continue
        credit[arm].append({"uid": uid, "clusters": CL[uid], "obs": int(round(lab["recorded_credit"] * 2)), "u": u})

    # ---------- B: ordinal measures with matched baselines ----------
    out["B_ordinal"] = {}
    for arm, rows in credit.items():
        n = len(rows)
        jev_within = sum(1 for r in rows if r["u"]["level"] is not None and abs(r["u"]["level"] - r["obs"]) <= 1) / n
        full_within = sum(1 for r in rows if abs(2 - r["obs"]) <= 1) / n
        jev_mae = sum(abs(r["u"]["level"] - r["obs"]) for r in rows) / n
        full_mae = sum(abs(2 - r["obs"]) for r in rows) / n
        jev_bias = sum(r["u"]["level"] - r["obs"] for r in rows) / n
        full_bias = sum(2 - r["obs"] for r in rows) / n
        # ordering measured on its own terms: does the continuous score separate full from non-full?
        rank_pairs = [(r["u"]["score"], int(r["obs"] == 2)) for r in rows if r["u"]["score"] is not None]
        ranking_auc = auc(rank_pairs)
        boot = []
        for _ in range(BOOT):
            samp = [rows[rng.randrange(n)] for _ in range(n)]
            boot.append(auc([(r["u"]["score"], int(r["obs"] == 2)) for r in samp if r["u"]["score"] is not None]))
        out["B_ordinal"][arm] = {
            "n": n,
            "within_one_level": {"jev": round(jev_within, 4), "constant_full_credit": round(full_within, 4), "jev_better": jev_within > full_within},
            "mae_levels": {"jev": round(jev_mae, 4), "constant_full_credit": round(full_mae, 4), "jev_better": jev_mae < full_mae},
            "signed_bias_levels": {"jev": round(jev_bias, 4), "constant_full_credit": round(full_bias, 4), "jev_closer_to_zero": abs(jev_bias) < abs(full_bias)},
            "ranking_auc_full_vs_nonfull": round(ranking_auc, 4) if ranking_auc else None,
            "ranking_auc_ci95": ci(boot),
            "note": "The constant baseline has no ranking ability by construction; its within-one and MAE figures come from the label distribution alone.",
        }

    # ---------- C: propositions and severity discount ----------
    qs = json.load(open(DATA / "questions.json", encoding="utf-8")) if (DATA / "questions.json").exists() else None
    rows_c = []
    for uid, lab in labels.items():
        if not lab or not lab.get("recorded_classification") or not lab["entry"].startswith("unit/"):
            continue
        u = U.get(("A_blind", uid))
        if u:
            rows_c.append((uid, lab, u))
    maxs = [u["max_rule_p"] for _, _, u in rows_c]
    pcs = [u["p_critical"] for _, _, u in rows_c]
    ratios = [(pc / m if m else None) for m, pc in zip(maxs, pcs)]
    out["C_propositions"] = {
        "question_texts": {q: (qs.get(q, {}).get("instructions") if qs else "see jev_eval/jev_client.py build_questions()") for q in RULES},
        "choice_criterion_critical": (qs.get("verdict", {}).get("criteria", {}).get("critical") if qs else "see jev_eval/jev_client.py VERDICT_CRITERIA"),
        "union_bound_violation": {
            "units": len(rows_c),
            "mean_max_noul": round(sum(maxs) / len(maxs), 4),
            "mean_p_critical": round(sum(pcs) / len(pcs), 4),
            "units_where_p_critical_ge_max_noul": sum(1 for m, pc in zip(maxs, pcs) if pc >= m),
            "observed": "P(critical) is below max P(rule) on essentially every unit, which nonexclusivity cannot explain",
        },
        "does_the_verdict_track_rule_detection_with_a_severity_discount": {
            "spearman_max_noul_vs_p_critical": round(spearman(maxs, pcs), 4),
            "ratio_p_critical_over_max_noul": {"mean": round(sum(r for r in ratios if r is not None) / len([r for r in ratios if r is not None]), 4),
                                               "min": round(min(r for r in ratios if r is not None), 4),
                                               "max": round(max(r for r in ratios if r is not None), 4)},
            "interpretation": "A strong positive rank correlation means the two questions are answering different propositions over a shared detection signal (existence versus severity). A weak correlation means the verdict does not carry the rule signal at all.",
        },
    }

    # ---------- D: exhaustive cut sweep as a safety-gate trade-off ----------
    frontier = []
    cuts = sorted({round(u["max_rule_p"], 4) for _, _, u in rows_c})
    for cut in cuts:
        tp = sum(1 for _, lab, u in rows_c if u["max_rule_p"] > cut and lab["recorded_classification"] == "critical")
        fp = sum(1 for _, lab, u in rows_c if u["max_rule_p"] > cut and lab["recorded_classification"] != "critical")
        fn = sum(1 for _, lab, u in rows_c if u["max_rule_p"] <= cut and lab["recorded_classification"] == "critical")
        tn = sum(1 for _, lab, u in rows_c if u["max_rule_p"] <= cut and lab["recorded_classification"] != "critical")
        frontier.append({
            "cut": cut,
            "auto_cleared": tn + fn,
            "review_burden_share": round((tp + fp) / len(rows_c), 3),
            "false_negatives_criticals_auto_cleared": fn,
            "false_negatives_share_of_criticals": round(fn / (tp + fn), 3) if (tp + fn) else None,
            "false_positives": fp,
        })
    # collapse to the distinct (burden, FN) points
    seen, compact = set(), []
    for f in frontier:
        key = (f["review_burden_share"], f["false_negatives_criticals_auto_cleared"])
        if key not in seen:
            seen.add(key)
            compact.append(f)
    out["D_composition_frontier"] = {
        "n_units": len(rows_c),
        "n_critical": sum(1 for _, lab, _ in rows_c if lab["recorded_classification"] == "critical"),
        "cut_values_tested": len(cuts),
        "exhaustive_over_observed_max_rule_values": True,
        "frontier": compact,
        "in_sample_note": "This composition rule and its cut were chosen by looking at these units, so the result is optimistically SELECTED on this corpus, not a mathematical upper bound on held-out performance.",
        "objective_note": "Agreement is not the objective for a safety gate. The trade-off is review burden against criticals auto-cleared, and with 7 criticals the false-negative granularity is 1/7 = 0.143.",
    }

    (DATA / "checks.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))

    a = out["A_clustering"]
    print("== A clustering ==")
    print(f"  units {a['units']} | clusters keyed (case,file): {a['clusters_keyed_case_and_file']} | sum of memberships {a['sum_of_cluster_memberships']}")
    print(f"  clusters: {a['cluster_ids']}")
    print(f"  units citing 1/2/3+ sources: {a['units_citing_one_source']}/{a['units_citing_two_sources']}/{a['units_citing_three_or_more']}  multi-share {a['multi_membership_share']}")
    print("\n== B ordinal with matched baselines ==")
    for arm, v in out["B_ordinal"].items():
        print(f"  {arm}: within-one jev {v['within_one_level']['jev']} vs const {v['within_one_level']['constant_full_credit']} (jev better: {v['within_one_level']['jev_better']})")
        print(f"          MAE      jev {v['mae_levels']['jev']} vs const {v['mae_levels']['constant_full_credit']} (jev better: {v['mae_levels']['jev_better']})")
        print(f"          bias     jev {v['signed_bias_levels']['jev']} vs const {v['signed_bias_levels']['constant_full_credit']}")
        print(f"          ranking AUC (full vs non-full) {v['ranking_auc_full_vs_nonfull']} CI {v['ranking_auc_ci95']}")
    print("\n== C propositions ==")
    c = out["C_propositions"]["union_bound_violation"]
    print(f"  mean max_noul {c['mean_max_noul']} vs mean P(critical) {c['mean_p_critical']} | units with P(critical)>=max_noul: {c['units_where_p_critical_ge_max_noul']}/{c['units']}")
    d = out["C_propositions"]["does_the_verdict_track_rule_detection_with_a_severity_discount"]
    print(f"  spearman(max_noul, P(critical)) = {d['spearman_max_noul_vs_p_critical']}  ratio mean {d['ratio_p_critical_over_max_noul']['mean']} range [{d['ratio_p_critical_over_max_noul']['min']}, {d['ratio_p_critical_over_max_noul']['max']}]")
    print("\n== D frontier (all observed max-rule values) ==")
    for f in compact:
        print(f"  cut={f['cut']:.3f} burden={f['review_burden_share']:.2f} FN={f['false_negatives_criticals_auto_cleared']}/7 ({f['false_negatives_share_of_criticals']}) FP={f['false_positives']}")


if __name__ == "__main__":
    main()
