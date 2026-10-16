"""Versioned scorecards. SCORECARD_VERSION changes whenever any metric definition changes; old scorecards are kept.

Definitions are the ones the studies predeclared, frozen here so every model is scored identically:

legal_t1_v1   (LEGAL-CONTRACT-v2 §6-§7, ARMS-v1/v2)
  item score = mean P(true) over successful repeats; need >= min(2, repeats) successes, else no decision
  decision: > 0.5 supported, < 0.5 unsupported, = 0.5 no decision. Headline = TEST half.
  AUC: unsupported score (1 - item score) detecting planted items. All-item accuracy counts no decision as wrong.
  Intervals: percentile bootstrap over source groups (each group = one clean/planted pair), 10,000, seed 20261014.
  Baselines (model-independent): majority class; lexical Jaccard with threshold fitted on dev.

case_timeline_v1   (reanalyze_unit.py, SCALEDOWN/DECIDER contracts)
  unit level: each unit contributes one value per metric (its repeats averaged)
  gate: modal verdict over repeats, tie -> critical iff mean P(critical) >= 0.5; 20 labelled units, 7 criticals
  credit exact: round(credit_score) == recorded level; top-1: argmax(credit_probabilities); Brier; ECE (5 bins)
  coherence: (max rule P > 0.5) == (verdict == critical), per repeat, averaged per unit
  Intervals: percentile bootstrap over units, 10,000, seed 20261014 (gate intervals descriptive: 20 units).
  Baselines: gate majority (always noncritical); credit always-full.
Every number is agreement with the fixture's labels, not accuracy.
"""

from __future__ import annotations

import hashlib
import json
import random
import statistics
from collections import Counter, defaultdict
from pathlib import Path

from jev_eval.analyze import DATA, auc
from jev_eval.legal_g3 import jaccard
from jev_eval.suite import fixtures
from jev_eval.suite.runner import RUNS, run_dir

SCORECARD_VERSION = 1
SCORECARDS = DATA / "suite" / "scorecards"
B, SEED, ALPHA = 10_000, 20261014, 0.05
RULE_KEYS = ["actor_relationship_loss", "meaning_status_error", "temporal_fabrication"]


def _r(x, n=4):
    return None if x is None else round(float(x), n)


def _pct(vals: list[float]) -> list[float]:
    vals = sorted(vals)
    return [_r(vals[int(B * ALPHA / 2)]), _r(vals[int(B * (1 - ALPHA / 2)) - 1])]


def _boot_groups(groups: dict, stat, seed: int = SEED) -> list[float] | None:
    keys = sorted(groups)
    rng = random.Random(seed)
    vals = []
    for _ in range(B):
        sample = [x for k in (keys[rng.randrange(len(keys))] for _ in keys) for x in groups[k]]
        v = stat(sample)
        if v is not None:
            vals.append(v)
    return _pct(vals) if len(vals) == B else None


def read_rows(d: Path) -> list[dict]:
    p = d / "results.jsonl"
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()] if p.exists() else []


