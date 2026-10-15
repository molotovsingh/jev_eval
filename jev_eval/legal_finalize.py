"""Apply the G1 (blind independent review) rejections to the built fixture. Local only, no model calls.

A pair is dropped if the reviewer's judgement on either item disagrees with its construction label, or the reviewer
marks the passage as not clean prose (passage_ok false). Pairs are dropped whole so labels stay balanced; the dev/test
assignment of every remaining pair is kept as built (no re-split).

Usage (repo root):  python3 -m jev_eval.legal_finalize
Inputs:  data/legal/items.jsonl, data/legal/g1/review.jsonl, data/legal/g1/review-key.json
Outputs: data/legal/items_final.jsonl, data/legal/g1/g1-report.json
"""

from __future__ import annotations

import json
from collections import Counter, defaultdict

from jev_eval.analyze import DATA

LEGAL = DATA / "legal"


def main() -> None:
    items = [json.loads(l) for l in (LEGAL / "items.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    key = json.loads((LEGAL / "g1" / "review-key.json").read_text(encoding="utf-8"))
    reviews = [json.loads(l) for l in (LEGAL / "g1" / "review.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    by_item = {key[r["review_id"]]: r for r in reviews}
    assert set(by_item) == {i["item_id"] for i in items}, "every item must have exactly one review"

    reasons = defaultdict(list)
    conf = Counter()
    for i in items:
        r = by_item[i["item_id"]]
        lab = "true" if i["label"] else "false"
        conf[f"{lab}->{r['supported']}"] += 1
        if r["supported"] != lab:
            reasons[i["pair_id"]].append(f"{i['kind']}: reviewer says {r['supported']} — {r['issue']}")
        if not r["passage_ok"]:
            reasons[i["pair_id"]].append(f"{i['kind']}: passage not clean — {r['issue']}")

    final = [i for i in items if i["pair_id"] not in reasons]
    (LEGAL / "items_final.jsonl").write_text("\n".join(json.dumps(i, ensure_ascii=False) for i in final) + "\n", encoding="utf-8")

    agree = sum(v for k, v in conf.items() if k.split("->")[0] == k.split("->")[1])
    pairs_final = {i["pair_id"]: i for i in final if i["kind"] == "clean"}
    report = {
        "reviewer": "openai/gpt-6.1-sol (blind: shuffled, no labels, no pairing)",
        "items_reviewed": len(items),
        "label_agreement": f"{agree}/{len(items)} = {agree / len(items):.3f}",
        "confusion_label_to_reviewer": dict(conf),
        "passage_not_ok_items": sum(1 for r in reviews if not r["passage_ok"]),
        "pairs_dropped": len(reasons),
        "drop_reasons": dict(reasons),
        "final_pairs": len(pairs_final),
        "final_items": len(final),
        "final_by_type_split": dict(Counter(f"{p['pair_plant_type']}/{p['split']}" for p in pairs_final.values())),
        "final_by_subtype": dict(Counter(p["pair_plant_subtype"] for p in pairs_final.values())),
    }
    (LEGAL / "g1" / "g1-report.json").write_text(json.dumps(report, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({k: v for k, v in report.items() if k != "drop_reasons"}, indent=1))
    for pid, rs in reasons.items():
        print(" drop", pid, "|", rs[0][:100])


if __name__ == "__main__":
    main()
