"""Phase B pre-dispatch controls for the revised KA Maker audit. Offline only.

Run: python3 tests/test_ka2_controls.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from jev_eval import ka2_audit as ka  # noqa: E402

FAIL = []


def check(name, ok, detail=""):
    print(f"  [{'PASS' if ok else 'FAIL'}] {name}" + (f"  -- {detail}" if detail else ""))
    if not ok:
        FAIL.append(name)


def main():
    print("== prior version preserved ==")
    prior = ka.PRIOR
    check("Phase A proposal preserved as a prior version",
          prior.exists() and (prior / "requirements.json").exists(), str(prior))
    prior_reqs = json.loads((prior / "requirements.json").read_text())
    check("prior version still carries the AUTHOR's pre-review labels",
          all("proposed_label" in r for r in prior_reqs))
    check("current requirements carry REVIEWER labels",
          all("reviewer_label" in r for r in ka.REQS) and not any("proposed_label" in r for r in ka.REQS))

    print("== source pinning ==")
    pins = ka.verify_sources(strict=False)
    check("three sources pinned and unchanged", pins["ok"], str([r["status"] for r in pins["sources"]]))
    src = ka.load_sources()
    spec, units = ka.build_spec(src)

    print("== reviewer reference ==")
    dist = spec["distribution"]
    check("reviewed distribution is 6 explicit / 6 partial", dist == {"explicit": 6, "partial": 6,
          "not_explicit": 0, "not_assessable_from_template": 0}, json.dumps(dist))
    check("review provenance recorded with the disclosed limitation",
          "not independent gold" in spec["review_provenance"]["disclosed_limitation"].lower())
    check("reviewer had not seen model results", spec["review_provenance"]["model_results_seen_before_review"] is False)
    ref = json.loads((ka.OUT / "eval-spec.json").read_text())["distribution"] if (ka.OUT / "eval-spec.json").exists() else dist
    check("frozen spec distribution matches the code", ref == dist)

    print("== reviewer's specific refinements ==")
    by = {r["id"]: r for r in ka.REQS}
    check("A06 changed to explicit", by["KA-A06"]["reviewer_label"] == "explicit")
    check("A06 rationale cites the reviewer change", "CHANGED TO EXPLICIT" in by["KA-A06"]["rationale"])
    check("A08 narrowed to provenance and the six-homes claim removed",
          "six-way classification clause" in by["KA-A08"]["rationale"]
          and "separate collection" in by["KA-A08"]["rationale"])
    check("A11 rationale records the coverage_id correction",
          "keyed by coverage_id, not by collection_path" in by["KA-A11"]["rationale"])
    check("A03 rationale corrected on evidenced status",
          "reference presence does NOT establish evidenced status" in by["KA-A03"]["rationale"])
    check("A07 wording avoids asserting enforcement",
          "does not assert that uniqueness or deduplication is ENFORCED" in by["KA-A07"]["rationale"])
    check("A12 records that it is not proof of effective isolation",
          "NOT proof of effective isolation" in by["KA-A12"]["rationale"])
    for rid, phrase in [("KA-A01", "do not assume a new table is necessary"),
                        ("KA-A02", "Do NOT infer not_explicit merely because no enum exists"),
                        ("KA-A05", "relationship-specific basis"),
                        ("KA-A09", "enum is one remedy, not the only one"),
                        ("KA-A10", "external storage obligation")]:
        check(f"{rid} carries the reviewer's correction", phrase in json.dumps(by[rid]))

    print("== behavioural invariants excluded from structural scoring ==")
    check("runtime-boundary note present with at least 6 entries", len(ka.RUNTIME_BOUNDARY) >= 6)
    stripped = [b["from"] for b in ka.RUNTIME_BOUNDARY]
    for src_id in ("A02", "A09", "A10", "A12"):
        check(f"{src_id} behavioural clause recorded as excluded", src_id in stripped)
    clauses = ("silence is not treated as an admission", "are not erased", "actually prevented", "bytes are retained")
    check("no requirement wording contains a behavioural clause",
          not any(c in r["requirement"].lower() for r in ka.REQS for c in clauses))

    print("== pointer integrity ==")
    template = json.loads(src["TEMPLATE"])
    pi = ka.pointer_integrity(template)
    check("every claimed concrete pointer resolves against the pinned template",
          pi["passed"], f"{pi['concrete_pointers_checked']} checked, {len(pi['failures'])} failures {pi['failures'][:3]}")
    check("shorthand is labelled and never claimed as a resolvable pointer",
          pi["shorthand_is_labelled"] and pi["shorthand_never_claimed_concrete"])
    allowed_roots = ("/matter/", "/record_envelope_template/", "/reference_template",
                     "/coverage/", "/instance/", "/scope")
    check("all pointers use a real template root",
          all(p.startswith(allowed_roots) for r in ka.REQS for p in r["pointers"]),
          str([p for r in ka.REQS for p in r["pointers"] if not p.startswith(allowed_roots)]))

    print("== required instruction changes ==")
    q = ka.build_question()["representation"]
    check("Rule 6 reworded to behaviour or quality",
          "a question about behaviour or quality that structural inspection cannot determine" in q["instructions"])
    check("common rule: BOOK-v1 aspiration is not evidence of an absent structure",
          "aspiration that some capability should exist is not evidence" in q["instructions"])
    check("common rule: generic mechanism counts; no enum or typed edge required unless called for",
          "require neither an enum nor a typed edge unless the requirement itself calls for one" in q["instructions"])
    check("behavioural clauses excluded, not counted as satisfied",
          "mixed behavioural clauses are excluded from this structural assessment rather than counted as satisfied"
          in q["instructions"].lower())
    check("instructions forbid inferring enforcement", "do not infer runtime enforcement" in q["instructions"])

    print("== leakage ==")
    leak = ka.leakage_control(src)
    check("leakage control passes", leak["passed"], json.dumps(leak["findings"])[:200])
    for k, v in leak["checks"].items():
        check(f"leak-check: {k}", v)
    check("no reviewer note or label marker in any state",
          all("reviewer_label" not in ka.context_for(r, src) for r in ka.REQS))

    print("== context and plan ==")
    sizes = [len(ka.context_for(r, src)) for r in ka.REQS]
    check("full template and full definitions in every state with no truncation",
          all(src["TEMPLATE"] in ka.context_for(r, src) and src["BOOK"] in ka.context_for(r, src) for r in ka.REQS))
    check("source region byte-identical across requirements",
          len({ka.context_for(r, src).split("=== REQUIREMENT UNDER ASSESSMENT ===")[0] for r in ka.REQS}) == 1)
    check("state within the declared ceiling (<= 120000 chars)", max(sizes) <= 120000, f"max {max(sizes)}")
    plan = ka.build_plan()
    check("plan is exactly 36 = 12 x 3", len(plan) == 36
          and len({p["uid"] for p in plan}) == 12 and {p["repeat"] for p in plan} == {0, 1, 2})

    print("== conventions predeclared ==")
    check("majority tie convention predeclared as partial", "resolves to 'partial'" in spec["metrics"]["majority_tie_convention"])
    check("macro-F1 convention stated", "macro-F1 over the four defined labels" in spec["metrics"]["macro_f1_convention"])
    check("absent classes reported as unassessed, no forced examples",
          "UNASSESSED" in spec["metrics"]["absent_class_metrics"] and "No forced examples" in spec["metrics"]["absent_class_metrics"])
    check("baseline computed from the reviewed distribution (6/6) with the same tie convention",
          "6 explicit / 6 partial" in spec["metrics"]["baseline"])
    d = spec["dispatch"]
    check("cap 36, retries 0, max attempts 1, no fallback or substitution",
          d["request_cap"] == 36 and d["retries"] == 0 and d["max_attempts_per_request"] == 1
          and d["fallback"] is False and d["model_substitution"] is False)
    check("dispatch authorised only because the release was granted", d["authorised"] is True
          and "conditional release" in d["release"])

    print()
    if FAIL:
        print(f"FAILED {len(FAIL)}: {FAIL}")
        return 1
    print("ALL PHASE B PRE-DISPATCH CONTROLS PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
