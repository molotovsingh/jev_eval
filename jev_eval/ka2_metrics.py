"""Phase B metrics against the reviewed reference. Offline.

Conventions are applied exactly as predeclared in the frozen spec:
  * majority tie resolves to 'partial', and each unit records whether a tie occurred
  * macro-F1 over the four defined labels, with the two absent classes contributing zero
    and reported separately as unassessed; macro-F1 over the two present labels alongside
  * constant baseline is the majority label of the reviewed distribution (partial), using
    the same tie convention
"""
from __future__ import annotations

import json
from collections import Counter, defaultdict
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "data" / "ka2"
LABELS = ("explicit", "partial", "not_explicit", "not_assessable_from_template")
PRESENT = ("explicit", "partial")
TIE_LABEL = "partial"


def macro_f1(pairs, labels):
    f1s, detail = [], {}
    for lab in labels:
        tp = sum(1 for t, p in pairs if t == lab and p == lab)
        fp = sum(1 for t, p in pairs if t != lab and p == lab)
        fn = sum(1 for t, p in pairs if t == lab and p != lab)
        prec = tp / (tp + fp) if tp + fp else 0.0
        rec = tp / (tp + fn) if tp + fn else 0.0
        f1 = 2 * prec * rec / (prec + rec) if prec + rec else 0.0
        f1s.append(f1)
        detail[lab] = {"precision": round(prec, 4), "recall": round(rec, 4), "f1": round(f1, 4),
                       "support": tp + fn}
    return (sum(f1s) / len(f1s) if f1s else None), detail


def main():
    reqs = {r["id"]: r for r in json.loads((OUT / "requirements.json").read_text(encoding="utf-8"))}
    spec = json.loads((OUT / "eval-spec.json").read_text(encoding="utf-8"))
    run = json.loads((OUT / "run-manifest.json").read_text(encoding="utf-8"))
    res = [json.loads(l) for l in open(OUT / "results.jsonl", encoding="utf-8")]

    by_unit = defaultdict(list)
    for r in res:
        by_unit[r["uid"]].append(r)

    per_unit, majority_pairs, repeat_pairs, ties = {}, [], [], []
    for uid, r in reqs.items():
        rows = sorted(by_unit.get(uid, []), key=lambda x: x["repeat"])
        labels = [x["label"] for x in rows if x.get("label")]
        counts = Counter(labels)
        tied = len(counts) > 1 and len(set(counts.values())) == 1
        majority = TIE_LABEL if tied else counts.most_common(1)[0][0]
        if tied:
            ties.append(uid)
        per_unit[uid] = {
            "reviewed": r["reviewer_label"], "returned": labels, "majority": majority,
            "tie": tied, "unanimous": len(set(labels)) == 1,
            "agree": majority == r["reviewer_label"],
            "max_confidence": max((x.get("confidence") or 0) for x in rows) if rows else None,
            "probabilities": [x.get("probabilities") for x in rows],
        }
        majority_pairs.append((r["reviewer_label"], majority))
        for lab in labels:
            repeat_pairs.append((r["reviewer_label"], lab))

    def confusion(pairs):
        m = {t: {p: 0 for p in LABELS} for t in LABELS}
        for t, p in pairs:
            if t in m and p in m[t]:
                m[t][p] += 1
        return m

    mf4, detail4 = macro_f1(majority_pairs, LABELS)
    mf2, detail2 = macro_f1(majority_pairs, PRESENT)
    const_pairs = [(t, TIE_LABEL) for t, _ in majority_pairs]
    cmf4, _ = macro_f1(const_pairs, LABELS)
    cmf2, _ = macro_f1(const_pairs, PRESENT)
    const_agree = sum(1 for t, p in const_pairs if t == p) / len(const_pairs)

    false_explicit_majority = [u for u, v in per_unit.items()
                              if v["reviewed"] == "partial" and v["majority"] == "explicit"]
    false_explicit_repeats = [{"uid": x["uid"], "repeat": x["repeat"],
                               "p_explicit": (x.get("probabilities") or {}).get("explicit"),
                               "reviewed": reqs[x["uid"]]["reviewer_label"]}
                              for x in res
                              if reqs[x["uid"]]["reviewer_label"] == "partial" and x.get("label") == "explicit"]
    agreement = sum(1 for t, p in majority_pairs if t == p) / len(majority_pairs)

    d = spec["predeclared_disposition"]
    checks = {
        "majority_agreement_at_least_10_of_12": agreement * 12 >= 10,
        "no_majority_false_explicit_against_reviewed_partial": not false_explicit_majority,
    }
    report = {
        "phase": "B", "settings": run["settings"],
        "totals": {"attempts": run["attempts"], "recorded": run["recorded"], "cap": run["settings"]["cap"],
                   "aborted": run["aborted"], "retries": 0,
                   "model_returned": sorted({x["model_returned"] for x in res}),
                   "pin_verified_on_every_response": sorted({x["model_returned"] for x in res})
                                                      == [run["settings"]["required_returned_model"]],
                   "input_tokens": run["input_tokens"], "output_tokens": run["output_tokens"],
                   "spend_usd": run["spend_usd"],
                   "elapsed_s": round((__import__("datetime").datetime.strptime(run["ended_at"], "%Y-%m-%dT%H:%M:%S%z")
                                       - __import__("datetime").datetime.strptime(run["started_at"], "%Y-%m-%dT%H:%M:%S%z")).total_seconds(), 1),
                   "repeat_flips": sum(1 for v in per_unit.values() if not v["unanimous"]),
                   "unresolved_ties": ties},
        "reference_distribution": spec["distribution"],
        "returned_distribution": dict(Counter(p for _, p in repeat_pairs)),
        "confusion_majority_rows_reviewed_cols_returned": confusion(majority_pairs),
        "confusion_repeat_level": confusion(repeat_pairs),
        "agreement_majority": round(agreement, 4),
        "agreement_repeat_level": round(sum(1 for t, p in repeat_pairs if t == p) / len(repeat_pairs), 4),
        "macro_f1_four_label_convention": {"value": round(mf4, 4), "per_label": detail4,
                                           "absent_classes_unassessed": ["not_explicit", "not_assessable_from_template"],
                                           "convention": spec["metrics"]["macro_f1_convention"]},
        "macro_f1_two_present_label_convention": {"value": round(mf2, 4), "per_label": detail2},
        "constant_baseline_all_partial": {"agreement": round(const_agree, 4),
                                          "macro_f1_four_label": round(cmf4, 4),
                                          "macro_f1_two_label": round(cmf2, 4),
                                          "note": spec["metrics"]["baseline"]},
        "false_explicit": {"majority_count": len(false_explicit_majority), "majority_units": false_explicit_majority,
                           "repeat_level": false_explicit_repeats,
                           "disclosure": "any false-explicit repeat is disclosed even where the majority passes"},
        "per_unit": per_unit,
        "disposition": {**d, "checks": checks, "promising_signal": all(checks.values())},
    }
    (OUT / "metrics.json").write_text(json.dumps(report, indent=1, ensure_ascii=False))

    print(json.dumps({k: v for k, v in report.items() if k not in ("per_unit",)}, indent=1, ensure_ascii=False)[:3000])
    print("\n--- per requirement ---")
    for uid, v in per_unit.items():
        print(f"  {uid}  reviewed={v['reviewed']:9s} returned={str(v['returned']):58s} majority={v['majority']:9s} "
              f"{'AGREE' if v['agree'] else 'DISAGREE'}{' (tie)' if v['tie'] else ''}")


if __name__ == "__main__":
    main()
