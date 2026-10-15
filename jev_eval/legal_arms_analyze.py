"""Analysis for the arms frozen in data/legal/ARMS-v1.md (claim-only control; ScaleDown classify-1). Local only.

Scoring is identical to legal_analyze.py: item score = mean P(true) over successful repeats (claim-only arms have one
repeat, so the single value is used); decision > 0.5 true, < 0.5 false, = 0.5 none. Headline = test half.

Usage (repo root):  python3 -m jev_eval.legal_arms_analyze
Output:             data/legal/analysis_arms_v1.json
"""

from __future__ import annotations

import json
import random
import statistics
from collections import defaultdict

from jev_eval.analyze import DATA, auc

LEGAL = DATA / "legal"
B, SEED, ALPHA = 10_000, 20261014, 0.05
FILES = {
    "jev_main": "results.jsonl",
    "jev_claim_only": "results_jev_claim_only.jsonl",
    "scaledown_main": "results_scaledown_main.jsonl",
    "scaledown_claim_only": "results_scaledown_claim_only.jsonl",
}
FILES_V2 = {"decider_main": "results_decider_main.jsonl", "decider_claim_only": "results_decider_claim_only.jsonl"}
COMPARISONS = {"v1": [("jev_main", "scaledown_main")],
               "v2": [("jev_main", "decider_main"), ("scaledown_main", "decider_main")]}


def load_scores(fname: str, min_ok: int) -> tuple[dict, list]:
    by = defaultdict(list)
    raw = [json.loads(l) for l in (LEGAL / fname).read_text(encoding="utf-8").splitlines() if l.strip()]
    for r in raw:
        if r.get("ok") and r.get("noul") is not None:
            by[r["item_id"]].append(r["noul"])
    scores = {k: statistics.mean(v) for k, v in by.items() if len(v) >= min_ok}
    flips = {k: len({p > 0.5 for p in v if p != 0.5}) > 1 for k, v in by.items()}
    return {"score": scores, "flip": flips}, raw


def q1_reading(a: float) -> str:
    if a >= 0.90:
        return "score is mostly claim-internal: main result is NOT evidence of source-fidelity checking"
    if a <= 0.65:
        return "passage drives the result: main result stands as fidelity checking on this fixture"
    return "mixed: report both, claim neither reading"


def main(version: str = "v1") -> None:
    files = dict(FILES, **(FILES_V2 if version == "v2" else {}))
    items = {json.loads(l)["item_id"]: json.loads(l) for l in (LEGAL / "items_final.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()}
    test = [i for i in items.values() if i["split"] == "test"]
    pairs_test = sorted({i["pair_id"] for i in test})
    arms, raws = {}, {}
    for arm, f in files.items():
        arms[arm], raws[arm] = load_scores(f, 1 if "claim_only" in arm else 2)

    def metrics(arm):
        sc = arms[arm]["score"]
        S = [i for i in test if i["item_id"] in sc]
        pred = lambda i: (sc[i["item_id"]] > 0.5) if sc[i["item_id"]] != 0.5 else None
        planted = [i for i in S if not i["label"]]
        clean = [i for i in S if i["label"]]
        order = [p for p in pairs_test if f"{p}:clean" in sc and f"{p}:planted" in sc]
        res = raws[arm]
        lat = sorted(r["latency_s"] for r in res if r.get("ok"))
        return {
            "n_items_scored": len(S),
            "auc_unsupported": round(auc([(1 - sc[i["item_id"]], 0 if i["label"] else 1) for i in S]), 4),
            "all_item_accuracy": round(sum(pred(i) is not None and pred(i) == i["label"] for i in S) / len(S), 3),
            "planted_caught": f"{sum(pred(i) is False for i in planted)}/{len(planted)}",
            "clean_wrongly_flagged": f"{sum(pred(i) is False for i in clean)}/{len(clean)}",
            "pair_ordering_clean_above_planted": f"{sum(sc[p + ':clean'] > sc[p + ':planted'] for p in order)}/{len(order)}",
            "pair_ties": sum(sc[p + ":clean"] == sc[p + ":planted"] for p in order),
            "flip_rate": round(sum(arms[arm]["flip"].get(i["item_id"], False) for i in S) / len(S), 3),
            "requests": len(res), "failed": sum(1 for r in res if not r.get("ok")),
            "cost_usd": round(sum(r.get("cost") or 0 for r in res), 7),
            "per_call_usd": round(sum(r.get("cost") or 0 for r in res) / len(res), 8),
            "p50_latency_s": lat[len(lat) // 2] if lat else None,
            "builds": sorted({r.get("model_reported") for r in res}),
        }

    out = {"frozen": f"data/legal/ARMS-{version}.md", "test_half": {a: metrics(a) for a in arms}}

    # Q1 per model: claim-only AUC under the frozen reading
    out["Q1"] = {}
    for m in sorted({a.rsplit("_", 1)[0] if a.endswith("_main") else a.replace("_claim_only", "") for a in arms}):
        a = out["test_half"][f"{m}_claim_only"]["auc_unsupported"]
        out["Q1"][m] = {"main_auc": out["test_half"][f"{m}_main"]["auc_unsupported"], "claim_only_auc": a, "reading": q1_reading(a)}

    # Q2: paired bootstrap, first arm minus second arm, over source groups (test)
    groups = defaultdict(list)
    for i in test:
        groups[i["group"]].append(i)
    gk = sorted(groups)

    def acc(sc, S):
        return sum((sc[i["item_id"]] > 0.5) == i["label"] for i in S if sc[i["item_id"]] != 0.5) / len(S)

    def a_u(sc, S):
        return auc([(1 - sc[i["item_id"]], 0 if i["label"] else 1) for i in S])

    out["Q2_paired"] = []
    for first, second in COMPARISONS[version]:
        sj, ss = arms[first]["score"], arms[second]["score"]
        rng = random.Random(SEED)
        for name, f in (("accuracy", acc), ("AUC", a_u)):
            point = f(sj, test) - f(ss, test)
            vals, redraws = [], 0
            for _ in range(B):
                for _try in range(1000):
                    S = [i for g in (gk[rng.randrange(len(gk))] for _ in gk) for i in groups[g]]
                    x, y = f(sj, S), f(ss, S)
                    if x is not None and y is not None:
                        break
                    redraws += 1
                vals.append(x - y)
            vals.sort()
            ci = [round(vals[int(B * ALPHA / 2)], 4), round(vals[int(B * (1 - ALPHA / 2)) - 1], 4)]
            out["Q2_paired"].append({
                "comparison": f"{first} minus {second}", "metric": name, "point": round(point, 4), "ci95": ci,
                "one_class_redraws": redraws,
                "reading": f"{first} better under this analysis" if ci[0] > 0 else f"{second} better under this analysis"
                if ci[1] < 0 else "no demonstrated difference under this analysis"})

    # By subtype, planted caught (dev + test, descriptive)
    out["planted_caught_by_subtype_all_splits"] = {}
    for arm in arms:
        sc = arms[arm]["score"]
        d = {}
        for st in sorted({i["pair_plant_subtype"] for i in items.values()}):
            pl = [i for i in items.values() if i["pair_plant_subtype"] == st and not i["label"] and i["item_id"] in sc]
            d[st] = f"{sum(sc[i['item_id']] < 0.5 for i in pl)}/{len(pl)}"
        out["planted_caught_by_subtype_all_splits"][arm] = d

    (LEGAL / f"analysis_arms_{version}.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    import sys
    main(*sys.argv[1:])
