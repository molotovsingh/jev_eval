"""Analysis of the legal T1 run, exactly as LEGAL-CONTRACT-v2 §6-§7 predeclare. Local only.

Item score  mean P(true) over successful repeats. Decision: > 0.5 true, < 0.5 false, = 0.5 or < 2 successes -> none.
Headline    test half only. Dev is used only to fit the lexical threshold (and was used for the G3 audit).
Metrics     AUC of the unsupported score (1 - mean P) for detecting unsupported claims; all-item accuracy (no
            decision counts as wrong) and decided-item accuracy; confusion; per-plant-type recall (descriptive);
            flip rate; cost per call and p50 latency.
Baselines   majority class (ties -> true); lexical Jaccard with threshold fitted on dev (ties -> lower threshold).
Paired      Jev minus baseline on identical test items; percentile bootstrap over source groups, 95%, 10,000
            resamples, seed 20261014; one-class resamples redrawn (up to 1,000 per draw) and counted.

Usage (repo root):  python3 -m jev_eval.legal_analyze
Output:             data/legal/analysis.json
"""

from __future__ import annotations

import json
import random
import statistics
from collections import Counter, defaultdict

from jev_eval.analyze import DATA, auc
from jev_eval.legal_g3 import jaccard

LEGAL = DATA / "legal"
B, SEED, ALPHA = 10_000, 20261014, 0.05


def decide(p):
    if p is None:
        return None
    return True if p > 0.5 else False if p < 0.5 else None


