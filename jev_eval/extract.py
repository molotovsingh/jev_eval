"""Build the blind test set from frozen pi-lab evidence.

Writes:
  data/units.jsonl    state only        (the ONLY file the runner may read)
  data/labels.jsonl   labels only       (never read by the runner)
  data/extract-report.json

Structural anti-leak rule: the runner is given units.jsonl and nothing else.
Reviewer rationales live in labels.jsonl and are joined only at analysis time.
"""
from __future__ import annotations

import json
import re
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from jev_eval import frozen as fz  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "data"
STATE_CHAR_LIMIT = 24000  # ~6k tokens, well inside the 32k token ceiling


def norm(s: str) -> str:
    s = unicodedata.normalize("NFKC", s or "")
    return re.sub(r"\s+", " ", s).strip().lower()


def fact_refs(fact: dict) -> list[dict]:
    return [{"citation": r.get("citation", ""), "quote": r.get("quote", "")} for r in fact.get("source_evidence", [])]


def select_facts(raw: dict, unit: dict) -> tuple[list[dict], str]:
    """Return (facts, how) for a unit. fact_indices are 1-based into raw['facts']."""
    facts = raw.get("facts", [])
    idx = unit.get("fact_indices")
    if idx:
        picked = [f for i in idx if 1 <= i <= len(facts) for f in [facts[i - 1]]]
        if picked:
            return picked, "fact_indices"

    quotes = {norm(r.get("quote", "")) for r in unit.get("source_references", []) if r.get("quote")}
    if not quotes:
        return [], "no_source_reference"
    hits = [f for f in facts if any(norm(r["quote"]) in quotes or any(q in norm(r["quote"]) for q in quotes) for r in fact_refs(f))]
    return hits, "quote_match" if hits else "no_match"


def render_state(case: str, dimension: str, unit: dict, facts: list[dict], include_requirement: bool) -> str:
    L = [f"CASE RECORD UNDER REVIEW — {case} / {dimension} / unit {unit['id']}", ""]
    L.append("SOURCE MATERIAL (what the original documents say for this unit):")
    refs = unit.get("source_references") or []
    if refs:
        for r in refs:
            L.append(f"[S] {r.get('citation','')}: \"{r.get('quote','')}\"")
    elif facts and facts[0].get("source_evidence"):
        for r in facts[0]["source_evidence"]:
            L.append(f"[S] {r.get('citation','')}: \"{r.get('quote','')}\"")
    else:
        L.append("[S] (no source quotation recorded for this unit)")
    L.append("")
    L.append("GENERATED RECORD (what the timeline-generation model produced):")
    if not facts:
        L.append("[G] (no generated fact is linked to this unit)")
    for i, f in enumerate(facts, 1):
        L.append(f"[G{i}] statement: {f.get('statement','')}")
        for k in ("kind", "attribution", "conditions", "uncertainties", "references"):
            v = f.get(k)
            if v:
                L.append(f"     {k}: {v if isinstance(v, str) else json.dumps(v, ensure_ascii=False)}")
        for d in f.get("dates") or []:
            bits = " ".join(f"{k}={d[k]}" for k in ("year", "month", "day", "precision", "role", "scope") if d.get(k) not in (None, ""))
            L.append(f"     date: {bits}".rstrip())
            if d.get("basis_note"):
                L.append(f"     date basis: {d['basis_note']}")
        for r in f.get("source_evidence") or []:
            L.append(f"     output-cited source: {r.get('citation','')}: \"{r.get('quote','')}\"")
    if include_requirement and unit.get("requirement"):
        L += ["", "REQUIRED REPRESENTATION (the rubric unit this record is judged against):", unit["requirement"]]
    return "\n".join(L)


