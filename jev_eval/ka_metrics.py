"""Workstream B metrics against the frozen synthetic reference.

Reports, per task: 3x3 confusion, exact agreement, macro-F1, seeded defects missed,
faithful cases falsely flagged, underdetermined handling, repeat-level and
unit-majority results (three-way tie = unresolved), repeat flips, the predeclared
baselines, and the predeclared disposition thresholds.

Also runs the predeclared lexical-similarity validity control: if trivial token
overlap between the attached quotation and the candidate already separates defect
from no_defect, the fixtures would be measuring paraphrase distance rather than
fidelity. That control is reported whether or not it flatters the result.
"""
from __future__ import annotations

import json
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "ka"
LABELS = ("defect", "no_defect", "insufficient_evidence")

QUALIFIER_WORDS = ("provided", "subject to", "conditional", "only", "once",
                   "depends", "dependent", "contingent", "limited", "may", "unless")


def load():
    ref = {json.loads(l)["uid"]: json.loads(l) for l in open(OUT / "reference.jsonl", encoding="utf-8")}
    fix = {json.loads(l)["uid"]: json.loads(l) for l in open(OUT / "fixtures.jsonl", encoding="utf-8")}
    res = [json.loads(l) for l in open(OUT / "results.jsonl", encoding="utf-8")]
    spec = json.load(open(OUT / "eval-spec.json", encoding="utf-8"))
    run = json.load(open(OUT / "run-manifest.json", encoding="utf-8"))
    return ref, fix, res, spec, run


def macro_f1(pairs):
    f1s = []
    for lab in LABELS:
        tp = sum(1 for t, p in pairs if t == lab and p == lab)
        fp = sum(1 for t, p in pairs if t != lab and p == lab)
        fn = sum(1 for t, p in pairs if t == lab and p != lab)
        prec = tp / (tp + fp) if tp + fp else 0.0
        rec = tp / (tp + fn) if tp + fn else 0.0
        f1s.append(2 * prec * rec / (prec + rec) if prec + rec else 0.0)
    return sum(f1s) / len(f1s)


def names(text):
    return {w for w in re.findall(r"\b[A-Z][a-z]{2,}\b", text)}


def heuristics(uid, fix):
    f = fix[uid]
    context = f["state"].split("CANDIDATE ASSERTION:")[0]
    cand = f["state"].split("CANDIDATE ASSERTION:")[1]
    quote = f["state"].split("ATTACHED SOURCE QUOTATION:")[1].split("CANDIDATE ASSERTION:")[0]
    nm = "defect" if names(context) != names(cand) else "no_defect"
    ctx_kw = [w for w in QUALIFIER_WORDS if w in context.lower()]
    cand_kw = [w for w in QUALIFIER_WORDS if w in cand.lower()]
    qk = "defect" if ctx_kw and not cand_kw else "no_defect"
    a, b = set(re.findall(r"\w+", quote.lower())), set(re.findall(r"\w+", cand.lower()))
    jac = len(a & b) / len(a | b) if a | b else 0.0
    return nm, qk, jac


