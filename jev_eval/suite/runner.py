"""Run one model on one fixture mode. Resumable, manifest-locked, one attempt per request, capped.

Layout:  data/suite/runs/<fixture>/<model_id>/<mode>/
           manifest.json   frozen at creation: fixture fingerprint + file hashes, question hash, model spec, caps
           ledger.jsonl    one "dispatched" line per outbound request (counted against the cap) + one completion line
           results.jsonl   one row per attempted job
           receipts/       one JSON per attempt, failures included
Local models may register "weights_file" + "weights_sha256": the runner refuses to start if the file on disk differs.
A resumed run must match its manifest exactly (same fixture, questions, model spec, mode); otherwise it is refused and
a new run directory is needed. Dispatch stops on: a cap, a schema failure, or a returned build that differs from the
required build (or, when none is registered, from the first build this run observed).
"""

from __future__ import annotations

import hashlib
import json
import random
import subprocess
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from jev_eval import jev_client as jc
from jev_eval.analyze import DATA
from jev_eval.suite import adapters, fixtures

RUNS = DATA / "suite" / "runs"
PILOT_ITEMS, SEED = 3, 20261014


class RunRefused(RuntimeError):
    pass


def run_dir(fixture_id: str, model_id: str, mode: str, root: Path = RUNS) -> Path:
    return root / fixture_id / model_id / mode


def _sha(obj) -> str:
    return hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def _git_sha() -> str | None:
    try:
        return subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, cwd=DATA.parent, timeout=10).stdout.strip() or None
    except Exception:
        return None


def validate(payload: dict, questions: dict) -> str | None:
    """Return None if the payload answers every frozen question with the right type, else a reason."""
    ans = payload.get("answers") or {}
    if set(ans) != set(questions):
        return f"answer keys {sorted(ans)} != questions {sorted(questions)}"
    for k, q in questions.items():
        a = ans[k]
        if a.get("type") != q["type"]:
            return f"{k}: type {a.get('type')} != {q['type']}"
        if q["type"] == "noul" and not (isinstance(a.get("noul"), (int, float)) and 0 <= a["noul"] <= 1):
            return f"{k}: noul not in [0,1]"
        if q["type"] == "choice" and a.get("choice") not in q["criteria"]:
            return f"{k}: choice {a.get('choice')!r} not an option"
        if q["type"] == "score" and not isinstance(a.get("score"), (int, float)):
            return f"{k}: score missing"
    return None


def manifest_for(fx: fixtures.Fixture, model_id: str, spec: dict, mode: str, request_cap: int, usd_cap: float) -> dict:
    return {
        "suite_run_version": 1,
        "fixture": fx.id, "fixture_fingerprint": fx.fingerprint(), "fixture_files": fx.verify(),
        "questions_sha256": _sha(fx.questions()), "mode": mode, "repeats": fx.modes[mode].repeats,
        "model_id": model_id, "model_spec": spec, "request_cap": request_cap, "usd_cap": usd_cap,
        "created": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "code_git_sha": _git_sha(), "pinned_build": spec.get("required_build"),
    }


LOCKED_KEYS = ("fixture", "fixture_fingerprint", "questions_sha256", "mode", "repeats", "model_id", "model_spec")