def ops(rows: list[dict]) -> dict:
    ok = [r for r in rows if r.get("ok")]
    lat = sorted(r["latency_s"] for r in ok if r.get("latency_s") is not None)
    tok = [(r.get("usage") or {}).get("input_tokens") for r in ok if (r.get("usage") or {}).get("input_tokens") is not None]
    cost = sum(float(r.get("cost") or (r.get("usage") or {}).get("cost") or 0) for r in rows)
    return {"requests": len(rows), "ok": len(ok), "failed": len(rows) - len(ok),
            "builds": sorted({r.get("model_reported") for r in ok}), "cost_usd": _r(cost, 7),
            "cost_per_call_usd": _r(cost / len(rows), 9) if rows else None,
            "input_tokens_per_call": _r(statistics.mean(tok), 1) if tok else None,
            "p50_latency_s": lat[len(lat) // 2] if lat else None}


# --- legal_t1_v1 -----------------------------------------------------------------------------------------------------

def legal_item_scores(fx: fixtures.Fixture, mode: str, rows: list[dict]) -> tuple[dict, dict]:
    """item_id -> mean P(supported) over successful repeats (needs >= min(2, repeats)); item_id -> decision flipped."""
    need = min(2, fx.modes[mode].repeats)
    by = defaultdict(list)
    for r in rows:
        if r.get("ok") and (r.get("answers") or {}).get("supported") is not None:
            by[r["item_id"]].append(r["answers"]["supported"])
    score = {k: statistics.mean(v) for k, v in by.items() if len(v) >= need}
    flip = {k: len({p > 0.5 for p in v if p != 0.5}) > 1 for k, v in by.items()}
    return score, flip


def legal_pred(score: dict, iid: str):
    s = score.get(iid)
    return None if s is None or s == 0.5 else s > 0.5


def score_legal(fx: fixtures.Fixture, mode: str, rows: list[dict]) -> dict:
    items = {r["item_id"]: r for r in fx.records()}
    score, flip = legal_item_scores(fx, mode, rows)

    def pred(iid):
        return legal_pred(score, iid)

    def summary(S):
        sc = [i for i in S if i["item_id"] in score]
        planted, clean = [i for i in S if not i["label"]], [i for i in S if i["label"]]
        pairs = sorted({i["pair_id"] for i in S})
        both = [p for p in pairs if f"{p}:clean" in score and f"{p}:planted" in score]
        return {
            "n_items": len(S),
            "auc_unsupported": _r(auc([(1 - score[i["item_id"]], 0 if i["label"] else 1) for i in sc])),
            "all_item_accuracy": _r(sum(pred(i["item_id"]) == i["label"] for i in S) / len(S)),
            "no_decision": sum(pred(i["item_id"]) is None for i in S),
            "unsupported_caught": sum(pred(i["item_id"]) is False for i in planted),
            "unsupported_missed": sum(pred(i["item_id"]) is not False for i in planted),
            "supported_wrongly_flagged": sum(pred(i["item_id"]) is False for i in clean),
            "pairs_clean_above_planted": sum(score[p + ":clean"] > score[p + ":planted"] for p in both),
            "pairs_tied": sum(score[p + ":clean"] == score[p + ":planted"] for p in both),
            "pairs_scored": len(both),
            "flip_rate": _r(sum(flip.get(i["item_id"], False) for i in S) / len(S), 3),
        }

    test = [i for i in items.values() if i["split"] == "test"]
    dev = [i for i in items.values() if i["split"] == "dev"]
    groups = defaultdict(list)
    for i in test:
        groups[i["group"]].append(i)
    head = summary(test)
    head["auc_ci95"] = _boot_groups(groups, lambda S: auc([(1 - score[i["item_id"]], 0 if i["label"] else 1) for i in S if i["item_id"] in score]))
    head["accuracy_ci95"] = _boot_groups(groups, lambda S: sum(pred(i["item_id"]) == i["label"] for i in S) / len(S))
    by_sub = {}
    for st in sorted({i["pair_plant_subtype"] for i in items.values()}):
        pl = [i for i in items.values() if i["pair_plant_subtype"] == st and not i["label"]]
        by_sub[st] = f"{sum(pred(i['item_id']) is False for i in pl)}/{len(pl)}"
    return {"headline_test": head, "dev_for_information": summary(dev), "planted_caught_by_subtype_all_splits": by_sub,
            "known_defects_scored_as_is": sorted(fx.known_defects)}


def baselines_legal(fx: fixtures.Fixture) -> dict:
    items = fx.records()
    dev = [i for i in items if i["split"] == "dev"]
    test = [i for i in items if i["split"] == "test"]
    lex = {i["item_id"]: jaccard(i["claim"], i["passage"]) for i in items}
    best_t, best = None, -1.0
    for t in sorted({lex[i["item_id"]] for i in dev}):
        a = sum((lex[i["item_id"]] >= t) == i["label"] for i in dev) / len(dev)
        if a > best:
            best_t, best = t, a
    cnt = Counter(i["label"] for i in test).most_common()
    maj = True if len(cnt) > 1 and cnt[0][1] == cnt[1][1] else cnt[0][0]
    return {"test_majority_accuracy": _r(sum(i["label"] == maj for i in test) / len(test)),
            "test_lexical_accuracy": _r(sum((lex[i["item_id"]] >= best_t) == i["label"] for i in test) / len(test)),
            "test_lexical_auc": _r(auc([(-lex[i["item_id"]], 0 if i["label"] else 1) for i in test])),
            "lexical_threshold_fit_on_dev": _r(best_t)}


# --- case_timeline_v1 ------------------------------------------------------------------------------------------------

def _ece(conf, acc, bins=5):
    n, total = len(conf), 0.0
    for b in range(bins):
        # Bin on c rounded to 9 places: a mean of exactly 0.8 computed as 0.7999999999999999 must not fall a bin
        # lower. That float artifact made the published Jev B_req ECE 0.0776; the correct value is 0.0807.
        idx = [i for i, c in enumerate(conf) if min(int(round(c, 9) * bins), bins - 1) == b]
        if idx:
            total += len(idx) / n * abs(statistics.mean(conf[i] for i in idx) - statistics.mean(acc[i] for i in idx))
    return total


def _boot_units(n: int, stat) -> list[float]:
    rng = random.Random(SEED)
    return _pct([stat([rng.randrange(n) for _ in range(n)]) for _ in range(B)])


def ct_units(fx: fixtures.Fixture, rows: list[dict]):
    """Shared unit-level inputs: answers by unit, scored credit units, labelled gate units and their labels."""
    labels = fx.labels()
    units = {r["uid"]: r for r in fx.records()}
    by = defaultdict(list)
    for r in rows:
        if r.get("ok"):
            by[r["item_id"]].append(r["answers"])
    credit_uids = sorted(u for u in units if labels.get(u, {}).get("recorded_credit") is not None and by.get(u))
    gate = {u: v for u, v in labels.items() if v.get("recorded_classification") and v["entry"].startswith("unit/")}
    gate_uids = sorted(u for u in gate if by.get(u))
    return labels, by, credit_uids, gate, gate_uids


def ct_gate_pred(answers: list[dict]) -> str:
    """Modal verdict over repeats; a tie goes to critical iff mean P(critical) >= 0.5."""
    top = Counter(r["verdict"] for r in answers).most_common()
    if len(top) > 1 and top[0][1] == top[1][1]:
        pc = statistics.mean((r.get("verdict_probabilities") or {}).get("critical", 0) for r in answers)
        return "critical" if pc >= 0.5 else "noncritical"
    return top[0][0]


def ct_credit_exact(labels: dict, answers: list[dict], uid: str) -> float:
    obs = round(labels[uid]["recorded_credit"] * 2)
    return statistics.mean(round(r["credit_score"]) == obs for r in answers)


def score_case_timeline(fx: fixtures.Fixture, mode: str, rows: list[dict]) -> dict:
    labels, by, credit_uids, gate, gate_uids = ct_units(fx, rows)
    n_crit = sum(gate[u]["recorded_classification"] == "critical" for u in gate_uids)

    def unit(u):
        rs = by[u]
        obs = round(labels[u]["recorded_credit"] * 2)
        probs = [{int(k): v for k, v in r["credit_probabilities"].items()} for r in rs]
        return {"exact": ct_credit_exact(labels, rs, u),
                "top1": statistics.mean(max(d, key=d.get) == obs for d in probs),
                "brier": statistics.mean(sum((d.get(k, 0) - (k == obs)) ** 2 for k in (0, 1, 2)) for d in probs),
                "conf": statistics.mean(max(d.values()) for d in probs),
                "coherence": statistics.mean((max((r.get(k) or 0) for k in RULE_KEYS) > 0.5) == (r.get("verdict") == "critical") for r in rs),
                "verdict_flip": len({r.get("verdict") for r in rs}) > 1,
                "credit_flip": len({round(r["credit_score"]) for r in rs}) > 1}

    def gate_pred(u):
        return ct_gate_pred(by[u])

    per = {u: unit(u) for u in credit_uids}
    gp = {u: gate_pred(u) for u in gate_uids}
    agree = [gp[u] == gate[u]["recorded_classification"] for u in gate_uids]
    tp = sum(gp[u] == "critical" and gate[u]["recorded_classification"] == "critical" for u in gate_uids)
    fp = sum(gp[u] == "critical" and gate[u]["recorded_classification"] != "critical" for u in gate_uids)
    conf = [per[u]["conf"] for u in credit_uids]
    acc = [per[u]["top1"] for u in credit_uids]
    allr = [a for u in by for a in by[u]]
    m = lambda key: [per[u][key] for u in credit_uids]
    return {"headline": {
        "gate_units": len(gate_uids), "gate_criticals": n_crit,
        "gate_agreement": _r(statistics.mean(agree)), "gate_agreement_ci95": _boot_units(len(agree), lambda ix: statistics.mean(agree[i] for i in ix)),
        "critical_recall": f"{tp}/{n_crit}", "false_criticals": fp,
        "credit_units": len(credit_uids),
        "credit_exact": _r(statistics.mean(m("exact"))), "credit_exact_ci95": _boot_units(len(credit_uids), lambda ix: statistics.mean(m("exact")[i] for i in ix)),
        "credit_top1": _r(statistics.mean(acc)), "credit_brier": _r(statistics.mean(m("brier"))),
        "credit_ece": _r(_ece(conf, acc)), "credit_ece_ci95": _boot_units(len(conf), lambda ix: _ece([conf[i] for i in ix], [acc[i] for i in ix])),
        "coherence": _r(statistics.mean(m("coherence")), 3),
        "verdict_flip_rate": _r(statistics.mean(m("verdict_flip")), 3), "credit_flip_rate": _r(statistics.mean(m("credit_flip")), 3),
        "verdict_critical_share_of_calls": _r(sum(a.get("verdict") == "critical" for a in allr) / len(allr), 3),
        "any_rule_fires_share_of_calls": _r(sum(max((a.get(k) or 0) for k in RULE_KEYS) > 0.5 for a in allr) / len(allr), 3)}}


def baselines_case_timeline(fx: fixtures.Fixture) -> dict:
    labels = fx.labels()
    gate = [v for v in labels.values() if v.get("recorded_classification") and v["entry"].startswith("unit/")]
    credit = [labels[u]["recorded_credit"] for u in (r["uid"] for r in fx.records()) if labels.get(u, {}).get("recorded_credit") is not None]
    return {"gate_majority_always_noncritical": _r(sum(g["recorded_classification"] != "critical" for g in gate) / len(gate)),
            "credit_always_full": _r(sum(c == 1 for c in credit) / len(credit))}


GLABELS = ["supported", "partly_supported", "not_established", "contradicted"]


def grounding_item_preds(fx: fixtures.Fixture, rows: list[dict]) -> tuple[dict, dict, dict]:
    """item_id -> modal choice over successful repeats (tie: highest mean probability); -> mean P(supported); -> flipped."""
    by = defaultdict(list)
    for r in rows:
        a = r.get("answers") or {}
        if r.get("ok") and a.get("grounding") in GLABELS:
            by[r["item_id"]].append(a)
    pred, psup, flip = {}, {}, {}
    for iid, ans in by.items():
        counts = Counter(a["grounding"] for a in ans)
        top = max(counts.values())
        tied = [l for l in GLABELS if counts.get(l) == top]
        meanp = {l: statistics.mean((a.get("grounding_probabilities") or {}).get(l, 0) or 0 for a in ans) for l in GLABELS}
        pred[iid] = max(tied, key=lambda l: meanp[l])
        psup[iid] = meanp["supported"]
        flip[iid] = len(counts) > 1
    return pred, psup, flip


def _grounding_metrics(items: list[dict], pred: dict, psup: dict) -> dict:
    scored = [i for i in items if i["item_id"] in pred]
    non = [i for i in scored if i["label"] != "supported"]
    conf = {t: {p: sum(1 for i in scored if i["label"] == t and pred[i["item_id"]] == p) for p in GLABELS} for t in GLABELS}
    f1s = []
    for l in GLABELS:
        tp = conf[l][l]; fp = sum(conf[t][l] for t in GLABELS if t != l); fn = sum(conf[l][p] for p in GLABELS if p != l)
        f1s.append(2 * tp / (2 * tp + fp + fn) if tp else 0.0)
    return {"n_items": len(items), "scored": len(scored),
            "false_clearance_rate": _r(sum(pred[i["item_id"]] == "supported" for i in non) / len(non)) if non else None,
            "accuracy": _r(sum(pred[i["item_id"]] == i["label"] for i in scored) / len(items)) if items else None,
            "macro_f1": _r(statistics.mean(f1s)),
            "contradicted_as_not_established": conf["contradicted"]["not_established"],
            "not_established_as_contradicted": conf["not_established"]["contradicted"],
            "auc_supported_vs_rest": _r(auc([(psup[i["item_id"]], 1 if i["label"] == "supported" else 0) for i in scored])),
            "recall_by_label": {l: f"{conf[l][l]}/{sum(conf[l].values())}" for l in GLABELS},
            "confusion_true_by_pred": conf}


def score_grounding(fx: fixtures.Fixture, mode: str, rows: list[dict]) -> dict:
    items = fx.records()
    pred, psup, flip = grounding_item_preds(fx, rows)
    out = {}
    for split in ("test", "dev"):
        S = [i for i in items if i["split"] == split]
        m = _grounding_metrics(S, pred, psup)
        m["flip_rate"] = _r(statistics.mean(flip[i["item_id"]] for i in S if i["item_id"] in flip)) if any(i["item_id"] in flip for i in S) else None
        if split == "test":
            groups = defaultdict(list)
            for i in S:
                groups[i["passage_id"]].append(i)
            for key, fn in (("false_clearance_rate", "false_clearance_rate"), ("accuracy", "accuracy"), ("macro_f1", "macro_f1")):
                m[key + "_ci95"] = _boot_groups(groups, lambda G, fn=fn: _grounding_metrics(G, pred, psup)[fn])
        out["headline_test" if split == "test" else "dev_for_information"] = m
    return out


def baselines_grounding(fx: fixtures.Fixture) -> dict:
    test = [i for i in fx.records() if i["split"] == "test"]
    audit = json.loads(fx.files["audit"][0].read_text(encoding="utf-8"))
    return {"test_majority_accuracy": _r(Counter(i["label"] for i in test).most_common(1)[0][1] / len(test)),
            "surface_classifier_test_accuracy": audit["surface_classifier_test_accuracy"],
            "always_supported_false_clearance_rate": 1.0}


def paired(fixture_id: str, mode: str, model_a: str, model_b: str, root: Path = RUNS) -> dict:
    """model_a minus model_b on identical items, paired bootstrap (legal: over source groups, test half; case
    timeline: over units). An interval containing 0 reads 'no demonstrated difference under this analysis'."""
    fx = fixtures.get(fixture_id)
    rows = {m: read_rows(run_dir(fixture_id, m, mode, root)) for m in (model_a, model_b)}
    out = []
    if fixture_id == "legal_grounding_v1":
        pr = {m: grounding_item_preds(fx, rows[m]) for m in rows}
        test = [i for i in fx.records() if i["split"] == "test"]
        groups = defaultdict(list)
        for i in test:
            groups[i["passage_id"]].append(i)
        for name in ("false_clearance_rate", "accuracy"):
            f = lambda m, S, name=name: _grounding_metrics(S, pr[m][0], pr[m][1])[name]
            out.append((name, f(model_a, test) - f(model_b, test),
                        _boot_groups(groups, lambda S, f=f: None if f(model_a, S) is None or f(model_b, S) is None else f(model_a, S) - f(model_b, S))))
    elif fixture_id == "legal_t1_v1":
        sc = {m: legal_item_scores(fx, mode, rows[m])[0] for m in rows}
        test = [i for i in fx.records() if i["split"] == "test"]
        groups = defaultdict(list)
        for i in test:
            groups[i["group"]].append(i)
        acc = lambda m, S: sum(legal_pred(sc[m], i["item_id"]) == i["label"] for i in S) / len(S)
        au = lambda m, S: auc([(1 - sc[m][i["item_id"]], 0 if i["label"] else 1) for i in S if i["item_id"] in sc[m]])
        for name, f in (("AUC", au), ("accuracy", acc)):
            out.append((name, f(model_a, test) - f(model_b, test),
                        _boot_groups(groups, lambda S: None if f(model_a, S) is None or f(model_b, S) is None else f(model_a, S) - f(model_b, S))))
    else:
        u = {m: ct_units(fx, rows[m]) for m in rows}
        labels, gate = u[model_a][0], u[model_a][3]
        g_ids = sorted(set(u[model_a][4]) & set(u[model_b][4]))
        c_ids = sorted(set(u[model_a][2]) & set(u[model_b][2]))
        gd = [int(ct_gate_pred(u[model_a][1][x]) == gate[x]["recorded_classification"]) -
              int(ct_gate_pred(u[model_b][1][x]) == gate[x]["recorded_classification"]) for x in g_ids]
        cd = [ct_credit_exact(labels, u[model_a][1][x], x) - ct_credit_exact(labels, u[model_b][1][x], x) for x in c_ids]
        for name, d in (("gate_agreement", gd), ("credit_exact", cd)):
            out.append((name, statistics.mean(d), _boot_units(len(d), lambda ix, d=d: statistics.mean(d[i] for i in ix))))
    return {"fixture": fixture_id, "mode": mode, "comparison": f"{model_a} minus {model_b}", "results": [
        {"metric": n, "diff": _r(p), "ci95": ci,
         "reading": "no demonstrated difference under this analysis" if ci is None or ci[0] <= 0 <= ci[1] else
                    f"{model_a} better under this analysis" if ci[0] > 0 else f"{model_b} better under this analysis"}
        for n, p, ci in out]}


SCORERS = {"legal_grounding_v1": (score_grounding, baselines_grounding), "legal_t1_v1": (score_legal, baselines_legal), "case_timeline_v1": (score_case_timeline, baselines_case_timeline)}


def scorecard(fixture_id: str, model_id: str, mode: str, root: Path = RUNS) -> dict:
    fx = fixtures.get(fixture_id)
    d = run_dir(fixture_id, model_id, mode, root)
    man = json.loads((d / "manifest.json").read_text(encoding="utf-8"))
    if man["fixture_fingerprint"] != fx.fingerprint():
        raise fixtures.FixtureIntegrityError(f"{d}: run was made on a different fixture version")
    rows = read_rows(d)
    score, base = SCORERS[fixture_id]
    return {"scorecard_version": SCORECARD_VERSION, "fixture": fixture_id, "fixture_fingerprint": fx.fingerprint(),
            "model_id": model_id, "mode": mode, "run_manifest": {k: man.get(k) for k in ("created", "pinned_build", "imported_from", "model_spec")},
            "results_sha256": hashlib.sha256((d / "results.jsonl").read_bytes()).hexdigest(),
            "ops": ops(rows), "metrics": score(fx, mode, rows), "baselines": base(fx),
            "reading": "agreement with this fixture's labels, not accuracy"}


def scorecard_path(fixture_id: str, model_id: str, mode: str) -> Path:
    return SCORECARDS / fixture_id / f"{model_id}__{mode}.json"


def dumps(card: dict) -> str:
    return json.dumps(card, indent=1, sort_keys=True, ensure_ascii=False) + "\n"