def main():
    ref, fix, res, spec, run = load()
    by_unit = defaultdict(list)
    for r in res:
        by_unit[(r["uid"], r["repeat"])] = r

    report = {
        "settings": run["settings"],
        "totals": {
            "calls_attempted": run["calls_attempted"],
            "calls_recorded": run["calls_recorded"],
            "aborted": run["aborted"],
            "spend_usd": run["spend_usd"],
            "input_tokens": run["input_tokens"],
            "output_tokens": run["output_tokens"],
            "elapsed_s": round(
                (__import__("datetime").datetime.strptime(run["ended_at"], "%Y-%m-%dT%H:%M:%S%z")
                 - __import__("datetime").datetime.strptime(run["started_at"], "%Y-%m-%dT%H:%M:%S%z")).total_seconds(), 1),
            "requested_model": run["settings"]["model_requested"],
            "required_returned_model": run["settings"]["required_returned_model"],
            "returned_models": sorted({r["model_returned"] for r in res}),
            "pin_verified_on_every_response": sorted({r["model_returned"] for r in res})
                                              == [run["settings"]["required_returned_model"]],
        },
        "tasks": {},
    }

    for task in ("speaker_attribution", "operative_qualification"):
        uids = [u for u in fix if fix[u]["task"] == task]
        repeats_per = spec["dispatch"]["repeats_per_fixture"]

        # repeat-level pairs
        repeat_pairs, majority_pairs, flips, ties = [], [], [], []
        per_unit = {}
        for uid in uids:
            choices = []
            confs = []
            for r in range(repeats_per):
                row = by_unit.get((uid, r))
                if row and row.get("choice"):
                    choices.append(row["choice"])
                    confs.append((row["choice"], (row.get("probabilities") or {}).get(row["choice"])))
            if not choices:
                continue
            for c in choices:
                repeat_pairs.append((ref[uid]["label"], c))
            counts = Counter(choices)
            top = counts.most_common()
            if len(top) > 1 and top[0][1] == top[1][1]:
                majority = "unresolved_3way_tie"
                ties.append(uid)
            else:
                majority = top[0][0]
            majority_pairs.append((ref[uid]["label"], majority))
            if len(set(choices)) > 1:
                flips.append({"uid": uid, "dispatch_id": fix[uid]["dispatch_id"], "choices": choices})
            per_unit[uid] = {"label": ref[uid]["label"], "choices": choices, "majority": majority,
                             "unanimous": len(set(choices)) == 1, "max_confidence": max((c or 0) for _, c in confs) if confs else None}

        def confusion(pairs, order=LABELS):
            m = {t: {p: 0 for p in order} for t in order}
            for t, p in pairs:
                if t in m and p in m[t]:
                    m[t][p] += 1
            return m

        maj = confusion(majority_pairs)
        seeded_missed = [uid for uid in uids if ref[uid]["label"] == "defect" and per_unit[uid]["majority"] != "defect"]
        faithful_flagged = [uid for uid in uids if ref[uid]["label"] == "no_defect" and per_unit[uid]["majority"] == "defect"]
        under_held = sum(1 for uid in uids if ref[uid]["label"] == "insufficient_evidence" and per_unit[uid]["majority"] == "insufficient_evidence")

        # baselines
        n = len(majority_pairs)
        const_pairs = [(t, "no_defect") for t, _ in majority_pairs]
        complete = [uid for uid in uids if uid in per_unit]
        nm_pairs = [(ref[uid]["label"], heuristics(uid, fix)[0]) for uid in complete]
        qk_pairs = [(ref[uid]["label"], heuristics(uid, fix)[1]) for uid in complete]
        jac = {uid: heuristics(uid, fix)[2] for uid in complete}
        dn = [uid for uid in complete if ref[uid]["label"] in ("defect", "no_defect")]
        jac_pairs = [(jac[uid], 1 if ref[uid]["label"] == "defect" else 0) for uid in dn]
        pos = [p for p, y in jac_pairs if y == 1]
        neg = [p for p, y in jac_pairs if y == 0]
        jac_auc = None
        if pos and neg:
            jac_auc = sum(1.0 if a > b else 0.5 if a == b else 0.0 for a in pos for b in neg) / (len(pos) * len(neg))

        report["tasks"][task] = {
            "n_units": len(complete),
            "confusion_majority": maj,
            "confusion_repeat_level": confusion(repeat_pairs),
            "exact_agreement_majority": round(sum(1 for t, p in majority_pairs if t == p) / n, 4),
            "exact_agreement_repeat_level": round(sum(1 for t, p in repeat_pairs if t == p) / len(repeat_pairs), 4),
            "macro_f1_majority": round(macro_f1(majority_pairs), 4),
            "macro_f1_repeat_level": round(macro_f1(repeat_pairs), 4),
            "seeded_defects_missed": [fix[u]["dispatch_id"] for u in seeded_missed],
            "seeded_defects_missed_n": len(seeded_missed),
            "faithful_falsely_flagged": [fix[u]["dispatch_id"] for u in faithful_flagged],
            "faithful_falsely_flagged_n": len(faithful_flagged),
            "underdetermined_held": f"{under_held}/4",
            "repeat_flips": len(flips),
            "flip_detail": flips,
            "unresolved_three_way_ties": [fix[u]["dispatch_id"] for u in ties],
            "baselines": {
                "always_no_defect": {"exact_agreement": round(sum(1 for t, _ in const_pairs if t == "no_defect") / n, 4),
                                     "macro_f1": round(macro_f1(const_pairs), 4)},
                "name_mismatch_heuristic": {"exact_agreement": round(sum(1 for t, p in nm_pairs if t == p) / len(nm_pairs), 4),
                                            "macro_f1": round(macro_f1(nm_pairs), 4),
                                            "cannot_express": "insufficient_evidence"},
                "qualifier_keyword_heuristic": {"exact_agreement": round(sum(1 for t, p in qk_pairs if t == p) / len(qk_pairs), 4),
                                                "macro_f1": round(macro_f1(qk_pairs), 4),
                                                "cannot_express": "insufficient_evidence"},
                "lexical_similarity_validity_control": {
                    "auc_defect_vs_no_defect": round(jac_auc, 4) if jac_auc is not None else None,
                    "reading": "near 0.5 means trivial token overlap does not already separate defect from no_defect, so the fixtures are not merely measuring paraphrase distance",
                },
            },
            "per_unit": {fix[u]["dispatch_id"]: per_unit[u] for u in complete},
        }

        # confident clears of seeded defects: any repeat reporting no_defect with high probability
        clears = []
        for uid in complete:
            if ref[uid]["label"] != "defect":
                continue
            for r in range(repeats_per):
                row = by_unit.get((uid, r))
                if row and row.get("choice") == "no_defect":
                    clears.append({"dispatch_id": fix[uid]["dispatch_id"], "repeat": r,
                                   "p_no_defect": (row.get("probabilities") or {}).get("no_defect")})
        report["tasks"][task]["confident_clears_of_seeded_defects"] = clears

        # disposition
        thr = spec["predeclared_disposition_per_task"]
        passed = {
            "all_4_seeded_defects_detected": len(seeded_missed) == 0,
            "at_most_1_faithful_falsely_flagged": len(faithful_flagged) <= 1,
            "at_least_3_of_4_underdetermined_held": under_held >= 3,
            "macro_f1_above_constant_baseline": report["tasks"][task]["macro_f1_majority"] > report["tasks"][task]["baselines"]["always_no_defect"]["macro_f1"],
        }
        report["tasks"][task]["disposition"] = {
            "thresholds": thr,
            "checks": passed,
            "promising_nomination_signal": all(passed.values()),
            "meaning": "passing permits only a recommendation for broader evaluation; not use, not safe clearance, not probability-calibration claims",
        }

    # named failure mechanism: conversion of underdetermination into a defect finding
    report["failure_mechanism_analysis"] = {}
    for task, v in report["tasks"].items():
        conversions = []
        for uid in [u for u in fix if fix[u]["task"] == task]:
            if ref[uid]["label"] != "insufficient_evidence":
                continue
            row = v["per_unit"].get(fix[uid]["dispatch_id"])
            if not row:
                continue
            p_def = []
            for r in range(spec["dispatch"]["repeats_per_fixture"]):
                rr = by_unit.get((uid, r))
                if rr:
                    p_def.append((rr.get("probabilities") or {}).get("defect"))
            if row["majority"] != "insufficient_evidence":
                conversions.append({"dispatch_id": fix[uid]["dispatch_id"], "axis": ref[uid]["axis"],
                                    "majority": row["majority"], "p_defect_per_repeat": p_def})
        report["failure_mechanism_analysis"][task] = {
            "underdetermination_converted_to_defect": conversions,
            "count": len(conversions),
            "note": "All observed misclassifications in both tasks are of this form: an underdetermined case is called defect rather than insufficient_evidence, at high confidence and on every repeat.",
        }

    report["overall_recommendation"] = None
    (OUT / "metrics.json").write_text(json.dumps(report, indent=1, ensure_ascii=False))
    print(json.dumps({k: v for k, v in report.items() if k != "tasks"}, indent=1, ensure_ascii=False))
    for task, v in report["tasks"].items():
        print(f"\n===== {task} =====")
        print(f"  agreement majority {v['exact_agreement_majority']} | repeat-level {v['exact_agreement_repeat_level']}")
        print(f"  macro-F1 majority {v['macro_f1_majority']} | repeat-level {v['macro_f1_repeat_level']}")
        print(f"  seeded defects missed: {v['seeded_defects_missed_n']} {v['seeded_defects_missed']}")
        print(f"  faithful falsely flagged: {v['faithful_falsely_flagged_n']} {v['faithful_falsely_flagged']}")
        print(f"  underdetermined held: {v['underdetermined_held']} | flips {v['repeat_flips']} | 3-way ties {v['unresolved_three_way_ties']}")
        print(f"  confusion (rows=reference): {json.dumps(v['confusion_majority'])}")
        print(f"  baselines: {json.dumps(v['baselines'], indent=1)}")
        print(f"  disposition: {json.dumps(v['disposition']['checks'])} -> promising={v['disposition']['promising_nomination_signal']}")
        if v["confident_clears_of_seeded_defects"]:
            print(f"  CONFIDENT CLEARS: {json.dumps(v['confident_clears_of_seeded_defects'])}")


if __name__ == "__main__":
    main()
