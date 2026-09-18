"""Phase B dispatch: 12 reviewed requirements x 3 repeats = 36 outbound attempts, cap 36.

Released conditionally by the reviewer after the pre-dispatch refinements passed.
One question per request, one attempt each, zero retries, no fallback, no substitution,
abort on model mismatch.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from jev_eval import jev_client as jc, ka2_audit as ka  # noqa: E402

OUT = ka.OUT
RESULTS = OUT / "results.jsonl"
RECEIPTS = OUT / "receipts"
MANIFEST = OUT / "run-manifest.json"
CAP = 36


def main() -> dict:
    spec = json.loads((OUT / "eval-spec.json").read_text(encoding="utf-8"))
    if not spec["dispatch"]["authorised"]:
        raise SystemExit("dispatch not authorised in the frozen spec")
    units = {json.loads(l)["uid"]: json.loads(l) for l in open(OUT / "units.jsonl", encoding="utf-8")}
    plan = ka.build_plan()
    assert len(plan) <= CAP, f"plan {len(plan)} exceeds cap {CAP}"
    question = ka.build_question()
    key = jc.api_key()

    run = {
        "started_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "settings": {
            "phase": "B", "model_requested": spec["dispatch"]["model_requested"],
            "required_returned_model": spec["dispatch"]["required_returned_model"],
            "retries": 0, "fallback": False, "model_substitution": False,
            "questions_per_request": 1, "repeats_per_requirement": 3,
            "cap": CAP, "planned": len(plan),
            "order_rule": "repeat-major: repeats 0..2, each over the twelve requirements in order",
            "endpoint": jc.ENDPOINT,
            "instruction_sha256": spec["hashes"]["question_sha256"],
        },
        "aborted": None, "attempts": 0, "recorded": 0,
        "spend_usd": 0.0, "input_tokens": 0, "output_tokens": 0,
    }
    RESULTS.unlink(missing_ok=True)
    with open(RESULTS, "w", encoding="utf-8") as fh:
        for entry in plan:
            uid, repeat = entry["uid"], entry["repeat"]
            if run["attempts"] >= CAP:
                run["aborted"] = "cap reached"
                break
            u = units[uid]
            run["attempts"] += 1
            try:
                payload = jc.Jev(key=key, receipts_dir=RECEIPTS / uid, max_retries=1).evaluate(
                    u["state"], question, model=run["settings"]["model_requested"],
                    tag=f"{uid}__r{repeat}")
            except Exception as e:
                run["aborted"] = f"{type(e).__name__}: {e}"
                break
            returned = payload.get("model")
            if returned != run["settings"]["required_returned_model"]:
                run["aborted"] = f"model pin mismatch: requested {run['settings']['model_requested']}, returned {returned}"
                fh.write(json.dumps({"uid": uid, "repeat": repeat, "ABORTED_MODEL_MISMATCH": returned,
                                     "response": payload}, ensure_ascii=False) + "\n")
                fh.flush()
                break
            ans = (payload.get("answers") or {}).get("representation") or {}
            usage = payload.get("usage") or {}
            fh.write(json.dumps({
                "uid": uid, "repeat": repeat, "label": ans.get("choice"),
                "probabilities": ans.get("probabilities"), "confidence": ans.get("confidence"),
                "answer_type": ans.get("type"), "model_returned": returned,
                "gen_id": payload.get("id"), "provider": payload.get("provider"),
                "input_tokens": usage.get("input_tokens"), "output_tokens": usage.get("output_tokens"),
                "cost": usage.get("cost"), "state_chars": u["state_chars"],
            }, ensure_ascii=False) + "\n")
            fh.flush()
            run["recorded"] += 1
            run["spend_usd"] += float(usage.get("cost") or 0.0)
            run["input_tokens"] += int(usage.get("input_tokens") or 0)
            run["output_tokens"] += int(usage.get("output_tokens") or 0)
            print(f"  [{run['recorded']:2d}/{len(plan)}] {uid} r{repeat} -> {ans.get('choice')}", flush=True)

    run["ended_at"] = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    run["spend_usd"] = round(run["spend_usd"], 6)
    MANIFEST.write_text(json.dumps(run, indent=1, ensure_ascii=False))
    return run


if __name__ == "__main__":
    print(json.dumps(main(), indent=1))
