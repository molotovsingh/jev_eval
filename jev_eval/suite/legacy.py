"""One-off import of the runs made before the suite existed into the suite layout. Originals are not touched;
each imported manifest names its source file, that file's sha256 and the row filter used.
"""

from __future__ import annotations

import hashlib
import json
import time
from pathlib import Path

from jev_eval.analyze import DATA
from jev_eval.suite import adapters, fixtures
from jev_eval.suite.runner import RUNS, _sha, run_dir

LEGAL = DATA / "legal"
CT_FIELDS = ("actor_relationship_loss", "meaning_status_error", "temporal_fabrication", "verdict", "verdict_probabilities",
             "verdict_confidence", "credit_score", "credit_legend", "credit_probabilities", "credit_confidence")

# (fixture, model_id, mode, source file, arm filter or None)
LEGACY = [
    ("legal_t1_v1", "jev-1.13", "main", LEGAL / "results.jsonl", None),
    ("legal_t1_v1", "jev-1.13", "claim_only", LEGAL / "results_jev_claim_only.jsonl", None),
    ("legal_t1_v1", "scaledown-classify-1", "main", LEGAL / "results_scaledown_main.jsonl", None),
    ("legal_t1_v1", "scaledown-classify-1", "claim_only", LEGAL / "results_scaledown_claim_only.jsonl", None),
    ("legal_t1_v1", "pplx-decider-v1.1-27b", "main", LEGAL / "results_decider_main.jsonl", None),
    ("legal_t1_v1", "pplx-decider-v1.1-27b", "claim_only", LEGAL / "results_decider_claim_only.jsonl", None),
    ("case_timeline_v1", "jev-1.13", "blind", DATA / "results.jsonl", "A_blind"),
    ("case_timeline_v1", "jev-1.13", "req", DATA / "results.jsonl", "B_req"),
    ("case_timeline_v1", "scaledown-classify-1", "blind", DATA / "results.jsonl", "C_classify1"),
    ("case_timeline_v1", "scaledown-classify-1", "req", DATA / "results.jsonl", "D_classify1_req"),
    ("case_timeline_v1", "pplx-decider-v1.1-27b", "blind", DATA / "results.jsonl", "E_decider"),
    ("case_timeline_v1", "pplx-decider-v1.1-27b", "req", DATA / "results.jsonl", "F_decider_req"),
]


def _convert(fixture_id: str, r: dict, arm: str | None) -> dict:
    if fixture_id == "legal_t1_v1":
        row = {k: r.get(k) for k in ("item_id", "repeat", "ok", "model_reported", "provider", "usage", "cost", "latency_s", "error")}
        if r.get("ok"):
            row["answers"] = {"supported": r.get("noul")}
        return {k: v for k, v in row.items() if v is not None or k in ("ok",)}
    rec = DATA / "receipts" / arm / f"{r['uid'].replace(':', '__')}__r{r['repeat']}.json"
    lat = json.loads(rec.read_text(encoding="utf-8")).get("latency_s") if rec.exists() else None
    usage = r.get("usage") or {}
    return {"item_id": r["uid"], "repeat": r["repeat"], "ok": True, "model_reported": r.get("model_reported"),
            "provider": r.get("provider"), "usage": usage, "cost": float(usage.get("cost") or 0), "latency_s": lat,
            "answers": {k: r.get(k) for k in CT_FIELDS}}


def import_all(root: Path = RUNS, overwrite: bool = False) -> list[str]:
    reg = adapters.load_registry()
    done = []
    for fixture_id, model_id, mode, src, arm in LEGACY:
        fx = fixtures.get(fixture_id)
        d = run_dir(fixture_id, model_id, mode, root)
        if (d / "manifest.json").exists() and not overwrite:
            done.append(f"skip (exists) {d}")
            continue
        rows = [json.loads(l) for l in src.read_text(encoding="utf-8").splitlines() if l.strip()]
        if arm:
            rows = [r for r in rows if r.get("arm") == arm]
        rows = sorted((_convert(fixture_id, r, arm) for r in rows), key=lambda x: (x["item_id"], x["repeat"]))
        builds = sorted({r.get("model_reported") for r in rows if r.get("ok")})
        d.mkdir(parents=True, exist_ok=True)
        man = {"suite_run_version": 1, "fixture": fixture_id, "fixture_fingerprint": fx.fingerprint(),
               "fixture_files": fx.verify(), "questions_sha256": _sha(fx.questions()), "mode": mode,
               "repeats": fx.modes[mode].repeats, "model_id": model_id, "model_spec": reg[model_id],
               "request_cap": None, "usd_cap": None, "created": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
               "pinned_build": builds[0] if len(builds) == 1 else None,
               "imported_from": {"path": str(src.relative_to(DATA.parent)), "sha256": hashlib.sha256(src.read_bytes()).hexdigest(),
                                 "arm_filter": arm, "rows": len(rows), "builds_observed": builds}}
        (d / "manifest.json").write_text(json.dumps(man, indent=1, ensure_ascii=False), encoding="utf-8")
        (d / "results.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
        done.append(f"imported {len(rows):4d} rows -> {d.relative_to(DATA.parent)}")
    return done
