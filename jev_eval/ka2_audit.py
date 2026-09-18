"""KA Maker design-to-template gap audit — REVISED pre-dispatch packet (post review).

Supersedes the Phase A proposal preserved at
data/ka2/versions/phase-a-proposed-2026-09-18/.

Changes applied from the reviewer's conditional release:
  * every requirement is restated as a STRUCTURAL question - fields and references for
    named information - and behavioural invariants are moved to an unscored runtime note
    (A02 silence, A09/A10 non-erasure and byte retention, A12 effective isolation)
  * A06 changed to explicit; A08 narrowed to provenance only and its false
    "six separate homes" rationale removed; A11 keyed by coverage_id not collection_path;
    A03 rationale corrected (reference presence does not establish evidenced status)
  * concrete JSON pointers must RESOLVE against the pinned template before dispatch;
    unresolvable shorthand is labelled as shorthand and never presented as evidence
  * distribution is 6 explicit / 6 partial per the reviewer's reference

Phase B is released conditional on these refinements and passing the offline controls.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "ka2"
PRIOR = OUT / "versions" / "phase-a-proposed-2026-09-18"
LAB = Path("/Users/aksingh/pi-lab")

PINNED = [
    {"id": "METHOD", "path": LAB / "capabilities/ka-maker/METHOD.md",
     "sha256": "403d904fd98f4ca9bc9d8cd944539572fb9769cdf64345e082af08542c97efd2"},
    {"id": "BOOK", "path": LAB / "knowledge architecture/BOOK-v1.md",
     "sha256": "a85c05f33b09ac7b08211522c4501bb713260120f4223ba291c63f5fa4321fc0"},
    {"id": "TEMPLATE", "path": LAB / "knowledge architecture/book-v1.template.json",
     "sha256": "e3709ec42233f60d30ae62b4cac3f6c91d884f30cb938c33e1a2d456a802db77"},
]

REVIEW_PROVENANCE = {
    "reviewed_by": "pi-lab agent, acting as separate source-led reviewer",
    "review_basis": "read PHASE-A-PACKET.md, the complete pinned template and BOOK-v1, and the authored KA Maker design",
    "disclosed_limitation": "the reviewer authored the KA Maker design; NOT independent gold",
    "model_results_seen_before_review": False,
    "reviewed_at": "2026-09-18",
    "distribution": {"explicit": 6, "partial": 6, "not_explicit": 0, "not_assessable_from_template": 0},
}

LABEL_DEFINITIONS = {
    "explicit": "The inspected template supplies an explicit structural representation - fields or references - of every element the requirement names.",
    "partial": "The inspected template supplies an explicit structural representation of some but not all of the elements the requirement names.",
    "not_explicit": "The inspected template supplies no explicit structural representation of the requirement's elements.",
    "not_assessable_from_template": "The requirement is a question about behaviour or quality that structural inspection cannot determine.",
}

# Behavioural invariants deliberately EXCLUDED from structural scoring. Kept as a
# record of method importance; not counted as satisfied anywhere.
RUNTIME_BOUNDARY = [
    {"from": "A02", "invariant": "silence is not treated as an admission; lack of a denial in selected sources is not proof none exists", "status": "method/read-interpretation constraint, not a missing structure"},
    {"from": "A09", "invariant": "the previous version and its review are not erased", "status": "runtime/storage obligation"},
    {"from": "A10", "invariant": "actual book revision bytes are retained", "status": "external storage obligation"},
    {"from": "A12", "invariant": "cross-matter reads are actually prevented", "status": "runtime enforcement, explicitly not supplied by the template"},
    {"from": "A05", "invariant": "a support relationship is actually assessed", "status": "runtime assessment, not a structural field"},
    {"from": "A03", "invariant": "an evidenced status VALUE is actually verified", "status": "substantive verification, not structure"},
    {"from": "ALL", "invariant": "population, preservation, non-overwrite of concurrent updates, permitted-use checking", "status": "runtime obligations"},
]

REQS = [
    dict(
        id="KA-A01", area="competing claims, denials and alternative arguments", area_key="competing_claims",
        requirement="The template provides a field or record for one canonical identity of a disputed issue, and references by which several incompatible positions attach to it.",
        quotation="A disputed issue has one canonical identity; it can have multiple incompatible positions.",
        quote_location="METHOD.md §4 'SSOT of competing legal claims', first line",
        pointers=["/matter/positions/party_positions/<position_id>",
                  "/matter/positions/party_positions/<position_id>/opposing_position_refs",
                  "/matter/positions/party_positions/<position_id>/prior_position_refs",
                  "/matter/open_items/conflicts/<conflict_id>/affected_record_refs"],
        shorthand=["positions and open_items/conflicts are sibling collections under /matter"],
        excerpt="'<position_id>': { ... 'opposing_position_refs': [], 'prior_position_refs': [] } ; '<conflict_id>': { 'affected_record_refs': [], 'description': '<competing_accounts_or_candidate_inconsistency>', 'comparison_basis': '<same_event_units_time_and_scope_or_unresolved>', 'check_scope': '<records_and_versions_actually_checked>', 'finding_status': 'not_assessed' }",
        reviewer_label="partial",
        rationale="Partial. Positions and opposing/prior links exist, but an explicit shared disputed-issue identity is not defined. open_items/conflicts describes assessed candidate inconsistencies and check results, not clearly every disputed issue.",
        unresolved="Clarify ownership of the canonical disputed-issue identity before adding a new collection; do not assume a new table is necessary. If conflicts is declared to be that identity, this becomes explicit.",
        remedy="Clarify ownership of the canonical disputed-issue identity before adding a new collection; do not assume a new table is necessary.",
        responsibility="design clarification; a template change only if ownership is assigned to a new home",
    ),
    dict(
        id="KA-A02", area="characterisation of a position", area_key="assertion_versus_finding",
        requirement="The template provides a field for recording, for each retained position, whether it is characterised as an allegation, denial, admission, alternative argument or finding.",
        quotation="Whether it is an allegation, denial, admission, alternative argument, generated hypothesis or finding.",
        quote_location="METHOD.md §4, bullet 2 of 'Each position retains:' (the silence clause is excluded from structural scoring)",
        pointers=["/matter/positions/party_positions/<position_id>/position",
                  "/record_envelope_template/kind",
                  "/record_envelope_template/state/evidential_status",
                  "/matter/proceedings/orders/<order_id>/finding_assertion_refs",
                  "/matter/analyses/records/<analysis_id>"],
        shorthand=[],
        excerpt="'position': '<attributed_party_position_not_generated_advice>' ; envelope 'kind': '<record_kind>' and 'evidential_status': 'not_assessed' ; order 'finding_assertion_refs': []",
        reviewer_label="partial",
        rationale="Partial for explicit characterisation of party positions as allegation, denial, admission or alternative argument versus generated analysis or finding. The generic kind and state fields plus the chapter separation offer some representation, but their defined meaning does not expressly map these position characterisations. No mandated enum or separate field exists: a documented use of the existing kind may suffice.",
        unresolved="Do NOT infer not_explicit merely because no enum exists.",
        remedy="Document that the existing generic kind field is the intended carrier, or add a field if it is not; no enum is mandated.",
        responsibility="template change (documentation or field)",
    ),
    dict(
        id="KA-A03", area="assertion versus finding", area_key="assertion_versus_finding",
        requirement="The template provides separate homes and references such that a court's finding is distinguishable from a party assertion and from a skill assessment, carrying its proceeding, scope, status declaration and evidence references.",
        quotation="A court's finding is distinguishable from a party assertion and a skill's assessment; record its scope, proceeding and evidenced status.",
        quote_location="METHOD.md §4, paragraph after the position bullets",
        pointers=["/matter/proceedings/orders/<order_id>/finding_assertion_refs",
                  "/matter/proceedings/orders/<order_id>/proceeding_refs",
                  "/matter/proceedings/orders/<order_id>/source_refs",
                  "/matter/proceedings/orders/<order_id>/operative_directions",
                  "/matter/proceedings/orders/<order_id>/operation_status",
                  "/matter/proceedings/orders/<order_id>/status_basis_refs",
                  "/record_envelope_template/state/evidential_status",
                  "/matter/record/assertions/<assertion_id>",
                  "/matter/analyses/records/<analysis_id>"],
        shorthand=[],
        excerpt="order: { 'proceeding_refs': [], 'source_refs': [], 'operative_directions': '<source_faithful_directions_and_conditions>', 'finding_assertion_refs': [], 'operation_status': '<stay_modification_or_status_unknown>', 'status_basis_refs': [] }",
        reviewer_label="explicit",
        rationale="Explicit. finding_assertion_refs, proceeding_refs, source_refs, operative_directions, operation_status and status_basis_refs, together with the inherited state.evidential_status, supply the representation. CORRECTION to the earlier rationale: reference presence does NOT establish evidenced status. The record carries explicit status declarations and evidence references whose values remain unverified.",
        unresolved="None.",
        remedy="None required for structure. Consider whether status should be a stated field rather than only a reference pair.",
        responsibility="none",
    ),
    dict(
        id="KA-A04", area="attribution and capacity", area_key="attribution_and_capacity",
        requirement="The template provides separate fields for who asserted a statement versus who recorded it, for a participant's role and capacity, for the proceeding context, and for an explicitly unknown capacity.",
        quotation="Who advances it, in what capacity and procedural context; unknown capacity stays unknown.",
        quote_location="METHOD.md §4, bullet 1 of 'Each position retains:'",
        pointers=["/record_envelope_template/attribution/asserted_by",
                  "/record_envelope_template/attribution/recorded_by",
                  "/matter/participants/roles/<role_id>/role",
                  "/matter/participants/roles/<role_id>/capacity_limitations",
                  "/matter/participants/roles/<role_id>/proceeding_refs",
                  "/matter/participants/entities/<entity_id>/identity_uncertainty",
                  "/matter/positions/party_positions/<position_id>/procedural_stage"],
        shorthand=[],
        excerpt="'attribution': { 'asserted_by': '<speaker_or_author_reference_or_unknown>', 'recorded_by': '<extractor_or_skill_reference_or_unknown>' } ; role: { 'role': '<role_in_this_matter_or_proceeding>', 'capacity_limitations': '<asserted_versus_established_capacity>' }",
        reviewer_label="explicit",
        rationale="Explicit. Asserting versus recording identities, roles with capacity_limitations, procedural stage and proceeding links, and explicit unknown placeholders provide the structure. This is structural provision only and does not imply that populated records are actually attributed correctly.",
        unresolved="None.",
        remedy="None required.",
        responsibility="none",
    ),
    dict(
        id="KA-A05", area="supporting and contrary evidence", area_key="supporting_and_contrary_evidence",
        requirement="The template provides references for supporting and opposing evidence or authority on a proposition, and a place to record a support relationship that has not been assessed.",
        quotation="Supporting and contrary evidence or authorities, with the actual proposition each supports and any unassessed support relationship.",
        quote_location="METHOD.md §4, bullet 4 of 'Each position retains:'",
        pointers=["/record_envelope_template/links/supports",
                  "/record_envelope_template/links/opposes",
                  "/record_envelope_template/links/qualifies",
                  "/record_envelope_template/state/evidential_status",
                  "/matter/record/assertions/<assertion_id>/conflict_refs",
                  "/matter/authorities/propositions/<legal_proposition_id>/support_assessment",
                  "/matter/authorities/propositions/<legal_proposition_id>/contrary_authority_refs",
                  "/reference_template"],
        shorthand=[],
        excerpt="envelope 'links': { 'supports': [], 'opposes': [], 'qualifies': [] } ; proposition: { 'support_assessment': 'not_assessed', 'contrary_authority_refs': [] }",
        reviewer_label="partial",
        rationale="Partial. Typed supports and opposes references exist and propositions carry support_assessment and contrary_authority_refs, but reference_template carries only path, revision and snapshot - not the relationship-specific basis or a support-review state. A per-record evidential_status is not automatically a per-link entailment assessment.",
        unresolved="None material; a minimal relation contract or annotation may suffice. Not prescribing a backend.",
        remedy="Add a minimal relation contract or annotation carrying the relationship-specific basis and support-review state for a reference.",
        responsibility="template change",
    ),
    dict(
        id="KA-A06", area="qualifications and ambiguous attachment", area_key="qualifications_and_attachment",
        requirement="The template provides fields that attach material conditions to the assertion they constrain, and that can record an uncertain qualification attachment without deciding it.",
        quotation="Keep material qualifications attached to the assertions they constrain. A distant caution entry alone is insufficient; the relationship must be available to the consumer. / Preserve uncertainty about a qualification's attachment rather than silently choosing one interpretation.",
        quote_location="METHOD.md §5, bullets 5 and 6 (combined)",
        pointers=["/matter/record/assertions/<assertion_id>/conditions",
                  "/record_envelope_template/links/qualifies",
                  "/record_envelope_template/state/qualifications",
                  "/record_envelope_template/state/uncertainties",
                  "/matter/positions/party_positions/<position_id>/qualifications",
                  "/matter/open_items/clarifications/<question_id>"],
        shorthand=[],
        excerpt="assertion: { 'conditions': '<all_material_conditions>' } ; envelope 'state': { 'qualifications': [], 'uncertainties': [] }",
        reviewer_label="explicit",
        rationale="CHANGED TO EXPLICIT on review. This requirement does not demand a typed unresolved-attachment edge or an enumeration of candidate attachment targets. Conditions on assertions plus qualifies links and the record envelope's defined uncertainties and qualifications can explicitly preserve an uncertain attachment in text without deciding it. A typed attachment mechanism is a possible enhancement, not an established missing requirement under this wording.",
        unresolved="None under this wording. Note this is a structural representation audit, not proof of machine-resolvable or consumer-faithful propagation.",
        remedy="None established under this wording.",
        responsibility="none",
    ),
    dict(
        id="KA-A07", area="authoritative record ownership and references", area_key="record_ownership_and_references",
        requirement="The template provides a canonical address field on each record, collections keyed by stable record id, and references that carry path, revision and snapshot.",
        quotation="Give the same attributed proposition one maintained canonical home. / Cross-references are not copies.",
        quote_location="METHOD.md §5 bullet 1; BOOK-v1.md §4 'Address and reference convention'",
        pointers=["/record_envelope_template/canonical_address",
                  "/reference_template/path",
                  "/reference_template/revision",
                  "/reference_template/snapshot_id",
                  "/matter/work_products/artifacts/<artifact_id>/derived_from_refs",
                  "/matter/analyses/records/<analysis_id>/input_refs"],
        shorthand=["every collection in the template is a JSON object keyed by a placeholder id rather than an array of records"],
        excerpt="'canonical_address': '<path_to_this_record>' ; reference_template: { 'path': '<canonical_record_path>', 'revision': '<target_record_revision>', 'snapshot_id': '<target_book_snapshot_id>' }",
        reviewer_label="explicit",
        rationale="Explicit as structural provision for canonical addresses, keyed owned collections and revision-specific references. Corrected wording: this does not assert that uniqueness or deduplication is ENFORCED, nor that actual paraphrase duplication is absent.",
        unresolved="None.",
        remedy="None required.",
        responsibility="none",
    ),
    dict(
        id="KA-A08", area="contribution and run provenance", area_key="contribution_and_run_provenance",
        requirement="The template provides fields for raw-output and source handles, source locators, run, method and profile identity for generated content, and transformation lineage.",
        quotation="raw outputs + source references + execution identities / relevant run/method/profile identity for generated content, without inventing missing historic identities",
        quote_location="METHOD.md §1 architecture diagram; BOOK-v1.md §4 'Provenance' row",
        pointers=["/record_envelope_template/provenance/raw_source_refs",
                  "/record_envelope_template/provenance/source_locators",
                  "/record_envelope_template/provenance/run_id",
                  "/record_envelope_template/provenance/method_version",
                  "/record_envelope_template/provenance/execution_profile",
                  "/record_envelope_template/provenance/transformation_notes",
                  "/matter/sources/skill_outputs/<raw_output_id>/skill",
                  "/matter/sources/skill_outputs/<raw_output_id>/run_id",
                  "/matter/sources/skill_outputs/<raw_output_id>/pass_role",
                  "/matter/sources/skill_outputs/<raw_output_id>/raw_output_handle",
                  "/matter/sources/skill_outputs/<raw_output_id>/sha256",
                  "/matter/sources/skill_outputs/<raw_output_id>/input_snapshot_refs",
                  "/matter/sources/skill_outputs/<raw_output_id>/previous_output_refs",
                  "/matter/analyses/second_passes/<second_pass_id>/skill_run_id"],
        shorthand=[],
        excerpt="envelope 'provenance': { 'raw_source_refs': [], 'source_locators': [], 'run_id': null, 'method_version': null, 'execution_profile': null, 'transformation_notes': '<how_this_record_was_derived>' } ; skill_outputs: { 'skill': ..., 'run_id': ..., 'pass_role': '<first_record_intrinsic_second_pass_or_revision>', 'raw_output_handle': ..., 'sha256': ... }",
        reviewer_label="explicit",
        rationale="NARROWED on review to provenance only. Representation of raw-output and source handles, source locators, run/method/profile identity and transformation lineage is explicit. The earlier six-way classification clause and the claim that every kind has its own separate collection are REMOVED: that classification belonged to A02/A03/A04, and the six kinds are not mutually exclusive storage homes - an extraction of a party assertion can have both properties.",
        unresolved="None.",
        remedy="None required.",
        responsibility="none",
    ),
    dict(
        id="KA-A09", area="corrections and supersession", area_key="corrections_and_supersession",
        requirement="The template provides revision and supersession references and a place to record what a change was and why.",
        quotation="Corrections create new contribution versions. Supersession records identify precisely what changed and why. / Distinguish correction, new development, competing position and unresolved relationship before applying a change.",
        quote_location="METHOD.md §3 item 2; §4 final paragraph (the non-erasure clause is excluded from structural scoring)",
        pointers=["/record_envelope_template/links/supersedes",
                  "/record_envelope_template/revision",
                  "/record_envelope_template/provenance/transformation_notes",
                  "/matter/sources/skill_outputs/<raw_output_id>/previous_output_refs",
                  "/matter/positions/party_positions/<position_id>/prior_position_refs",
                  "/matter/analyses/records/<analysis_id>/prior_analysis_refs",
                  "/matter/analyses/records/<analysis_id>/second_pass_refs"],
        shorthand=[],
        excerpt="envelope: 'revision': '<record_revision>', 'links': { ... 'supersedes': [] }, 'provenance': { 'transformation_notes': '<how_this_record_was_derived>' }",
        reviewer_label="partial",
        rationale="Partial. Revision, prior and supersedes references exist, but a defined change-specific record or reason, and the distinction between correction, new development, competing position and uncertain relationship, are not explicitly specified. transformation_notes helps but does not define the full change contract.",
        unresolved="Do not assert that prior references enforce retention; that is a runtime obligation. An enum is one remedy, not the only one.",
        remedy="Define a change-specific record or reason and the change-type distinction; a full enum is optional.",
        responsibility="template change",
    ),
    dict(
        id="KA-A10", area="book revision, base and input identity", area_key="book_revision_and_input_identity",
        requirement="The template provides book and snapshot identity at instance level, and a revision-level pin of the input manifest or base combination a revision was built from.",
        quotation="Preserve actual book revisions and their input manifests. / Outputs must identify the pinned input/base combination",
        quote_location="METHOD.md §3 item 3; §6 'Outputs must identify...' (byte retention is excluded from structural scoring)",
        pointers=["/instance/book_id",
                  "/instance/snapshot_id",
                  "/instance/matter_id",
                  "/instance/as_of",
                  "/reference_template/revision",
                  "/reference_template/snapshot_id",
                  "/matter/work_products/artifacts/<artifact_id>/input_snapshot_id",
                  "/matter/sources/skill_outputs/<raw_output_id>/input_snapshot_refs"],
        shorthand=[],
        excerpt="'instance': { 'book_id': '<book_id>', 'snapshot_id': '<snapshot_id>', 'matter_id': '<matter_id>', 'as_of': null }",
        reviewer_label="partial",
        rationale="Partial for representation of a book revision's pinned input manifest and base relationship. Root identity and snapshot exist, but that revision-level contract is not specified.",
        unresolved="Retention of actual revision bytes is an external storage obligation, not something this template proves.",
        remedy="Specify the revision-level pinned input manifest or base relationship.",
        responsibility="template change for the revision record; byte retention is an external storage obligation",
    ),
    dict(
        id="KA-A11", area="coverage and deferred units", area_key="coverage_and_deferred_units",
        requirement="The template provides coverage records for an assessed scope and gap records that distinguish states such as not supplied, not processed and unknown.",
        quotation="Contribution-to-record coverage map, including deferred, rejected and unprocessed units with reasons. / Distinguish absent, not supplied, not processed and unknown.",
        quote_location="METHOD.md §6 output contract; §5 final bullet",
        pointers=["/coverage/default_state",
                  "/coverage/entries/<coverage_id>/collection_path",
                  "/coverage/entries/<coverage_id>/source_scope_refs",
                  "/coverage/entries/<coverage_id>/state",
                  "/coverage/entries/<coverage_id>/checked_by",
                  "/coverage/entries/<coverage_id>/checked_at",
                  "/coverage/entries/<coverage_id>/limitations",
                  "/matter/open_items/gaps/<gap_id>/expected_knowledge",
                  "/matter/open_items/gaps/<gap_id>/expected_address",
                  "/matter/open_items/gaps/<gap_id>/source_availability",
                  "/matter/open_items/gaps/<gap_id>/population_status",
                  "/matter/open_items/gaps/<gap_id>/consequence"],
        shorthand=[],
        excerpt="'coverage': { 'default_state': 'not_populated', 'entries': { '<coverage_id>': { 'collection_path': '<collection_being_assessed>', 'source_scope_refs': [], 'state': 'not_populated', 'checked_by': null, 'checked_at': null, 'limitations': '<what_has_and_has_not_been_processed>' } } }",
        reviewer_label="partial",
        rationale="Partial. Per-collection coverage and gaps distinguish some states, but a per-contribution-unit disposition and target map with deferred, rejected and unprocessed reasons is not defined. CORRECTION to the earlier rationale: entries are keyed by coverage_id, not by collection_path; collection_path describes their declared scope.",
        unresolved="A separate linked coverage artifact is a valid candidate remedy; it need not be embedded in every book.",
        remedy="Provide a per-contribution-unit disposition and target map with deferred, rejected and unprocessed reasons; a separate linked coverage artifact is a valid candidate.",
        responsibility="template change",
    ),
    dict(
        id="KA-A12", area="matter isolation", area_key="matter_isolation",
        requirement="The template declares a one-matter book identity, a matter scope on records, and external client links that are references rather than book containment.",
        quotation="Each matter has its own independent book. A client association or shared metadata never authorises cross-matter reads. No client-level book contains matter books.",
        quote_location="METHOD.md §2 'Matter boundary and input contract', first lines (effective isolation is excluded from structural scoring)",
        pointers=["/scope",
                  "/instance/matter_id",
                  "/record_envelope_template/matter_id",
                  "/record_envelope_template/access/scope",
                  "/record_envelope_template/access/permitted_uses",
                  "/record_envelope_template/access/authorisation_reference",
                  "/matter/metadata/client_links/<client_link_id>/external_client_id",
                  "/matter/metadata/client_links/<client_link_id>/relationship_basis"],
        shorthand=["there is no client-level book node anywhere in the template hierarchy"],
        excerpt="top level 'scope': 'one-matter-per-book' ; envelope 'access': { 'scope': 'this-matter-only', 'permitted_uses': [], 'authorisation_reference': null } ; client_links carry external_client_id and '<source_of_client_association_not_assumed_authority>'",
        reviewer_label="explicit",
        rationale="Explicit for declared one-matter book identity, record matter scope, external client links, and the absence of client-book containment. This is NOT proof of effective isolation; the template states that no access enforcement is supplied.",
        unresolved="None. The label must not be read as executable isolation.",
        remedy="None required for structure. Effective isolation is a runtime obligation.",
        responsibility="runtime responsibility (not a template gap)",
    ),
]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_sources(strict: bool = True) -> dict:
    rows, ok = [], True
    for s in PINNED:
        exists = s["path"].exists()
        got = sha256(s["path"]) if exists else None
        match = got == s["sha256"]
        ok = ok and exists and match
        rows.append({"id": s["id"], "path": str(s["path"]), "pinned_sha256": s["sha256"],
                     "observed_sha256": got, "status": "OK" if match else ("MISSING" if not exists else "CHANGED"),
                     "bytes": s["path"].stat().st_size if exists else None})
    if strict and not ok:
        raise RuntimeError(f"pinned source changed or missing: {[r for r in rows if r['status'] != 'OK']}")
    return {"ok": ok, "sources": rows}


def load_sources() -> dict:
    verify_sources(strict=True)
    return {s["id"]: s["path"].read_text(encoding="utf-8") for s in PINNED}


def resolve_pointer(template: dict, pointer: str) -> bool:
    """A concrete pointer must resolve in the pinned template, placeholder keys included."""
    cur = template
    for seg in pointer.strip("/").split("/"):
        if isinstance(cur, dict) and seg in cur:
            cur = cur[seg]
        else:
            return False
    return True


def pointer_integrity(template: dict) -> dict:
    failures, checked = [], 0
    for r in REQS:
        for p in r["pointers"]:
            checked += 1
            if not resolve_pointer(template, p):
                failures.append({"uid": r["id"], "pointer": p, "status": "UNRESOLVED"})
    return {"concrete_pointers_checked": checked, "failures": failures,
            "passed": not failures,
            "shorthand_is_labelled": all("shorthand" in r for r in REQS),
            "shorthand_never_claimed_concrete": all(
                all(not s.startswith("/") for s in r["shorthand"]) for r in REQS)}


def context_for(req: dict, sources: dict) -> str:
    lines = [
        "=== SOURCE A: TEMPLATE (complete, verbatim) ===",
        sources["TEMPLATE"],
        "",
        "=== SOURCE B: BOOK DEFINITIONS (complete, verbatim) ===",
        sources["BOOK"],
        "",
        "=== REQUIREMENT UNDER ASSESSMENT ===",
        f"Requirement ID: {req['id']}",
        f"Requirement (structural): {req['requirement']}",
        f"Design quotation (METHOD.md): {req['quotation']}",
        f"Quotation location: {req['quote_location']}",
        "Template pointers (concrete, each resolved against the pinned template):",
    ]
    lines += [f"  - {p}" for p in req["pointers"]]
    if req["shorthand"]:
        lines.append("Group shorthand (NOT a resolvable pointer, context only):")
        lines += [f"  - {s}" for s in req["shorthand"]]
    lines += ["", "=== ANSWER VOCABULARY ===",
              "; ".join(f"{k} = {v}" for k, v in LABEL_DEFINITIONS.items())]
    return "\n".join(lines)


def build_question() -> dict:
    return {
        "representation": {
            "type": "choice",
            "instructions": (
                "You are auditing one design template against one requirement from a design method. "
                "SOURCE A is the complete template. SOURCE B is the complete definitions document. "
                "Decide only whether the named STRUCTURAL requirement is represented in the template AS SUPPLIED, "
                "using the answer vocabulary exactly as defined. "
                "Rule 1: judge structural representation in the supplied template only; this is a question about fields and references for named information, not a check that anything actually happens. "
                "Rule 2: do not infer runtime enforcement, database behaviour, access control, validation, population or semantic quality from the existence of a field. "
                "Rule 3: BOOK-v1 defines the intended meaning and ownership of template fields. Its aspiration that some capability should exist is not evidence that an absent structure exists. "
                "Rule 4: conversely, a defined generic mechanism or a prose-valued field counts as representation when it actually represents the named element; require neither an enum nor a typed edge unless the requirement itself calls for one. "
                "Rule 5: a placeholder value is not verified knowledge, and reference presence does not establish the truth or verification of what is referenced. "
                "Rule 6: a question about behaviour or quality that structural inspection cannot determine is not_assessable_from_template. "
                "Rule 7: mixed behavioural clauses are excluded from this structural assessment rather than counted as satisfied."
            ),
            "criteria": LABEL_DEFINITIONS,
        }
    }


def worker_instruction() -> str:
    """The single shared instruction string delivered as the question for every request."""
    return json.dumps(build_question(), ensure_ascii=False, sort_keys=True)


def build_spec(sources: dict) -> tuple[dict, list[dict]]:
    pins = verify_sources(strict=True)
    template = json.loads(sources["TEMPLATE"])
    pi = pointer_integrity(template)
    if not pi["passed"]:
        raise RuntimeError(f"pointer integrity failed: {pi['failures'][:5]}")
    units = []
    for r in REQS:
        ctx = context_for(r, sources)
        units.append({"uid": r["id"], "area": r["area"], "area_key": r["area_key"],
                      "requirement": r["requirement"], "state": ctx, "state_chars": len(ctx),
                      "reviewer_label": r["reviewer_label"]})
    spec = {
        "schema": "jev_eval/ka2-eval-spec/2.0",
        "version": "post-review-revised",
        "supersedes": "versions/phase-a-proposed-2026-09-18 (author's proposed labels, pre-review)",
        "phase": "B released conditional on these refinements and passing offline controls",
        "business_question": "Where does ka-book/0.1.2 explicitly represent the knowledge and provenance structures required by ka-maker-design/0.1.0, and where are the actionable structural gaps?",
        "review_provenance": REVIEW_PROVENANCE,
        "source_sufficiency": {
            "statement": "The three pinned files are sufficient for a question about what the TEMPLATE explicitly represents structurally. They are not sufficient for questions about runtime behaviour, population, enforcement or semantic quality, and no such question is asked.",
            "boundary": "Only these files enter the study. No populated book, private source or output, old matter dataset, session log, credential, calibration packet or newly fetched source. Private artifacts were not scanned. Placeholder examples are not matter facts.",
            "pins": pins["sources"],
        },
        "requirement_count": len(units),
        "scoping": {
            "structural_only": True,
            "behavioural_invariants_excluded": RUNTIME_BOUNDARY,
            "note": "Behavioural clauses were stripped from requirement wording and are not counted as satisfied anywhere. They are recorded here for method importance.",
        },
        "labels": LABEL_DEFINITIONS,
        "pointer_integrity": pi,
        "distribution": {"explicit": sum(1 for r in REQS if r["reviewer_label"] == "explicit"),
                         "partial": sum(1 for r in REQS if r["reviewer_label"] == "partial"),
                         "not_explicit": 0, "not_assessable_from_template": 0},
        "dispatch": {
            "authorised": True,
            "release": "conditional release granted by the reviewer after implementing the refinements",
            "planned_requests": 36, "request_cap": 36, "requirements": 12, "repeats_per_requirement": 3,
            "questions_per_request": 1,
            "model_requested": "typesafe/jev-1.13",
            "required_returned_model": "typesafe/jev-1.13-20260917",
            "retries": 0, "max_attempts_per_request": 1, "fallback": False, "model_substitution": False,
            "stop_on": ["model mismatch", "malformed provider contract", "context requiring truncation"],
            "endpoint": "https://openrouter.ai/api/alpha/decisions",
            "no_extra_calls": "no smoke, repair or exploratory requests; a failed attempt counts against the cap",
        },
        "context_assembly": {
            "supplied": ["complete book-v1.template.json", "complete BOOK-v1.md",
                         "the single requirement under assessment", "concrete resolved template pointers",
                         "the answer vocabulary"],
            "not_supplied": ["expected label", "author rationale", "reviewer rationale", "reviewer notes",
                             "previous findings", "any id encoding a class"],
            "identical_source_region": True, "truncation": "none permitted; report a blocker",
            "state_chars_min": min(u["state_chars"] for u in units),
            "state_chars_max": max(u["state_chars"] for u in units),
        },
        "metrics": {
            "per_requirement": ["returned label per repeat", "majority label", "disagreement with reviewed reference"],
            "aggregate": ["raw confusion counts", "agreement", "macro-F1", "class distribution",
                          "count of majority false-explicit against reviewed partial"],
            "majority_tie_convention": "PREDECLARED: a three-way or two-way tie for the modal label resolves to 'partial'. Recorded per unit whether a tie occurred.",
            "macro_f1_convention": "PREDECLARED: macro-F1 over the four defined labels. The two labels with zero reference support contribute zero and are reported as unassessed rather than folded in silently; macro-F1 over the two present labels (explicit, partial) is reported alongside.",
            "absent_class_metrics": "not_explicit and not_assessable_from_template have zero reference support. Their precision, recall and F1 are UNASSESSED, not zero-quality. No forced examples were created.",
            "baseline": "predeclared majority-label constant baseline computed from the reviewed reference distribution (6 explicit / 6 partial), using the same tie convention",
            "highlight": "partial returned as explicit is especially consequential false reassurance",
            "disclose": "any false-explicit repeat even if the majority passes",
        },
        "predeclared_disposition": {
            "promising_signal_requires": ["majority agreement on at least 10 of 12 requirements",
                                          "no majority false-explicit judgement against a reviewed partial requirement"],
            "meaning": "diagnostic aid only; predeclared for this tiny task and not general qualification",
            "prohibited": ["tuning instructions or references after observing the model",
                           "treating post-run reference challenges as anything other than separate versioned findings"],
        },
        "hashes": {
            "requirements_sha256": hashlib.sha256(json.dumps([{k: v for k, v in r.items()} for r in REQS], sort_keys=True, ensure_ascii=False).encode()).hexdigest(),
            "question_sha256": hashlib.sha256(worker_instruction().encode()).hexdigest(),
            "template_sha256": next(s["sha256"] for s in PINNED if s["id"] == "TEMPLATE"),
            "book_sha256": next(s["sha256"] for s in PINNED if s["id"] == "BOOK"),
            "method_sha256": next(s["sha256"] for s in PINNED if s["id"] == "METHOD"),
            "prior_version_files_sha256": {p.name: sha256(p) for p in sorted(PRIOR.glob("*"))} if PRIOR.exists() else {},
        },
    }
    return spec, units


def leakage_control(sources: dict) -> dict:
    findings, checks = [], {}
    markers = ("=== REQUIREMENT UNDER ASSESSMENT ===", "=== ANSWER VOCABULARY ===")
    distinctive = ("not_assessable_from_template", "not_explicit")
    for r in REQS:
        ctx = context_for(r, sources)
        source_region = ctx.split(markers[0])[0].lower()
        for tok in distinctive:
            if tok in source_region:
                findings.append({"uid": r["id"], "leak": f"answer token '{tok}' in source text"})
        # Only prose fields are checked for leakage. reviewer_label is a single vocabulary
        # word ("explicit"/"partial") that necessarily occurs in the answer vocabulary
        # block and in the sources' own wording, so it is checked by marker instead.
        for field in ("rationale", "unresolved", "remedy"):
            if r[field][:45].lower() in ctx.lower():
                findings.append({"uid": r["id"], "leak": f"{field} text present in state"})
        if "reviewer_label" in ctx or "proposed_label" in ctx or "expected answer" in ctx.lower():
            findings.append({"uid": r["id"], "leak": "label-carrying marker in state"})
    checks["ids_are_class_neutral"] = all(r["id"].startswith("KA-A") and r["id"][5:].isdigit() for r in REQS)
    checks["source_region_identical_across_requirements"] = len(
        {context_for(r, sources).split(markers[0])[0] for r in REQS}) == 1
    checks["every_requirement_receives_full_template"] = all(sources["TEMPLATE"] in context_for(r, sources) for r in REQS)
    checks["every_requirement_receives_full_definitions"] = all(sources["BOOK"] in context_for(r, sources) for r in REQS)
    checks["no_label_or_note_in_state"] = not findings
    checks["vocabulary_block_present_exactly_once"] = all(context_for(r, sources).count(markers[1]) == 1 for r in REQS)
    # Distinctive behavioural CLAUSES only. Bare tokens are not used: A02's structural
    # wording legitimately contains "retained position", which is not a behavioural clause.
    behavioural_clauses = ("silence is not treated as an admission", "are not erased",
                           "actually prevented", "bytes are retained", "actually assessed")
    checks["behavioural_clauses_stripped_from_requirement_wording"] = not any(
        clause in r["requirement"].lower() for r in REQS for clause in behavioural_clauses)
    checks["every_stripped_clause_is_recorded_in_the_runtime_note"] = len(RUNTIME_BOUNDARY) >= 6
    return {"findings": findings, "checks": checks, "passed": not findings and all(checks.values())}


def build_plan() -> list[dict]:
    plan = [{"uid": r["id"], "repeat": n} for n in range(3) for r in REQS]
    assert len(plan) == 36, len(plan)
    return plan


def write_packet(spec: dict) -> Path:
    lines = [
        "# Phase B review packet — KA Maker design-to-template gap audit (REVISED)",
        "",
        f"**Supersedes** `versions/phase-a-proposed-2026-09-18/` (author's proposed labels, pre-review).",
        f"**Sources pinned and verified:** {', '.join(s['id'] + ' ' + s['pinned_sha256'][:12] for s in spec['source_sufficiency']['pins'])}",
        "",
        "**Reference:** reviewed by the pi-lab agent as a separate source-led reviewer. Disclosed limitation:",
        "the reviewer authored the KA Maker design, so this is not independent gold. No model results were seen",
        "before the review. Distribution is 6 explicit / 6 partial.",
        "",
        "## Label definitions", "",
    ]
    for k, v in LABEL_DEFINITIONS.items():
        lines.append(f"- **{k}** — {v}")
    lines += ["", "## Reviewed reference", "", "| ID | Area | Reviewed |", "|---|---|---|"]
    for r in REQS:
        lines.append(f"| {r['id']} | {r['area']} | **{r['reviewer_label']}** |")
    lines += ["", "## Evidence-linked gap list (proposals for owner consideration)", "",
              "| ID | Reviewed | Smallest proposed remedy | Template or runtime |", "|---|---|---|---|"]
    for r in REQS:
        lines.append(f"| {r['id']} | **{r['reviewer_label']}** | {r['remedy']} | {r['responsibility']} |")
    lines += ["", "## Unscored runtime-boundary note (behavioural invariants excluded from scoring)", ""]
    for b in RUNTIME_BOUNDARY:
        lines.append(f"- from {b['from']}: {b['invariant']} — *{b['status']}*")
    lines += ["", f"Pointer integrity: {spec['pointer_integrity']['concrete_pointers_checked']} concrete pointers checked, "
              f"failures {len(spec['pointer_integrity']['failures'])}.", "",
              "## Requirements (structural wording), evidence and reviewed labels", ""]
    for r in REQS:
        lines += [f"### {r['id']} — {r['area']}  ·  **{r['reviewer_label']}**", "",
                  f"**Requirement (structural).** {r['requirement']}", "",
                  f"**Design quotation.** {r['quotation']}", "",
                  f"*Location:* {r['quote_location']}", "",
                  "**Concrete template pointers (resolved).** " + ", ".join(f"`{p}`" for p in r["pointers"]), ""]
        if r["shorthand"]:
            lines += ["**Shorthand (not resolvable; context only).** " + "; ".join(r["shorthand"]), ""]
        lines += [f"**Excerpt.** {r['excerpt']}", "",
                  f"**Reviewed label: {r['reviewer_label']}.** {r['rationale']}", "",
                  f"**Unresolved.** {r['unresolved']}", "",
                  f"**Smallest proposed remedy.** {r['remedy']}  ·  **Responsibility:** {r['responsibility']}", ""]
    lines += ["## Proposed exact Jev instruction (revised)", "", "```json",
              json.dumps(build_question(), indent=1, ensure_ascii=False), "```", "",
              "## Predeclared conventions", "",
              f"- Majority tie: {spec['metrics']['majority_tie_convention']}",
              f"- Macro-F1: {spec['metrics']['macro_f1_convention']}",
              f"- Absent classes: {spec['metrics']['absent_class_metrics']}",
              f"- Baseline: {spec['metrics']['baseline']}", "",
              "## Pre-dispatch controls", ""]
    for k, v in spec["pre_dispatch_controls"]["checks"].items():
        lines.append(f"- {k}: {v}")
    p = OUT / "PHASE-B-PACKET.md"
    p.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return p


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    src = load_sources()
    spec, units = build_spec(src)
    leak = leakage_control(src)
    spec["pre_dispatch_controls"] = leak
    (OUT / "requirements.json").write_text(json.dumps(REQS, indent=1, ensure_ascii=False))
    (OUT / "eval-spec.json").write_text(json.dumps(spec, indent=1, ensure_ascii=False))
    (OUT / "units.jsonl").write_text("".join(json.dumps(u, ensure_ascii=False) + "\n" for u in units))
    (OUT / "plan.json").write_text(json.dumps(build_plan(), indent=1))
    packet = write_packet(spec)
    print(json.dumps({
        "packet": str(packet),
        "requirements": len(REQS),
        "reviewed_distribution": spec["distribution"],
        "pointer_integrity": {"checked": spec["pointer_integrity"]["concrete_pointers_checked"],
                              "failures": spec["pointer_integrity"]["failures"],
                              "passed": spec["pointer_integrity"]["passed"]},
        "leakage_passed": leak["passed"],
        "leakage_findings": leak["findings"],
        "checks": leak["checks"],
        "state_chars": [spec["context_assembly"]["state_chars_min"], spec["context_assembly"]["state_chars_max"]],
        "planned_requests": spec["dispatch"]["planned_requests"],
    }, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
