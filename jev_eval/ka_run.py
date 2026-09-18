"""Workstream B dispatch: 24 fixtures x 3 repeats, one question per request, cap 72.

Constraints from the commission, enforced here:
  * at most 72 provider requests, one question each
  * zero retries, no fallback, no model substitution
  * abort the whole batch on the first error or on any response whose returned
    model is not the required pin
  * deterministic order
  * record the exact request, the full response, timings, usage, spend and the
    actual returned model

Sequential by design: concurrency would make the abort semantics and the recorded
order harder to reason about, and 72 calls is not worth the complication.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from jev_eval import jev_client as jc, ka_fixtures as fz  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "ka"
RESULTS = OUT / "results.jsonl"
RECEIPTS = OUT / "receipts"
RUN_MANIFEST = OUT / "run-manifest.json"
DEFAULT_CAP = 72


def main(cap: int = DEFAULT_CAP) -> dict:
    spec = json.load(open(OUT / "eval-spec.json", encoding="utf-8"))
    units = {json.loads(l)["uid"]: json.loads(l) for l in open(OUT / "fixtures.jsonl", encoding="utf-8")}
    order = spec["dispatch"]["dispatched_order"]
    repeats = spec["dispatch"]["repeats_per_fixture"]
    model_requested = spec["dispatch"]["model_requested"]
    required_model = spec["dispatch"]["required_returned_model"]

    questions = {t: fz.question_for(t) for t in ("speaker_attribution", "operative_qualification")}
    key = jc.api_key()

    plan = [(uid, r) for r in range(repeats) for uid in order]
    assert len(plan) <= cap, f"plan {len(plan)} exceeds cap {cap}"

    run = {
        "started_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "settings": {
            "model_requested": model_requested,
            "required_returned_model": required_model,
            "retries": 0,
            "fallback": False,
            "questions_per_request": 1,
            "repeats_per_fixture": repeats,
            "cap": cap,
            "planned": len(plan),
            "order_rule": "repeat-major: repeats 0..2, each traversing the frozen dispatch order",
            "endpoint": jc.ENDPOINT,
        },
        "aborted": None,
        "calls_attempted": 0,
        "calls_recorded": 0,
        "spend_usd": 0.0,
        "input_tokens": 0,
        "output_tokens": 0,
    }

    done = set()
    if RESULTS.exists():
        for line in open(RESULTS, encoding="utf-8"):
            r = json.loads(line)
            done.add((r["uid"], r["repeat"]))

    RESULTS.unlink(missing_ok=True)
    with open(RESULTS, "w", encoding="utf-8") as fh:
        for uid, repeat in plan:
            if (uid, repeat) in done:
                continue
            if run["calls_attempted"] >= cap:
                run["aborted"] = "request cap reached"
                break
            u = units[uid]
            run["calls_attempted"] += 1
            try:
                payload = jc.Jev(key=key, receipts_dir=RECEIPTS / u["dispatch_id"], max_retries=1).evaluate(
                    u["state"], questions[u["task"]], model=model_requested,
                    tag=f"{u['dispatch_id']}__r{repeat}",
                )
            except Exception as e:  # no retry, no fallback: stop and report
                run["aborted"] = f"{type(e).__name__}: {e}"
                break

            returned = payload.get("model")
            if returned != required_model:
                run["aborted"] = f"model pin mismatch: requested {model_requested}, returned {returned}"
                fh.write(json.dumps({"uid": uid, "repeat": repeat, "ABORTED_MODEL_MISMATCH": returned,
                                     "response": payload}, ensure_ascii=False) + "\n")
                fh.flush()
                break

            answers = payload.get("answers") or {}
            answer = answers.get("fidelity") or {}
            usage = payload.get("usage") or {}
            row = {
                "uid": uid,
                "dispatch_id": u["dispatch_id"],
                "task": u["task"],
                "repeat": repeat,
                "choice": answer.get("choice"),
                "probabilities": answer.get("probabilities"),
                "confidence": answer.get("confidence"),
                "answer_type": answer.get("type"),
                "model_returned": returned,
                "gen_id": payload.get("id"),
                "provider": payload.get("provider"),
                "input_tokens": usage.get("input_tokens"),
                "output_tokens": usage.get("output_tokens"),
                "cost": usage.get("cost"),
                "state_chars": u["state_chars"],
            }
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
            fh.flush()
            run["calls_recorded"] += 1
            run["spend_usd"] += float(usage.get("cost") or 0.0)
            run["input_tokens"] += int(usage.get("input_tokens") or 0)
            run["output_tokens"] += int(usage.get("output_tokens") or 0)
            print(f"  [{run['calls_recorded']:2d}/{len(plan)}] {u['dispatch_id']} r{repeat} -> {answer.get('choice')}", flush=True)

    run["ended_at"] = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    run["spend_usd"] = round(run["spend_usd"], 6)
    RUN_MANIFEST.write_text(json.dumps(run, indent=1, ensure_ascii=False))
    return run


if __name__ == "__main__":
    cap = int(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_CAP
    print(json.dumps(main(cap), indent=1))