def main() -> None:
    items = {json.loads(l)["item_id"]: json.loads(l) for l in (LEGAL / "items_final.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()}
    res = [json.loads(l) for l in (LEGAL / "results.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    by = defaultdict(list)
    for r in res:
        if r.get("ok"):
            by[r["item_id"]].append(r)

    rows = []
    for iid, it in items.items():
        rs = by.get(iid, [])
        ps = [r["noul"] for r in rs if r.get("noul") is not None]
        mp = statistics.mean(ps) if len(ps) >= 2 else None
        per_rep = {decide(p) for p in ps if decide(p) is not None}
        rows.append({**it, "n_ok": len(ps), "mean_p": mp, "pred": decide(mp),
                     "flip": len(per_rep) > 1, "lex": jaccard(it["claim"], it["passage"])})

    dev = [r for r in rows if r["split"] == "dev"]
    test = [r for r in rows if r["split"] == "test"]

    # Lexical threshold fitted on dev only: predict supported iff Jaccard >= t; maximise accuracy, ties -> lower t.
    cands = sorted({r["lex"] for r in dev})
    best_t, best_acc = None, -1.0
    for t in cands:
        acc = sum((r["lex"] >= t) == r["label"] for r in dev) / len(dev)
        if acc > best_acc:
            best_t, best_acc = t, acc

    def jev_correct(r):
        return r["pred"] is not None and r["pred"] == r["label"]

    def lex_correct(r):
        return (r["lex"] >= best_t) == r["label"]

    maj_label = Counter(r["label"] for r in test).most_common()
    maj = True if len(maj_label) > 1 and maj_label[0][1] == maj_label[1][1] else maj_label[0][0]

    def maj_correct(r):
        return maj == r["label"]

    def summarize(S):
        decided = [r for r in S if r["pred"] is not None]
        tp = sum(1 for r in S if r["pred"] is False and not r["label"])   # unsupported caught
        fn = sum(1 for r in S if r["pred"] is not False and not r["label"])
        fp = sum(1 for r in S if r["pred"] is False and r["label"])      # supported wrongly flagged
        tn = sum(1 for r in S if r["pred"] is True and r["label"])
        scored = [r for r in S if r["mean_p"] is not None]
        return {
            "n_items": len(S), "n_supported": sum(r["label"] for r in S), "n_unsupported": sum(not r["label"] for r in S),
            "auc_unsupported_score": auc([(1 - r["mean_p"], 0 if r["label"] else 1) for r in scored]),
            "all_item_accuracy": round(sum(jev_correct(r) for r in S) / len(S), 3),
            "decided_item_accuracy": round(sum(jev_correct(r) for r in decided) / len(decided), 3) if decided else None,
            "no_decision": len(S) - len(decided),
            "confusion_unsupported_positive": {"caught": tp, "missed": fn, "false_alarm": fp, "correct_clear": tn},
            "flip_rate": round(sum(r["flip"] for r in S) / len(S), 3),
            "lexical_accuracy": round(sum(lex_correct(r) for r in S) / len(S), 3),
            "majority_accuracy": round(sum(maj_correct(r) for r in S) / len(S), 3),
        }

    out = {"lexical_threshold_fit_on_dev": round(best_t, 4), "lexical_dev_accuracy": round(best_acc, 3),
           "majority_class_test": "supported" if maj else "unsupported",
           "test": summarize(test), "dev_for_information": summarize(dev)}

    # Per plant type (test, descriptive): recall on planted items, and clean-item accuracy
    out["test_by_plant_type"] = {}
    for pt in sorted({r["pair_plant_type"] for r in test}):
        S = [r for r in test if r["pair_plant_type"] == pt]
        pl, cl = [r for r in S if not r["label"]], [r for r in S if r["label"]]
        out["test_by_plant_type"][pt] = {
            "planted_caught": f"{sum(r['pred'] is False for r in pl)}/{len(pl)}",
            "clean_cleared": f"{sum(r['pred'] is True for r in cl)}/{len(cl)}",
            "auc": auc([(1 - r["mean_p"], 0 if r["label"] else 1) for r in S if r["mean_p"] is not None]),
        }
    out["test_by_subtype"] = {
        st: f"{sum(r['pred'] is False for r in test if r['pair_plant_subtype'] == st and not r['label'])}/"
            f"{sum(1 for r in test if r['pair_plant_subtype'] == st and not r['label'])} planted caught"
        for st in sorted({r["pair_plant_subtype"] for r in test})}

    # Paired bootstrap over source groups (test half)
    groups = defaultdict(list)
    for r in test:
        groups[r["group"]].append(r)
    gkeys = sorted(groups)
    rng = random.Random(SEED)

    def boot(stat):
        vals, redraws = [], 0
        for _ in range(B):
            for _try in range(1000):
                sample = [r for g in (gkeys[rng.randrange(len(gkeys))] for _ in gkeys) for r in groups[g]]
                v = stat(sample)
                if v is not None:
                    break
                redraws += 1
            vals.append(v)
        vals.sort()
        return [round(vals[int(B * ALPHA / 2)], 4), round(vals[int(B * (1 - ALPHA / 2)) - 1], 4)], redraws

    def acc_diff(base):
        return lambda S: sum(jev_correct(r) - base(r) for r in S) / len(S)

    def auc_diff_lex(S):
        a = auc([(1 - r["mean_p"], 0 if r["label"] else 1) for r in S if r["mean_p"] is not None])
        b = auc([(-r["lex"], 0 if r["label"] else 1) for r in S])
        return None if a is None or b is None else a - b

    out["paired_test"] = []
    for name, fn in (("accuracy: Jev minus majority", acc_diff(maj_correct)),
                     ("accuracy: Jev minus lexical", acc_diff(lex_correct)),
                     ("AUC: Jev minus lexical", auc_diff_lex)):
        point = fn(test)
        ci, redraws = boot(fn)
        out["paired_test"].append({
            "comparison": name, "point": round(point, 4), "ci95": ci, "one_class_redraws": redraws,
            "reading": "advantage demonstrated under this analysis" if ci[0] > 0 else
                       "no demonstrated advantage under this analysis" if ci[0] <= 0 <= ci[1] else "baseline better"})
    out["source_groups_test"] = len(gkeys)

    lat = sorted(r["latency_s"] for r in res if r.get("ok"))
    out["cost"] = {"requests": len(res), "ok": sum(1 for r in res if r.get("ok")),
                   "total_usd": round(sum(r.get("cost") or 0 for r in res), 7),
                   "per_call_usd": round(sum(r.get("cost") or 0 for r in res) / len(res), 8),
                   "p50_latency_s": lat[len(lat) // 2], "builds": sorted({r.get("model_reported") for r in res})}

    (LEGAL / "analysis.json").write_text(json.dumps(out, indent=1, default=str), encoding="utf-8")
    print(json.dumps(out, indent=1, default=str))


if __name__ == "__main__":
    main()
