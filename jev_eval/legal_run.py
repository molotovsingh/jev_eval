"""Run Jev on the final legal T1 fixture (LEGAL-CONTRACT-v2 §5-§8). Resumable; one attempt per request.

Guarantees (each verified before dispatch):
  - question text is read verbatim from the contract (§3.3 T1), state uses the §3.3 template
  - max_retries=1: exactly one outbound request per job (tested offline with a mocked network)
  - hard caps: 720 requests (failed ones count) and $1.00 measured cost; checked before every request
  - every attempt gets a ledger line and a receipt (failures included)
  - dispatch stops if the provider returns any build other than REQUIRED_BUILD

Usage (repo root):
  python3 -m jev_eval.legal_run --pilot     # G5: 3 seeded items x 3 repeats = 9 requests
  python3 -m jev_eval.legal_run             # everything not yet done
"""

from __future__ import annotations

import argparse
import hashlib
import json
import random
import re
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

from jev_eval import jev_client as jc
from jev_eval.analyze import DATA

LEGAL = DATA / "legal"
CONTRACT = LEGAL / "LEGAL-CONTRACT-v2.md"
ITEMS = LEGAL / "items_final.jsonl"
LEDGER = LEGAL / "ledger.jsonl"
RESULTS = LEGAL / "results.jsonl"
RECEIPTS = LEGAL / "receipts"
MODEL = "typesafe/jev-1.13"
REQUIRED_BUILD = "typesafe/jev-1.13-20260917"
REQUEST_CAP, USD_CAP, REPEATS, SEED = 720, 1.00, 3, 20261014

# Arms frozen in data/legal/ARMS-v1.md. "main" is the original Jev run and keeps its original files and caps.
ARMS = {
    "main": {"model": MODEL, "build": REQUIRED_BUILD, "claim_only": False, "repeats": 3},
    "jev_claim_only": {"model": "typesafe/jev-1.13", "build": "typesafe/jev-1.13-20260917", "claim_only": True, "repeats": 1},
    "scaledown_main": {"model": "scaledown/classify-1", "build": "scaledown/classify-1-20260928", "claim_only": False, "repeats": 3},
    "scaledown_claim_only": {"model": "scaledown/classify-1", "build": "scaledown/classify-1-20260928", "claim_only": True, "repeats": 1},
    # ARMS-v2 (data/legal/ARMS-v2.md)
    "decider_main": {"model": "perplexity/pplx-decider-v1.1-27b", "build": "perplexity/pplx-decider-v1.1-27b-20261006",
                     "claim_only": False, "repeats": 3},
    "decider_claim_only": {"model": "perplexity/pplx-decider-v1.1-27b", "build": "perplexity/pplx-decider-v1.1-27b-20261006",
                           "claim_only": True, "repeats": 1},
}
ARMS_V2 = ("decider_main", "decider_claim_only")
ARMS_V2_REQUEST_CAP, ARMS_V2_USD_CAP = 520, 1.00
ARMS_V1 = ("jev_claim_only", "scaledown_main", "scaledown_claim_only")
ARMS_V1_REQUEST_CAP, ARMS_V1_USD_CAP = 700, 1.00
CFG = dict(ARMS["main"])

_lock = threading.Lock()
_stop = threading.Event()


def frozen_question() -> dict:
    text = CONTRACT.read_text(encoding="utf-8")
    m = re.search(r"\*\*T1:\*\*\n> (.+?)\n", text)
    assert m, "T1 question not found in contract §3.3"
    return {"supported": {"type": "noul", "instructions": m.group(1).strip()}}


def state_for(item: dict) -> str:
    passage = "[not provided]" if CFG["claim_only"] else item["passage"]
    return f"SOURCE PASSAGE:\n{passage}\n\nCLAIM:\n{item['claim']}"


def set_arm(arm: str) -> None:
    """Point the module at an arm's files. The main arm keeps the original paths."""
    global LEDGER, RESULTS, RECEIPTS, MODEL, REQUIRED_BUILD, REPEATS, REQUEST_CAP, USD_CAP
    CFG.clear(); CFG.update(ARMS[arm]); CFG["arm"] = arm
    MODEL, REQUIRED_BUILD, REPEATS = CFG["model"], CFG["build"], CFG["repeats"]
    if arm != "main":
        LEDGER, RESULTS, RECEIPTS = LEGAL / f"ledger_{arm}.jsonl", LEGAL / f"results_{arm}.jsonl", LEGAL / "receipts" / arm
        REQUEST_CAP, USD_CAP = (ARMS_V2_REQUEST_CAP, ARMS_V2_USD_CAP) if arm in ARMS_V2 else (ARMS_V1_REQUEST_CAP, ARMS_V1_USD_CAP)


def _ledger_totals() -> tuple[int, float]:
    # ARMS-v1 caps apply to all three new arms together; the main arm counts only its own ledger.
    group = ARMS_V1 if CFG.get("arm") in ARMS_V1 else ARMS_V2 if CFG.get("arm") in ARMS_V2 else None
    paths = [LEGAL / f"ledger_{a}.jsonl" for a in group] if group else [LEDGER]
    n, cost = 0, 0.0
    for path in paths:
        if path.exists():
            rows = [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]
            # one "dispatched" line per outbound request (failures included); cost from completion lines
            n += sum(1 for r in rows if r["status"] == "dispatched")
            cost += sum(float(r.get("cost") or 0) for r in rows)
    return n, cost


