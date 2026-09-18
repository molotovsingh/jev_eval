"""Deep answers to the five questions from pi-lab. Offline, no provider calls.

Addresses, in order:

 Q1/Q2  unit -> source-file grouping, so uncertainty can be clustered by source
        document instead of by unit. Units are NOT independent: many share the
        same source file, and one generated fact can serve several units.
 Q3     deterministic composition of the rule nouls: is it evaluated, and with
        what false positives and critical misses at several cuts? Are the noul
        marginals semantically comparable to the choice distribution?
 Q4     calibration target: multiclass proper score vs top-1 confidence event,
        baselines on identical rows, repeat handling, and an ordinal view
        (exact-match accuracy is harsh on an ordered 0/0.5/1 scale).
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


def source_files(unit_row):
    """The FILE-xxxx source blocks a unit draws on, taken from its own state text."""
    return sorted(set(re.findall(r"FILE-\d+", unit_row["state"])))


def build(results):
    by = defaultdict(list)
    for r in results:
        by[(r["arm"], r["uid"])].append(r)
    out = {}
    for (arm, uid), seen in by.items():
        seen = sorted(seen, key=lambda r: r["repeat"])
        dists = [{int(k): v for k, v in (r.get("credit_probabilities") or {}).items()} for r in seen if r.get("credit_probabilities")]
        levels = [round(r["credit_score"]) for r in seen if r.get("credit_score") is not None]
        vc = Counter(levels).most_common()
        verdicts = Counter(r.get("verdict") for r in seen if r.get("verdict"))
        rule_ps = {q: sum(r.get(q) or 0 for r in seen) / len(seen) for q in RULES}
        out[(arm, uid)] = {
            "mean_dist": {k: sum(d.get(k, 0) for d in dists) / len(dists) for k in (0, 1, 2)} if dists else None,
            "first_dist": dists[0] if dists else None,
            "level_majority": vc[0][0] if vc else None,
            "level_first": levels[0] if levels else None,
            "verdict_majority": verdicts.most_common(1)[0][0] if verdicts else None,
            "rule_ps": rule_ps,
            "max_rule_p": max(rule_ps.values()),
            "sum_rule_p": sum(rule_ps.values()),
            "p_critical": sum((r.get("verdict_probabilities") or {}).get("critical", 0) for r in seen) / len(seen),
            "n_repeats": len(seen),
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


def credit_stats(rows, dist_key="mean_dist", level_key="level_majority"):
    """rows: list of (obs_level, dist, chosen_level)."""
    n = len(rows)
    if not n:
        return {}
    top1 = sum(1 for o, _, c in rows if c == o) / n
    within = sum(1 for o, _, c in rows if c is not None and abs(c - o) <= 1) / n
    mae = sum(abs(c - o) for o, _, c in rows if c is not None) / n
    bias = sum((c - o) for o, _, c in rows if c is not None) / n
    dists = [d for _, d, _ in rows if d]
    brier = sum(sum((d.get(k, 0) - (1 if k == o else 0)) ** 2 for k in (0, 1, 2)) for o, d, _ in rows if d) / len(dists) if dists else None
    pairs = [(d[c], int(c == o)) for o, d, c in rows if d and c is not None]
    return {
        "n": n,
        "top1_exact": top1,
        "within_one_level": within,
        "mae_levels": mae,
        "signed_bias_levels": bias,
        "auc_top1": auc(pairs) if pairs else None,
        "brier_multiclass": brier,
    }


def ci(samples):
    s = sorted(x for x in samples if x is not None)
    if not s:
        return None
    return [round(s[int(len(s) * 0.025)], 4), round(s[int(len(s) * 0.975)], 4)]


def main():
    units_raw, labels, results = load()
    U = build(results)
    rng = random.Random(SEED)
    out = {}

    # ---- Q1/Q2: clustering structure -------------------------------------
    files = {uid: source_files(u) for uid, u in units_raw.items()}
    all_files = Counter(f for fs in files.values() for f in fs)
    out["clustering"] = {
        "unique_units": len(units_raw),
        "unique_source_files": len(all_files),
        "units_per_source_file": dict(all_files.most_common()),
        "units_counted_once_per_file": sum(1 for fs in files.values() if fs),
        "units_with_no_file_citation": sum(1 for fs in files.values() if not fs),
        "note": "Units sharing a source file are not independent draws; one generated fact can also serve several units.",
    }

    # ---- Q4: credit calibration, clustered three ways ---------------------
    credit = {"A_blind": [], "B_req": []}
    for (arm, uid), u in U.items():
        lab = labels.get(uid)
        if not lab or lab.get("recorded_credit") is None or not u["mean_dist"]:
            continue
        credit[arm].append({"uid": uid, "files": files.get(uid, []), "obs": int(round(lab["recorded_credit"] * 2)), "u": u})

    out["credit"] = {}
    for arm, rows in credit.items():
        def rows_to_tuples(rs, dist_key, level_key):
            return [(r["obs"], r["u"][dist_key], r["u"][level_key]) for r in rs]

        point_mean = credit_stats(rows_to_tuples(rows, "mean_dist", "level_majority"))
        point_first = credit_stats(rows_to_tuples(rows, "first_dist", "level_first"))

        def boot(cluster_key):
            groups = defaultdict(list)
            for r in rows:
                keys = r[cluster_key] or ["<none>"]
                for k in keys:
                    groups[k].append(r)
            gl = list(groups.values())
            acc, aucs, briers, maes = [], [], [], []
            for _ in range(BOOT):
                samp = [r for _ in range(len(gl)) for r in gl[rng.randrange(len(gl))]]
                st = credit_stats(rows_to_tuples(samp, "mean_dist", "level_majority"))
                acc.append(st["top1_exact"]); aucs.append(st["auc_top1"]); briers.append(st["brier_multiclass"]); maes.append(st["mae_levels"])
            return {"top1": ci(acc), "auc": ci(aucs), "brier": ci(briers), "mae": ci(maes)}

        out["credit"][arm] = {
            "n_units": len(rows),
            "point_mean_distribution": point_mean,
            "point_first_repeat_only": point_first,
            "bootstrap_by_unit": boot("uid"),
            "bootstrap_by_source_file": boot("files"),
            "auc_ci_by_file_includes_chance": (boot("files")["auc"] or [0, 1])[0] < 0.5,
        }

    # ---- Q3: deterministic composition, with errors ------------------------
    comp = {}
    for arm in ("A_blind", "B_req"):
        rows = []
        for uid, lab in labels.items():
            if not lab or not lab.get("recorded_classification") or not lab["entry"].startswith("unit/"):
                continue
            u = U.get((arm, uid))
            if not u:
                continue
            rows.append((uid, lab, u))
        sweep = []
        for cut in (0.3, 0.4, 0.5, 0.6):
            # observed result of the composition hypothesis
            tp = fp = tn = fn = 0
            for uid, lab, u in rows:
                said = u["max_rule_p"] > cut
                real = lab["recorded_classification"] == "critical"
                tp += said and real
                fp += said and not real
                fn += (not said) and real
                tn += (not said) and not real
            n_crit = tp + fn
            n_non = fp + tn
            sweep.append({
                "cut": cut,
                "critical_recall": f"{tp}/{n_crit}",
                "false_criticals": f"{fp}/{n_non}",
                "agreement": round((tp + tn) / len(rows), 3),
                "true_pos": tp, "false_pos": fp, "true_neg": tn, "false_neg": fn,
            })
        # noul vs choice comparability
        sums = [u["sum_rule_p"] for _, _, u in rows]
        maxs = [u["max_rule_p"] for _, _, u in rows]
        pc = [u["p_critical"] for _, _, u in rows]
        diff = [m - p for m, p in zip(maxs, pc)]
        comp[arm] = {
            "n_units": len(rows),
            "sweep": sweep,
            "comparability": {
                "sum_of_three_noul_mean": round(sum(sums) / len(sums), 3),
                "sum_of_three_noul_min_max": [round(min(sums), 3), round(max(sums), 3)],
                "share_where_sum_exceeds_1": round(sum(1 for s in sums if s > 1) / len(sums), 3),
                "mean_max_noul_minus_p_critical": round(sum(diff) / len(diff), 3),
                "mean_max_noul": round(sum(maxs) / len(maxs), 3),
                "mean_p_critical": round(sum(pc) / len(pc), 3),
                "rank_correlation_note": "nouls are marginals over 3 independent rule questions; the choice is a joint distribution over 4 mutually exclusive verdicts",
            },
        }
    out["composition"] = comp

    (DATA / "deep.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))

    print("== Q1/Q2 clustering ==")
    c = out["clustering"]
    print(f"  {c['unique_units']} units drawn from {c['unique_source_files']} source files: {c['units_per_source_file']}")
    print(f"  units with no file citation: {c['units_with_no_file_citation']}")
    print("\n== Q3 composition hypothesis: observed error counts ==")
    for arm, v in out["composition"].items():
        print(f"  {arm} (n={v['n_units']}):")
        for s in v["sweep"]:
            print(f"    cut={s['cut']:.1f}  recall {s['critical_recall']:5s} false-criticals {s['false_criticals']:6s} agreement {s['agreement']}")
        cm = v["comparability"]
        print(f"    noul sum: mean {cm['sum_of_three_noul_mean']} range {cm['sum_of_three_noul_min_max']}, exceeds 1 in {cm['share_where_sum_exceeds_1']*100:.0f}% of units")
        print(f"    mean max-noul {cm['mean_max_noul']} vs mean P(critical) {cm['mean_p_critical']} -> gap {cm['mean_max_noul_minus_p_critical']}")
    print("\n== Q4 credit, three ways of clustering uncertainty ==")
    for arm, v in out["credit"].items():
        pm, pf = v["point_mean_distribution"], v["point_first_repeat_only"]
        print(f"  {arm} n={v['n_units']}")
        print(f"    averaged-distribution view : exact {pm['top1_exact']:.3f} within-one {pm['within_one_level']:.3f} MAE {pm['mae_levels']:.3f} bias {pm['signed_bias_levels']:+.3f} AUC {pm['auc_top1']:.3f} Brier {pm['brier_multiclass']:.3f}")
        print(f"    first-repeat-only view     : exact {pf['top1_exact']:.3f} within-one {pf['within_one_level']:.3f} MAE {pf['mae_levels']:.3f} bias {pf['signed_bias_levels']:+.3f} AUC {pf['auc_top1']:.3f} Brier {pf['brier_multiclass']:.3f}")
        print(f"    CI by unit        : top1 {v['bootstrap_by_unit']['top1']} AUC {v['bootstrap_by_unit']['auc']}")
        print(f"    CI by source file : top1 {v['bootstrap_by_source_file']['top1']} AUC {v['bootstrap_by_source_file']['auc']}")
        print(f"    AUC CI by file includes chance: {v['auc_ci_by_file_includes_chance']}")


if __name__ == "__main__":
    main()
