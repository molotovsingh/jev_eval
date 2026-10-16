"""legal_grounding_v1 construction: writer checks, blind reviewer packet, consolidation, shortcut audit, final fixture.

Mechanical; per data/grounding/CONTRACT.md. Offline except where the writer/reviewer runs are dispatched separately.

    python3 -m jev_eval.grounding_build check-writer      # validates writer output, copies it to data/grounding/writer/
    python3 -m jev_eval.grounding_build reviewer-packet   # one item per line, global seeded shuffle, no targets
    python3 -m jev_eval.grounding_build consolidate       # keep items where reviewer label == writer target
    python3 -m jev_eval.grounding_build audit             # surface-feature shortcut audit (fit dev, score test)
"""

from __future__ import annotations

import hashlib
import json
import random
import re
import sys
from collections import Counter
from pathlib import Path

import numpy as np

from jev_eval.analyze import DATA

OUT = DATA / "grounding"
WORK = Path.home() / ".local/share/jev_eval/grounding"
SEED = 20261016
LABELS = ["supported", "partly_supported", "not_established", "contradicted"]
NEG = {"not", "no", "never", "neither", "nor", "none", "nothing", "without", "cannot", "can't", "didn't", "doesn't",
       "isn't", "wasn't", "weren't", "won't", "shall not", "unless"}
WORD = re.compile(r"[a-z0-9]+(?:'[a-z]+)?")


def passages() -> dict:
    return {r["passage_id"]: r for r in map(json.loads, (OUT / "passages.jsonl").open(encoding="utf-8"))}


def toks(s: str) -> list[str]:
    return WORD.findall(s.lower())