def _append(path, row) -> None:
    with path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(row, ensure_ascii=False) + "\n")


def run_one(client: jc.Jev, item: dict, repeat: int, questions: dict) -> dict:
    tag = f"{item['item_id']}__r{repeat}"
    state = state_for(item)
    with _lock:  # cap check and slot reservation are atomic
        n, cost = _ledger_totals()
        if _stop.is_set() or n >= REQUEST_CAP or cost >= USD_CAP:
            return {"item_id": item["item_id"], "repeat": repeat, "skipped": "cap or stop"}
        _append(LEDGER, {"tag": tag, "status": "dispatched", "cost": 0, "t": time.strftime("%Y-%m-%dT%H:%M:%S")})
    t0 = time.time()
    row = {"item_id": item["item_id"], "repeat": repeat, "requested": MODEL,
           "request_sha256": hashlib.sha256(json.dumps({"model": MODEL, "state": state, "questions": questions},
                                                       ensure_ascii=False).encode()).hexdigest()}
    try:
        payload = client.evaluate(state, questions, model=MODEL, tag=tag, user="jev-eval-legal")
        assert (payload.get("answers") or {}).get("supported", {}).get("type") == "noul", "schema: expected a noul answer"
        ans = jc.read_answers(payload)
        usage = payload.get("usage") or {}
        row.update(ok=True, noul=ans.get("supported"), model_reported=ans.get("model_reported"),
                   provider=ans.get("provider"), cost=float(usage.get("cost") or 0), usage=usage,
                   latency_s=round(time.time() - t0, 4))
        if row["model_reported"] != REQUIRED_BUILD:
            _stop.set()
            row["build_mismatch"] = True
    except (jc.JevError, AssertionError) as e:
        row.update(ok=False, error=str(e)[:400], cost=0.0, latency_s=round(time.time() - t0, 4))
        RECEIPTS.mkdir(parents=True, exist_ok=True)
        (RECEIPTS / f"{re.sub(r'[^A-Za-z0-9._-]', '_', tag)}.failed.json").write_text(
            json.dumps({**row, "questions": questions, "state_sha256": hashlib.sha256(state.encode()).hexdigest()},
                       ensure_ascii=False, indent=1))
    with _lock:
        _append(LEDGER, {"tag": tag, "status": "ok" if row["ok"] else "failed", "cost": row["cost"],
                         "model_reported": row.get("model_reported"), "t": time.strftime("%Y-%m-%dT%H:%M:%S")})
        _append(RESULTS, row)
    return row


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pilot", action="store_true")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--arm", default="main", choices=sorted(ARMS))
    args = ap.parse_args()
    set_arm(args.arm)

    questions = frozen_question()
    items = [json.loads(l) for l in ITEMS.read_text(encoding="utf-8").splitlines() if l.strip()]
    if args.pilot:
        items = random.Random(SEED).sample(sorted(items, key=lambda i: i["item_id"]), 3)
    done = set()
    if RESULTS.exists():
        for l in RESULTS.read_text(encoding="utf-8").splitlines():
            if l.strip():
                r = json.loads(l)
                if r.get("ok") or "error" in r:  # a failed request is recorded, not replaced
                    done.add((r["item_id"], r["repeat"]))
    jobs = [(i, rep) for i in items for rep in range(REPEATS) if (i["item_id"], rep) not in done]
    n0, c0 = _ledger_totals()
    print(f"arm={CFG.get('arm', 'main')} model={MODEL} claim_only={CFG['claim_only']} jobs={len(jobs)} "
          f"ledger_before={n0} cost_before=${c0:.6f} caps: {REQUEST_CAP} requests, ${USD_CAP}", flush=True)

    client = jc.Jev(receipts_dir=RECEIPTS, max_retries=1)
    out = []
    with ThreadPoolExecutor(max_workers=args.workers) as ex:
        futs = [ex.submit(run_one, client, i, rep, questions) for i, rep in jobs]
        for k, f in enumerate(as_completed(futs), 1):
            out.append(f.result())
            if k % 25 == 0 or k == len(futs):
                print(f"  {k}/{len(futs)}", flush=True)
    n1, c1 = _ledger_totals()
    ok = [r for r in out if r.get("ok")]
    print(json.dumps({
        "dispatched_this_run": sum(1 for r in out if "skipped" not in r),
        "ok": len(ok), "failed": sum(1 for r in out if r.get("ok") is False),
        "skipped_cap_or_stop": sum(1 for r in out if "skipped" in r),
        "builds": sorted({r.get("model_reported") for r in ok}),
        "build_mismatch": any(r.get("build_mismatch") for r in out),
        "ledger_total": n1, "measured_cost_total": round(c1, 7),
        "noul_values": [r.get("noul") for r in ok][:12],
    }, indent=1, default=str))


if __name__ == "__main__":
    main()