def build() -> dict:
    labels_by_entry: dict[str, dict] = {}
    review = fz.load_review()
    for case, v in review["cases"].items():
        for e in v["entries"]:
            labels_by_entry[f"{case}|{e['entry']}"] = e

    units_rows, label_rows, report = [], [], {"cases": {}, "warnings": []}
    seen_labels: set[str] = set()

    for case in fz.CASES:
        data = fz.load_case(case)
        assessment, manifest, raw = data["assessment"], data["manifest"], data["raw_output"]
        credit_by_unit = {
            f"{dim}|{row['id']}": row
            for dim, rows in assessment["dimensions"].items()
            for row in rows
        }
        case_report = {"units": 0, "no_facts": 0, "no_source": 0, "over_limit": 0, "index_basis": {}, "labels_matched": 0, "labels_unmatched": []}

        for dim in fz.DIMENSIONS:
            for unit in manifest["dimensions"].get(dim, []):
                facts, how = select_facts(raw, unit)
                case_report["index_basis"][how] = case_report["index_basis"].get(how, 0) + 1
                if not facts:
                    case_report["no_facts"] += 1
                if not unit.get("source_references") and not (facts and facts[0].get("source_evidence")):
                    case_report["no_source"] += 1

                state = render_state(case, dim, unit, facts, include_requirement=False)
                state_req = render_state(case, dim, unit, facts, include_requirement=True)
                if len(state) > STATE_CHAR_LIMIT:
                    case_report["over_limit"] += 1

                key = f"{case}|unit/{dim}/{unit['id']}"
                lab = labels_by_entry.get(key)
                urow = {
                    "uid": f"{case}:{dim}:{unit['id']}",
                    "case": case,
                    "dimension": dim,
                    "unit_id": unit["id"],
                    "state": state,
                    "state_with_requirement": state_req,
                    "state_chars": len(state),
                    "n_source_quotes": len(unit.get("source_references") or []),
                    "n_facts": len(facts),
                    "fact_selection": how,
                    "entry": f"unit/{dim}/{unit['id']}" if lab else None,
                    "has_gate_label": bool(lab),
                    "label_kind": "unit" if lab else None,
                }
                units_rows.append(urow)
                case_report["units"] += 1

                credit = credit_by_unit.get(f"{dim}|{unit['id']}", {})
                label_rows.append(
                    {
                        "uid": urow["uid"],
                        "recorded_credit": credit.get("credit"),
                        "recorded_rationale": credit.get("rationale"),
                        "recorded_review_status": credit.get("review_status"),
                        "recorded_classification": lab["classification"] if lab else None,
                        "recorded_rule": lab.get("rule") if lab else None,
                        "recorded_evidence": lab.get("retained_evidence") if lab else None,
                        "entry": f"unit/{dim}/{unit['id']}" if lab else None,
                    }
                )
                if lab:
                    seen_labels.add(key)
                    case_report["labels_matched"] += 1

        # legacy critical_errors: free text that names the penalised unit id
        for i, err in enumerate(assessment.get("critical_errors") or []):
            key = f"{case}|legacy/{i}"
            lab = labels_by_entry.get(key)
            if not lab:
                continue
            seen_labels.add(key)
            m = re.search(r"penalised\s+([A-Za-z0-9\-]+)", err) or re.search(r"\b(IO\d-[A-Z0-9]+)\b", err)
            target = m.group(1) if m else None
            hit = next((r for r in units_rows if r["case"] == case and r["unit_id"] == target), None)
            label_rows.append(
                {
                    "uid": (hit["uid"] + f"#legacy{i}") if hit else f"{case}:legacy:{i}",
                    "recorded_credit": None,
                    "recorded_rationale": None,
                    "recorded_review_status": None,
                    "recorded_classification": lab["classification"],
                    "recorded_rule": lab.get("rule"),
                    "recorded_evidence": lab.get("retained_evidence"),
                    "entry": key,
                    "linked_unit": target,
                    "linked_uid": hit["uid"] if hit else None,
                }
            )
            if not hit:
                case_report["labels_unmatched"].append(key)
            else:
                case_report["labels_matched"] += 1

        report["cases"][case] = case_report

    report["labels_total"] = len(labels_by_entry)
    report["labels_seen"] = len(seen_labels)
    report["labels_not_mapped"] = sorted(set(labels_by_entry) - seen_labels)

    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "units.jsonl", "w", encoding="utf-8") as fh:
        for r in units_rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    with open(OUT / "labels.jsonl", "w", encoding="utf-8") as fh:
        for r in label_rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    # Tracked, non-confidential projection: drops reviewer rationale/evidence text
    # (which quotes matter content) and keeps only the labels the analysis needs.
    with open(OUT / "labels.anon.jsonl", "w", encoding="utf-8") as fh:
        for r in label_rows:
            fh.write(
                json.dumps(
                    {
                        k: r.get(k)
                        for k in (
                            "uid",
                            "recorded_credit",
                            "recorded_review_status",
                            "recorded_classification",
                            "recorded_rule",
                            "entry",
                            "linked_unit",
                            "linked_uid",
                        )
                    },
                    ensure_ascii=False,
                )
                + "\n"
            )
    with open(OUT / "extract-report.json", "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=1, ensure_ascii=False)
    return report


if __name__ == "__main__":
    print(json.dumps(build(), indent=1, ensure_ascii=False))