def run(fixture_id: str, model_id: str, mode: str, *, pilot: bool = False, workers: int = 4, request_cap: int | None = None,
        usd_cap: float = 1.00, root: Path = RUNS, registry: dict | None = None) -> dict:
    fx = fixtures.get(fixture_id)
    if mode not in fx.modes:
        raise KeyError(f"{fixture_id} has modes {sorted(fx.modes)}")
    adapter, spec = adapters.make(model_id, registry)
    if spec.get("weights_file"):  # local models: the exact weights file is part of the model identity
        got = fixtures.sha256_file(Path(spec["weights_file"]).expanduser())
        if got != spec.get("weights_sha256"):
            raise RunRefused(f"{model_id}: weights file sha256 {got} != registered {spec.get('weights_sha256')}")
    questions = fx.questions()
    all_jobs = fx.jobs(mode)
    d = run_dir(fixture_id, model_id, mode, root)
    (d / "receipts").mkdir(parents=True, exist_ok=True)
    mpath = d / "manifest.json"
    want = manifest_for(fx, model_id, spec, mode, request_cap or len(all_jobs), usd_cap)
    if mpath.exists():
        have = json.loads(mpath.read_text(encoding="utf-8"))
        diff = [k for k in LOCKED_KEYS if have.get(k) != want.get(k)]
        if diff:
            raise RunRefused(f"{d}: manifest differs on {diff}; start a new run directory instead of resuming")
        man = have
    else:
        man = want
        mpath.write_text(json.dumps(man, indent=1, ensure_ascii=False), encoding="utf-8")

    recs = {fx.item_id(r): r for r in fx.records()}
    jobs = all_jobs
    if pilot:
        ids = sorted(recs)
        random.Random(SEED).shuffle(ids)
        keep = set(ids[:PILOT_ITEMS])
        jobs = [j for j in all_jobs if j[0] in keep]
    results_path, ledger_path = d / "results.jsonl", d / "ledger.jsonl"
    done = set()
    if results_path.exists():
        done = {(r["item_id"], r["repeat"]) for r in
                (json.loads(l) for l in results_path.read_text(encoding="utf-8").splitlines() if l.strip())}
    jobs = [j for j in jobs if j not in done]

    lock, stop = threading.Lock(), threading.Event()
    reasons: list[str] = []

    def totals():
        if not ledger_path.exists():
            return 0, 0.0
        rows = [json.loads(l) for l in ledger_path.read_text(encoding="utf-8").splitlines() if l.strip()]
        return sum(r["status"] == "dispatched" for r in rows), sum(float(r.get("cost") or 0) for r in rows)

    def append(path, row):
        with path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")

    def work(job):
        item_id, rep = job
        state = fx.state(recs[item_id], mode)
        with lock:
            n, cost = totals()
            if stop.is_set() or n >= man["request_cap"] or cost >= man["usd_cap"]:
                return None
            append(ledger_path, {"job": f"{item_id}__r{rep}", "status": "dispatched", "cost": 0, "t": time.strftime("%Y-%m-%dT%H:%M:%S")})
        row = {"item_id": item_id, "repeat": rep, "model_requested": spec["request_model"]}
        receipt = {"job": f"{item_id}__r{rep}", "attempt": 0, "model_requested": spec["request_model"],
                   "state_sha256": hashlib.sha256(state.encode()).hexdigest(), "state_chars": len(state),
                   "questions_sha256": man["questions_sha256"]}
        if not fx.confidential:
            receipt["state"] = state
        t0 = time.time()
        try:
            payload = adapter.decide(state, questions)
            row["latency_s"] = round(time.time() - t0, 4)
            bad = validate(payload, questions)
            usage = payload.get("usage") or {}
            row.update(model_reported=payload.get("model"), provider=payload.get("provider"), usage=usage,
                       cost=float(usage.get("cost") or 0))
            if bad:
                row.update(ok=False, error=f"schema: {bad}")
            else:
                flat = jc.read_answers(payload)
                row.update(ok=True, answers={k: v for k, v in flat.items() if k not in ("model_reported", "provider")})
            receipt["response"] = payload
        except adapters.AdapterError as e:
            row.update(ok=False, error=str(e)[:400], cost=0.0, latency_s=round(time.time() - t0, 4))
        with lock:
            if row.get("ok"):
                pinned = man.get("pinned_build")
                if pinned is None:
                    man["pinned_build"] = pinned = row["model_reported"]
                    mpath.write_text(json.dumps(man, indent=1, ensure_ascii=False), encoding="utf-8")
                if row["model_reported"] != pinned:
                    row["build_mismatch"] = True
                    stop.set(); reasons.append(f"build {row['model_reported']} != pinned {pinned}")
            elif str(row.get("error", "")).startswith("schema"):
                stop.set(); reasons.append(row["error"])
            receipt.update({k: row[k] for k in ("ok", "latency_s") if k in row}, error=row.get("error"),
                           ended_at=time.strftime("%Y-%m-%dT%H:%M:%S%z"))
            safe = "".join(c if c.isalnum() or c in "._-" else "_" for c in receipt["job"])
            (d / "receipts" / f"{safe}.json").write_text(json.dumps(receipt, ensure_ascii=False, indent=1), encoding="utf-8")
            append(ledger_path, {"job": receipt["job"], "status": "ok" if row.get("ok") else "failed", "cost": row.get("cost", 0),
                                 "model_reported": row.get("model_reported"), "t": time.strftime("%Y-%m-%dT%H:%M:%S")})
            append(results_path, row)
        return row

    with ThreadPoolExecutor(max_workers=workers) as ex:
        out = [r for r in ex.map(work, jobs) if r is not None]
    n, cost = totals()
    return {"run_dir": str(d), "jobs_attempted_now": len(out), "ok": sum(1 for r in out if r.get("ok")),
            "failed": sum(1 for r in out if not r.get("ok")), "skipped": len(jobs) - len(out), "stopped": reasons,
            "builds": sorted({r.get("model_reported") for r in out if r.get("ok")}), "ledger_requests": n,
            "measured_cost_usd": round(cost, 7), "pinned_build": man.get("pinned_build")}
