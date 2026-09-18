"""Loaders for pi-lab case-timeline frozen evidence.

Read-only. Never writes into pi-lab or ~/.local/share/pi-lab.

Bound artifact chain (verified by sha256 at load time):

  pi-lab/capabilities/case-timeline/evals/...            (rubric, policy)
  ~/.local/share/pi-lab/experiments/timeline-progression-score-01/
      <case>-assessment.json      credits + rationales   (LABELS)
      <case>-unit-manifest.json   requirements, source quotes, fact_indices
  ~/.local/share/pi-lab/experiments/<case>-case-timeline-01/
      v032-secondpass-01/raw-output-1.json   the judged generation (v0.3.2)

The judged artifact is the *second pass* (profile `sol-none-original-to-v032/0.3.2`).
Confirmed by fact counts: leapfocus 59 facts / 6 review items in the second pass
vs 48 / 6 in run-01, and the manifest records 59 / 6.
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path

HOME = Path(os.path.expanduser("~"))
LAB = HOME / "pi-lab"
STORE = HOME / ".local/share/pi-lab/experiments"
SCORE = STORE / "timeline-progression-score-01"

CASES = ("vegavid", "leapfocus")
DIMENSIONS = (
    "factual_coverage",
    "source_fidelity_attribution",
    "temporal_accuracy",
    "relationship_qualifier_preservation",
)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_json(path: Path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def case_paths(case: str) -> dict:
    return {
        "assessment": SCORE / f"{case}-assessment.json",
        "manifest": SCORE / f"{case}-unit-manifest.json",
        "raw_output": STORE / f"{case}-case-timeline-01" / "v032-secondpass-01" / "raw-output-1.json",
    }


def verify_chains() -> list[dict]:
    """Re-verify every manifest-pinned input hash. Returns one row per pinned file."""
    rows = []
    for case in CASES:
        manifest = load_json(case_paths(case)["manifest"])
        for raw_path, want in manifest["input_hashes"].items():
            path = Path(raw_path)
            if not path.exists():
                rows.append({"case": case, "path": raw_path, "status": "MISSING"})
                continue
            got = sha256(path)
            rows.append(
                {
                    "case": case,
                    "path": raw_path,
                    "status": "OK" if got == want else "DIFF",
                    "sha256": got,
                }
            )
    return rows


def load_case(case: str) -> dict:
    p = case_paths(case)
    return {
        "case": case,
        "assessment": load_json(p["assessment"]),
        "manifest": load_json(p["manifest"]),
        "raw_output": load_json(p["raw_output"]),
        "assessment_sha256": sha256(p["assessment"]),
        "manifest_sha256": sha256(p["manifest"]),
        "raw_output_sha256": sha256(p["raw_output"]),
    }


def load_review() -> dict:
    """The recorded critical-gate classifications (LABELS ONLY)."""
    return load_json(LAB / "capabilities/case-timeline/experiments/14-convention-policy-review/review.json")


def load_rubric_text() -> str:
    return (LAB / "capabilities/case-timeline/evals/RUBRIC.md").read_text(encoding="utf-8")


def critical_rule_text() -> dict:
    """Pull the verbatim CT-K1/K2/K3 definitions out of the rubric."""
    text = load_rubric_text()
    out, current, buf = {}, None, []
    for line in text.splitlines():
        s = line.strip()
        if s.startswith("- **CT-K1") or s.startswith("- **CT-K2") or s.startswith("- **CT-K3"):
            if current:
                out[current] = " ".join(buf).strip()
            current = s[4:12].split("—")[0].strip()
            buf = [s[4:]]
        elif current and s.startswith("- **"):
            out[current] = " ".join(buf).strip()
            current, buf = None, []
        elif current:
            if s.startswith("##") or s.startswith("Use **critical**"):
                out[current] = " ".join(buf).strip()
                current, buf = None, []
            else:
                buf.append(s)
    if current:
        out[current] = " ".join(buf).strip()
    return out
