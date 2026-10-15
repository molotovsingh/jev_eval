"""Run the Jev arms over the frozen case-timeline units.

Arms
  A_blind   state = source + generated facts          (primary)
  B_req     state = source + generated facts + rubric requirement text
  C_classify1      state = A_blind state, model scaledown/classify-1 (--model)
  D_classify1_req  state = B_req state, model scaledown/classify-1 (--model)
  E_decider        state = A_blind state, model perplexity/pplx-decider-v1.1-27b (--model)
  F_decider_req    state = B_req state, model perplexity/pplx-decider-v1.1-27b (--model)

Repeats: R independent calls per unit per arm, so run-to-run sampling noise can
be measured instead of assumed (Jev samples in parallel and is not deterministic).

Receipts: data/receipts/<arm>/<uid>__r<n>.json
Results:  data/results.jsonl   (one normalized row per call)
"""
from __future__ import annotations

import argparse
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from jev_eval import frozen as fz, jev_client as jc  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"


def load_units(limit: int | None = None, only_labeled: bool = False) -> list[dict]:
    rows = [json.loads(l) for l in open(DATA / "units.jsonl", encoding="utf-8")]
    if only_labeled:
        rows = [r for r in rows if r["has_gate_label"]]
    return rows[:limit] if limit else rows


def state_for(row: dict, arm: str) -> str:
    if arm in ("B_req", "D_classify1_req", "F_decider_req"):
        return row["state_with_requirement"]
    return row["state"]


def run(arms: list[str], repeats: int, workers: int, limit: int | None, only_labeled: bool, model: str) -> dict:
    units = load_units(limit, only_labeled)
    rules = fz.critical_rule_text()
    questions = jc.build_questions(rules)
    key = jc.api_key()
    results_path = DATA / "results.jsonl"
    done = set()
    if results_path.exists():
        for line in open(results_path, encoding="utf-8"):
            r = json.loads(line)
            done.add((r["arm"], r["uid"], r["repeat"]))

    jobs = [
        (arm, u, rep)
        for arm in arms
        for u in units
        for rep in range(repeats)
        if (arm, u["uid"], rep) not in done
    ]

    def work(job):
        arm, u, rep = job
        j = jc.Jev(key=key, receipts_dir=DATA / "receipts" / arm)
        tag = f"{u['uid'].replace(':', '__')}__r{rep}"
        payload = j.evaluate(state_for(u, arm), questions, model=model, tag=tag)
        a = jc.read_answers(payload)
        row = {
            "arm": arm,
            "uid": u["uid"],
            "case": u["case"],
            "dimension": u["dimension"],
            "unit_id": u["unit_id"],
            "repeat": rep,
            "state_chars": len(state_for(u, arm)),
            "model_reported": a.get("model_reported"),
            "provider": a.get("provider"),
            "usage": payload.get("usage"),
            "gen_id": payload.get("id"),
            **{k: v for k, v in a.items() if k not in ("model_reported", "provider")},
        }
        return row

    with ThreadPoolExecutor(max_workers=workers) as pool:
        with open(results_path, "a", encoding="utf-8") as fh:
            for n, row in enumerate(pool.map(work, jobs), 1):
                fh.write(json.dumps(row, ensure_ascii=False) + "\n")
                fh.flush()
                if n % 25 == 0 or n == len(jobs):
                    print(f"  {n}/{len(jobs)} calls", flush=True)
    return {"units": len(units), "calls": len(jobs)}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--arms", default="A_blind,B_req")
    ap.add_argument("--repeats", type=int, default=3)
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--only-labeled", action="store_true")
    ap.add_argument("--model", default=jc.MODEL)
    a = ap.parse_args()
    print(json.dumps(run(a.arms.split(","), a.repeats, a.workers, a.limit, a.only_labeled, a.model), indent=1))