def check_writer():
    ps, rows, problems = passages(), [], Counter()
    for split in ("dev", "test"):
        f = WORK / "writer" / split / "claims.jsonl"
        extra = sorted(p.name for p in (WORK / "writer" / split).iterdir() if p.name not in ("packet.jsonl", "claims.jsonl", "claims-round1.jsonl", ".pi"))
        if extra:
            problems[f"{split}: extra files {extra}"] += 1
        for line in f.read_text(encoding="utf-8").splitlines():
            if line.strip():
                rows.append(json.loads(line))
    by = {}
    for r in rows:
        by.setdefault(r["passage_id"], []).append(r)
        n = len(r["claim"].split())
        if not 15 <= n <= 60:
            problems["length outside 15-60 words"] += 1
        if r["target"] != "supported":
            sents = [x.strip() for x in re.split(r"(?<=[.!?])\s+", ps[r["passage_id"]]["passage"]) if len(x.split()) > 6]
            if any(s and s in r["claim"] for s in sents):
                problems["non-supported claim copies a whole passage sentence"] += 1
    for pid in ps:
        got = sorted(x["target"] for x in by.get(pid, []))
        if got != sorted(LABELS):
            problems[f"{pid}: targets {got}"] += 1
    unknown = set(by) - set(ps)
    if unknown:
        problems[f"unknown passage ids {sorted(unknown)}"] += 1
    (OUT / "writer").mkdir(exist_ok=True)
    (OUT / "writer" / "claims.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    print(json.dumps({"claims": len(rows), "passages_with_claims": len(by), "problems": dict(problems)}, indent=1))


def merge_rebuild():
    """Round 2: kept round-1 partly_supported/contradicted claims + rebuilt supported/not_established claims."""
    old = [json.loads(l) for l in (OUT / "writer" / "claims-round1.jsonl").open(encoding="utf-8")]
    new, problems = [], Counter()
    for split in ("dev", "test"):
        d = WORK / "rebuild" / split
        extra = sorted(p.name for p in d.iterdir() if p.name not in ("packet.jsonl", "claims.jsonl", ".pi"))
        if extra:
            problems[f"{split}: extra files {extra}"] += 1
        new += [json.loads(l) for l in (d / "claims.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    if any(r["target"] not in ("supported", "not_established") for r in new):
        problems["rebuild produced a target other than supported/not_established"] += 1
    merged = [r for r in old if r["target"] in ("partly_supported", "contradicted")] + new
    (OUT / "writer" / "rebuild-claims.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in new), encoding="utf-8")
    order = {pid: i for i, pid in enumerate(passages())}
    merged.sort(key=lambda r: (order.get(r["passage_id"], 10**6), LABELS.index(r["target"])))
    for split in ("dev", "test"):
        (WORK / "writer" / split / "claims.jsonl").rename(WORK / "writer" / split / "claims-round1.jsonl") if (WORK / "writer" / split / "claims.jsonl").exists() else None
    (WORK / "writer" / "dev" / "claims.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in merged if passages()[r["passage_id"]]["split"] == "dev"), encoding="utf-8")
    (WORK / "writer" / "test" / "claims.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in merged if passages()[r["passage_id"]]["split"] == "test"), encoding="utf-8")
    print(json.dumps({"rebuilt": len(new), "merged": len(merged), "problems": dict(problems)}, indent=1))
    check_writer()


def items() -> list[dict]:
    rows = [json.loads(l) for l in (OUT / "writer" / "claims.jsonl").open(encoding="utf-8")]
    return [{"item_id": f"{r['passage_id']}:{r['target']}", **r} for r in rows]


def reviewer_packet():
    ps, its = passages(), items()
    rng = random.Random(SEED)
    rng.shuffle(its)
    key = {}
    d = WORK / "reviewer"
    d.mkdir(parents=True, exist_ok=True)
    with (d / "packet.jsonl").open("w", encoding="utf-8") as f:
        for i, it in enumerate(its, 1):
            tok = f"G{i:03d}"
            key[tok] = it["item_id"]
            f.write(json.dumps({"token": tok, "passage": ps[it["passage_id"]]["passage"], "claim": it["claim"]}, ensure_ascii=False) + "\n")
    (WORK / "reviewer-key.json").write_text(json.dumps(key, indent=1), encoding="utf-8")
    print(json.dumps({"items": len(its), "packet_sha256": hashlib.sha256((d / "packet.jsonl").read_bytes()).hexdigest()}, indent=1))


def consolidate():
    key = json.loads((WORK / "reviewer-key.json").read_text(encoding="utf-8"))
    its = {it["item_id"]: it for it in items()}
    rev, bad = {}, Counter()
    for line in (WORK / "reviewer" / "labels.jsonl").read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        r = json.loads(line)
        if r.get("token") not in key or r.get("label") not in LABELS or key[r["token"]] in rev:
            bad["invalid or duplicate line"] += 1
            continue
        rev[key[r["token"]]] = r["label"]
    kept, rejected = [], []
    for iid, it in its.items():
        lab = rev.get(iid)
        row = {"item_id": iid, "passage_id": it["passage_id"], "claim": it["claim"], "label": it["target"],
               "reviewer_label": lab, "mechanism": it.get("mechanism", "")}
        (kept if lab == it["target"] else rejected).append(row)
    ps = passages()
    for r in kept + rejected:
        r["split"] = ps[r["passage_id"]]["split"]
    (OUT / "reviewer").mkdir(exist_ok=True)
    (OUT / "reviewer" / "labels.jsonl").write_text((WORK / "reviewer" / "labels.jsonl").read_text(encoding="utf-8"), encoding="utf-8")
    (OUT / "items.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in kept), encoding="utf-8")
    (OUT / "items_rejected.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rejected), encoding="utf-8")
    conf = Counter((it["target"], rev.get(iid)) for iid, it in its.items())
    print(json.dumps({"items": len(its), "reviewer_labelled": len(rev), "invalid": dict(bad), "kept": len(kept),
                      "agreement": round(len(kept) / len(its), 4),
                      "kept_by_label_split": {f"{a}/{b}": n for (a, b), n in sorted(Counter((r["label"], r["split"]) for r in kept).items())},
                      "writer_target -> reviewer": {f"{a} -> {b}": n for (a, b), n in sorted(conf.items(), key=str) if a != b}}, indent=1))


def features(claim: str, passage: str) -> list[float]:
    c, p = toks(claim), set(toks(passage))
    cs = set(c)
    nums_c = set(re.findall(r"\d+", claim))
    nums_p = set(re.findall(r"\d+", passage))
    return [len(c), len(cs & p) / len(cs | p) if cs | p else 0.0, sum(t not in p for t in c) / max(1, len(c)),
            sum(t in NEG for t in c), len(nums_c - nums_p)]


FEATURE_NAMES = ["length", "jaccard", "novel_share", "negations", "numerals_absent"]


def fit_softmax(X, y, k, l2=1e-2, steps=3000, lr=0.1):
    W = np.zeros((X.shape[1], k)); b = np.zeros(k)
    Y = np.eye(k)[y]
    for _ in range(steps):
        Z = X @ W + b
        Z -= Z.max(1, keepdims=True)
        P = np.exp(Z); P /= P.sum(1, keepdims=True)
        G = P - Y
        W -= lr * (X.T @ G / len(X) + l2 * W)
        b -= lr * G.mean(0)
    return W, b


def auc(scores, positives):
    pos = [s for s, t in zip(scores, positives) if t]
    neg = [s for s, t in zip(scores, positives) if not t]
    if not pos or not neg:
        return None
    return round(sum((p > n) + 0.5 * (p == n) for p in pos for n in neg) / (len(pos) * len(neg)), 4)


def audit():
    ps = passages()
    rows = [json.loads(l) for l in (OUT / "items.jsonl").open(encoding="utf-8")]
    dev = [r for r in rows if r["split"] == "dev"]
    test = [r for r in rows if r["split"] == "test"]
    def mat(rs):
        return np.array([features(r["claim"], ps[r["passage_id"]]["passage"]) for r in rs], float), np.array([LABELS.index(r["label"]) for r in rs])
    Xd, yd = mat(dev); Xt, yt = mat(test)
    mu, sd = Xd.mean(0), Xd.std(0) + 1e-9
    W, b = fit_softmax((Xd - mu) / sd, yd, len(LABELS))
    pred_t = ((Xt - mu) / sd @ W + b).argmax(1)
    acc = float((pred_t == yt).mean())
    per_label = {}
    for li, lab in enumerate(LABELS):
        per_label[lab] = {fn: auc(list(Xd[:, j]), list(yd == li)) for j, fn in enumerate(FEATURE_NAMES)}
    res = {"dev_items": len(dev), "test_items": len(test), "surface_classifier_test_accuracy": round(acc, 4),
           "chance": 0.25, "threshold": 0.50, "verdict": "SHORTCUT-PRONE" if acc >= 0.50 else "PASS",
           "test_majority_accuracy": round(Counter(yt).most_common(1)[0][1] / len(yt), 4),
           "dev_one_vs_rest_feature_auc": per_label,
           "test_confusion_target_by_pred": {LABELS[a]: dict(Counter(LABELS[p] for p, t in zip(pred_t, yt) if t == a)) for a in range(4)}}
    (OUT / "audit.json").write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"check-writer": check_writer, "merge-rebuild": merge_rebuild, "reviewer-packet": reviewer_packet, "consolidate": consolidate, "audit": audit}[sys.argv[1]]()
