# Phase B review packet — KA Maker design-to-template gap audit (REVISED)

**Supersedes** `versions/phase-a-proposed-2026-09-18/` (author's proposed labels, pre-review).
**Sources pinned and verified:** METHOD 403d904fd98f, BOOK a85c05f33b09, TEMPLATE e3709ec42233

**Reference:** reviewed by the pi-lab agent as a separate source-led reviewer. Disclosed limitation:
the reviewer authored the KA Maker design, so this is not independent gold. No model results were seen
before the review. Distribution is 6 explicit / 6 partial.

## Label definitions

- **explicit** — The inspected template supplies an explicit structural representation - fields or references - of every element the requirement names.
- **partial** — The inspected template supplies an explicit structural representation of some but not all of the elements the requirement names.
- **not_explicit** — The inspected template supplies no explicit structural representation of the requirement's elements.
- **not_assessable_from_template** — The requirement is a question about behaviour or quality that structural inspection cannot determine.

## Reviewed reference

| ID | Area | Reviewed |
|---|---|---|
| KA-A01 | competing claims, denials and alternative arguments | **partial** |
| KA-A02 | characterisation of a position | **partial** |
| KA-A03 | assertion versus finding | **explicit** |
| KA-A04 | attribution and capacity | **explicit** |
| KA-A05 | supporting and contrary evidence | **partial** |
| KA-A06 | qualifications and ambiguous attachment | **explicit** |
| KA-A07 | authoritative record ownership and references | **explicit** |
| KA-A08 | contribution and run provenance | **explicit** |
| KA-A09 | corrections and supersession | **partial** |
| KA-A10 | book revision, base and input identity | **partial** |
| KA-A11 | coverage and deferred units | **partial** |
| KA-A12 | matter isolation | **explicit** |

## Evidence-linked gap list (proposals for owner consideration)

| ID | Reviewed | Smallest proposed remedy | Template or runtime |
|---|---|---|---|
| KA-A01 | **partial** | Clarify ownership of the canonical disputed-issue identity before adding a new collection; do not assume a new table is necessary. | design clarification; a template change only if ownership is assigned to a new home |
| KA-A02 | **partial** | Document that the existing generic kind field is the intended carrier, or add a field if it is not; no enum is mandated. | template change (documentation or field) |
| KA-A03 | **explicit** | None required for structure. Consider whether status should be a stated field rather than only a reference pair. | none |
| KA-A04 | **explicit** | None required. | none |
| KA-A05 | **partial** | Add a minimal relation contract or annotation carrying the relationship-specific basis and support-review state for a reference. | template change |
| KA-A06 | **explicit** | None established under this wording. | none |
| KA-A07 | **explicit** | None required. | none |
| KA-A08 | **explicit** | None required. | none |
| KA-A09 | **partial** | Define a change-specific record or reason and the change-type distinction; a full enum is optional. | template change |
| KA-A10 | **partial** | Specify the revision-level pinned input manifest or base relationship. | template change for the revision record; byte retention is an external storage obligation |
| KA-A11 | **partial** | Provide a per-contribution-unit disposition and target map with deferred, rejected and unprocessed reasons; a separate linked coverage artifact is a valid candidate. | template change |
| KA-A12 | **explicit** | None required for structure. Effective isolation is a runtime obligation. | runtime responsibility (not a template gap) |

## Unscored runtime-boundary note (behavioural invariants excluded from scoring)

- from A02: silence is not treated as an admission; lack of a denial in selected sources is not proof none exists — *method/read-interpretation constraint, not a missing structure*
- from A09: the previous version and its review are not erased — *runtime/storage obligation*
- from A10: actual book revision bytes are retained — *external storage obligation*
- from A12: cross-matter reads are actually prevented — *runtime enforcement, explicitly not supplied by the template*
- from A05: a support relationship is actually assessed — *runtime assessment, not a structural field*
- from A03: an evidenced status VALUE is actually verified — *substantive verification, not structure*
- from ALL: population, preservation, non-overwrite of concurrent updates, permitted-use checking — *runtime obligations*

Pointer integrity: 94 concrete pointers checked, failures 0.

## Requirements (structural wording), evidence and reviewed labels

### KA-A01 — competing claims, denials and alternative arguments  ·  **partial**

**Requirement (structural).** The template provides a field or record for one canonical identity of a disputed issue, and references by which several incompatible positions attach to it.

**Design quotation.** A disputed issue has one canonical identity; it can have multiple incompatible positions.

*Location:* METHOD.md §4 'SSOT of competing legal claims', first line

**Concrete template pointers (resolved).** `/matter/positions/party_positions/<position_id>`, `/matter/positions/party_positions/<position_id>/opposing_position_refs`, `/matter/positions/party_positions/<position_id>/prior_position_refs`, `/matter/open_items/conflicts/<conflict_id>/affected_record_refs`

**Shorthand (not resolvable; context only).** positions and open_items/conflicts are sibling collections under /matter

**Excerpt.** '<position_id>': { ... 'opposing_position_refs': [], 'prior_position_refs': [] } ; '<conflict_id>': { 'affected_record_refs': [], 'description': '<competing_accounts_or_candidate_inconsistency>', 'comparison_basis': '<same_event_units_time_and_scope_or_unresolved>', 'check_scope': '<records_and_versions_actually_checked>', 'finding_status': 'not_assessed' }

**Reviewed label: partial.** Partial. Positions and opposing/prior links exist, but an explicit shared disputed-issue identity is not defined. open_items/conflicts describes assessed candidate inconsistencies and check results, not clearly every disputed issue.

**Unresolved.** Clarify ownership of the canonical disputed-issue identity before adding a new collection; do not assume a new table is necessary. If conflicts is declared to be that identity, this becomes explicit.

**Smallest proposed remedy.** Clarify ownership of the canonical disputed-issue identity before adding a new collection; do not assume a new table is necessary.  ·  **Responsibility:** design clarification; a template change only if ownership is assigned to a new home

### KA-A02 — characterisation of a position  ·  **partial**

**Requirement (structural).** The template provides a field for recording, for each retained position, whether it is characterised as an allegation, denial, admission, alternative argument or finding.

**Design quotation.** Whether it is an allegation, denial, admission, alternative argument, generated hypothesis or finding.

*Location:* METHOD.md §4, bullet 2 of 'Each position retains:' (the silence clause is excluded from structural scoring)

**Concrete template pointers (resolved).** `/matter/positions/party_positions/<position_id>/position`, `/record_envelope_template/kind`, `/record_envelope_template/state/evidential_status`, `/matter/proceedings/orders/<order_id>/finding_assertion_refs`, `/matter/analyses/records/<analysis_id>`

**Excerpt.** 'position': '<attributed_party_position_not_generated_advice>' ; envelope 'kind': '<record_kind>' and 'evidential_status': 'not_assessed' ; order 'finding_assertion_refs': []

**Reviewed label: partial.** Partial for explicit characterisation of party positions as allegation, denial, admission or alternative argument versus generated analysis or finding. The generic kind and state fields plus the chapter separation offer some representation, but their defined meaning does not expressly map these position characterisations. No mandated enum or separate field exists: a documented use of the existing kind may suffice.

**Unresolved.** Do NOT infer not_explicit merely because no enum exists.

**Smallest proposed remedy.** Document that the existing generic kind field is the intended carrier, or add a field if it is not; no enum is mandated.  ·  **Responsibility:** template change (documentation or field)

### KA-A03 — assertion versus finding  ·  **explicit**

**Requirement (structural).** The template provides separate homes and references such that a court's finding is distinguishable from a party assertion and from a skill assessment, carrying its proceeding, scope, status declaration and evidence references.

**Design quotation.** A court's finding is distinguishable from a party assertion and a skill's assessment; record its scope, proceeding and evidenced status.

*Location:* METHOD.md §4, paragraph after the position bullets

**Concrete template pointers (resolved).** `/matter/proceedings/orders/<order_id>/finding_assertion_refs`, `/matter/proceedings/orders/<order_id>/proceeding_refs`, `/matter/proceedings/orders/<order_id>/source_refs`, `/matter/proceedings/orders/<order_id>/operative_directions`, `/matter/proceedings/orders/<order_id>/operation_status`, `/matter/proceedings/orders/<order_id>/status_basis_refs`, `/record_envelope_template/state/evidential_status`, `/matter/record/assertions/<assertion_id>`, `/matter/analyses/records/<analysis_id>`

**Excerpt.** order: { 'proceeding_refs': [], 'source_refs': [], 'operative_directions': '<source_faithful_directions_and_conditions>', 'finding_assertion_refs': [], 'operation_status': '<stay_modification_or_status_unknown>', 'status_basis_refs': [] }

**Reviewed label: explicit.** Explicit. finding_assertion_refs, proceeding_refs, source_refs, operative_directions, operation_status and status_basis_refs, together with the inherited state.evidential_status, supply the representation. CORRECTION to the earlier rationale: reference presence does NOT establish evidenced status. The record carries explicit status declarations and evidence references whose values remain unverified.

**Unresolved.** None.

**Smallest proposed remedy.** None required for structure. Consider whether status should be a stated field rather than only a reference pair.  ·  **Responsibility:** none

### KA-A04 — attribution and capacity  ·  **explicit**

**Requirement (structural).** The template provides separate fields for who asserted a statement versus who recorded it, for a participant's role and capacity, for the proceeding context, and for an explicitly unknown capacity.

**Design quotation.** Who advances it, in what capacity and procedural context; unknown capacity stays unknown.

*Location:* METHOD.md §4, bullet 1 of 'Each position retains:'

**Concrete template pointers (resolved).** `/record_envelope_template/attribution/asserted_by`, `/record_envelope_template/attribution/recorded_by`, `/matter/participants/roles/<role_id>/role`, `/matter/participants/roles/<role_id>/capacity_limitations`, `/matter/participants/roles/<role_id>/proceeding_refs`, `/matter/participants/entities/<entity_id>/identity_uncertainty`, `/matter/positions/party_positions/<position_id>/procedural_stage`

**Excerpt.** 'attribution': { 'asserted_by': '<speaker_or_author_reference_or_unknown>', 'recorded_by': '<extractor_or_skill_reference_or_unknown>' } ; role: { 'role': '<role_in_this_matter_or_proceeding>', 'capacity_limitations': '<asserted_versus_established_capacity>' }

**Reviewed label: explicit.** Explicit. Asserting versus recording identities, roles with capacity_limitations, procedural stage and proceeding links, and explicit unknown placeholders provide the structure. This is structural provision only and does not imply that populated records are actually attributed correctly.

**Unresolved.** None.

**Smallest proposed remedy.** None required.  ·  **Responsibility:** none

### KA-A05 — supporting and contrary evidence  ·  **partial**

**Requirement (structural).** The template provides references for supporting and opposing evidence or authority on a proposition, and a place to record a support relationship that has not been assessed.

**Design quotation.** Supporting and contrary evidence or authorities, with the actual proposition each supports and any unassessed support relationship.

*Location:* METHOD.md §4, bullet 4 of 'Each position retains:'

**Concrete template pointers (resolved).** `/record_envelope_template/links/supports`, `/record_envelope_template/links/opposes`, `/record_envelope_template/links/qualifies`, `/record_envelope_template/state/evidential_status`, `/matter/record/assertions/<assertion_id>/conflict_refs`, `/matter/authorities/propositions/<legal_proposition_id>/support_assessment`, `/matter/authorities/propositions/<legal_proposition_id>/contrary_authority_refs`, `/reference_template`

**Excerpt.** envelope 'links': { 'supports': [], 'opposes': [], 'qualifies': [] } ; proposition: { 'support_assessment': 'not_assessed', 'contrary_authority_refs': [] }

**Reviewed label: partial.** Partial. Typed supports and opposes references exist and propositions carry support_assessment and contrary_authority_refs, but reference_template carries only path, revision and snapshot - not the relationship-specific basis or a support-review state. A per-record evidential_status is not automatically a per-link entailment assessment.

**Unresolved.** None material; a minimal relation contract or annotation may suffice. Not prescribing a backend.

**Smallest proposed remedy.** Add a minimal relation contract or annotation carrying the relationship-specific basis and support-review state for a reference.  ·  **Responsibility:** template change

### KA-A06 — qualifications and ambiguous attachment  ·  **explicit**

**Requirement (structural).** The template provides fields that attach material conditions to the assertion they constrain, and that can record an uncertain qualification attachment without deciding it.

**Design quotation.** Keep material qualifications attached to the assertions they constrain. A distant caution entry alone is insufficient; the relationship must be available to the consumer. / Preserve uncertainty about a qualification's attachment rather than silently choosing one interpretation.

*Location:* METHOD.md §5, bullets 5 and 6 (combined)

**Concrete template pointers (resolved).** `/matter/record/assertions/<assertion_id>/conditions`, `/record_envelope_template/links/qualifies`, `/record_envelope_template/state/qualifications`, `/record_envelope_template/state/uncertainties`, `/matter/positions/party_positions/<position_id>/qualifications`, `/matter/open_items/clarifications/<question_id>`

**Excerpt.** assertion: { 'conditions': '<all_material_conditions>' } ; envelope 'state': { 'qualifications': [], 'uncertainties': [] }

**Reviewed label: explicit.** CHANGED TO EXPLICIT on review. This requirement does not demand a typed unresolved-attachment edge or an enumeration of candidate attachment targets. Conditions on assertions plus qualifies links and the record envelope's defined uncertainties and qualifications can explicitly preserve an uncertain attachment in text without deciding it. A typed attachment mechanism is a possible enhancement, not an established missing requirement under this wording.

**Unresolved.** None under this wording. Note this is a structural representation audit, not proof of machine-resolvable or consumer-faithful propagation.

**Smallest proposed remedy.** None established under this wording.  ·  **Responsibility:** none

### KA-A07 — authoritative record ownership and references  ·  **explicit**

**Requirement (structural).** The template provides a canonical address field on each record, collections keyed by stable record id, and references that carry path, revision and snapshot.

**Design quotation.** Give the same attributed proposition one maintained canonical home. / Cross-references are not copies.

*Location:* METHOD.md §5 bullet 1; BOOK-v1.md §4 'Address and reference convention'

**Concrete template pointers (resolved).** `/record_envelope_template/canonical_address`, `/reference_template/path`, `/reference_template/revision`, `/reference_template/snapshot_id`, `/matter/work_products/artifacts/<artifact_id>/derived_from_refs`, `/matter/analyses/records/<analysis_id>/input_refs`

**Shorthand (not resolvable; context only).** every collection in the template is a JSON object keyed by a placeholder id rather than an array of records

**Excerpt.** 'canonical_address': '<path_to_this_record>' ; reference_template: { 'path': '<canonical_record_path>', 'revision': '<target_record_revision>', 'snapshot_id': '<target_book_snapshot_id>' }

**Reviewed label: explicit.** Explicit as structural provision for canonical addresses, keyed owned collections and revision-specific references. Corrected wording: this does not assert that uniqueness or deduplication is ENFORCED, nor that actual paraphrase duplication is absent.

**Unresolved.** None.

**Smallest proposed remedy.** None required.  ·  **Responsibility:** none

### KA-A08 — contribution and run provenance  ·  **explicit**

**Requirement (structural).** The template provides fields for raw-output and source handles, source locators, run, method and profile identity for generated content, and transformation lineage.

**Design quotation.** raw outputs + source references + execution identities / relevant run/method/profile identity for generated content, without inventing missing historic identities

*Location:* METHOD.md §1 architecture diagram; BOOK-v1.md §4 'Provenance' row

**Concrete template pointers (resolved).** `/record_envelope_template/provenance/raw_source_refs`, `/record_envelope_template/provenance/source_locators`, `/record_envelope_template/provenance/run_id`, `/record_envelope_template/provenance/method_version`, `/record_envelope_template/provenance/execution_profile`, `/record_envelope_template/provenance/transformation_notes`, `/matter/sources/skill_outputs/<raw_output_id>/skill`, `/matter/sources/skill_outputs/<raw_output_id>/run_id`, `/matter/sources/skill_outputs/<raw_output_id>/pass_role`, `/matter/sources/skill_outputs/<raw_output_id>/raw_output_handle`, `/matter/sources/skill_outputs/<raw_output_id>/sha256`, `/matter/sources/skill_outputs/<raw_output_id>/input_snapshot_refs`, `/matter/sources/skill_outputs/<raw_output_id>/previous_output_refs`, `/matter/analyses/second_passes/<second_pass_id>/skill_run_id`

**Excerpt.** envelope 'provenance': { 'raw_source_refs': [], 'source_locators': [], 'run_id': null, 'method_version': null, 'execution_profile': null, 'transformation_notes': '<how_this_record_was_derived>' } ; skill_outputs: { 'skill': ..., 'run_id': ..., 'pass_role': '<first_record_intrinsic_second_pass_or_revision>', 'raw_output_handle': ..., 'sha256': ... }

**Reviewed label: explicit.** NARROWED on review to provenance only. Representation of raw-output and source handles, source locators, run/method/profile identity and transformation lineage is explicit. The earlier six-way classification clause and the claim that every kind has its own separate collection are REMOVED: that classification belonged to A02/A03/A04, and the six kinds are not mutually exclusive storage homes - an extraction of a party assertion can have both properties.

**Unresolved.** None.

**Smallest proposed remedy.** None required.  ·  **Responsibility:** none

### KA-A09 — corrections and supersession  ·  **partial**

**Requirement (structural).** The template provides revision and supersession references and a place to record what a change was and why.

**Design quotation.** Corrections create new contribution versions. Supersession records identify precisely what changed and why. / Distinguish correction, new development, competing position and unresolved relationship before applying a change.

*Location:* METHOD.md §3 item 2; §4 final paragraph (the non-erasure clause is excluded from structural scoring)

**Concrete template pointers (resolved).** `/record_envelope_template/links/supersedes`, `/record_envelope_template/revision`, `/record_envelope_template/provenance/transformation_notes`, `/matter/sources/skill_outputs/<raw_output_id>/previous_output_refs`, `/matter/positions/party_positions/<position_id>/prior_position_refs`, `/matter/analyses/records/<analysis_id>/prior_analysis_refs`, `/matter/analyses/records/<analysis_id>/second_pass_refs`

**Excerpt.** envelope: 'revision': '<record_revision>', 'links': { ... 'supersedes': [] }, 'provenance': { 'transformation_notes': '<how_this_record_was_derived>' }

**Reviewed label: partial.** Partial. Revision, prior and supersedes references exist, but a defined change-specific record or reason, and the distinction between correction, new development, competing position and uncertain relationship, are not explicitly specified. transformation_notes helps but does not define the full change contract.

**Unresolved.** Do not assert that prior references enforce retention; that is a runtime obligation. An enum is one remedy, not the only one.

**Smallest proposed remedy.** Define a change-specific record or reason and the change-type distinction; a full enum is optional.  ·  **Responsibility:** template change

### KA-A10 — book revision, base and input identity  ·  **partial**

**Requirement (structural).** The template provides book and snapshot identity at instance level, and a revision-level pin of the input manifest or base combination a revision was built from.

**Design quotation.** Preserve actual book revisions and their input manifests. / Outputs must identify the pinned input/base combination

*Location:* METHOD.md §3 item 3; §6 'Outputs must identify...' (byte retention is excluded from structural scoring)

**Concrete template pointers (resolved).** `/instance/book_id`, `/instance/snapshot_id`, `/instance/matter_id`, `/instance/as_of`, `/reference_template/revision`, `/reference_template/snapshot_id`, `/matter/work_products/artifacts/<artifact_id>/input_snapshot_id`, `/matter/sources/skill_outputs/<raw_output_id>/input_snapshot_refs`

**Excerpt.** 'instance': { 'book_id': '<book_id>', 'snapshot_id': '<snapshot_id>', 'matter_id': '<matter_id>', 'as_of': null }

**Reviewed label: partial.** Partial for representation of a book revision's pinned input manifest and base relationship. Root identity and snapshot exist, but that revision-level contract is not specified.

**Unresolved.** Retention of actual revision bytes is an external storage obligation, not something this template proves.

**Smallest proposed remedy.** Specify the revision-level pinned input manifest or base relationship.  ·  **Responsibility:** template change for the revision record; byte retention is an external storage obligation

### KA-A11 — coverage and deferred units  ·  **partial**

**Requirement (structural).** The template provides coverage records for an assessed scope and gap records that distinguish states such as not supplied, not processed and unknown.

**Design quotation.** Contribution-to-record coverage map, including deferred, rejected and unprocessed units with reasons. / Distinguish absent, not supplied, not processed and unknown.

*Location:* METHOD.md §6 output contract; §5 final bullet

**Concrete template pointers (resolved).** `/coverage/default_state`, `/coverage/entries/<coverage_id>/collection_path`, `/coverage/entries/<coverage_id>/source_scope_refs`, `/coverage/entries/<coverage_id>/state`, `/coverage/entries/<coverage_id>/checked_by`, `/coverage/entries/<coverage_id>/checked_at`, `/coverage/entries/<coverage_id>/limitations`, `/matter/open_items/gaps/<gap_id>/expected_knowledge`, `/matter/open_items/gaps/<gap_id>/expected_address`, `/matter/open_items/gaps/<gap_id>/source_availability`, `/matter/open_items/gaps/<gap_id>/population_status`, `/matter/open_items/gaps/<gap_id>/consequence`

**Excerpt.** 'coverage': { 'default_state': 'not_populated', 'entries': { '<coverage_id>': { 'collection_path': '<collection_being_assessed>', 'source_scope_refs': [], 'state': 'not_populated', 'checked_by': null, 'checked_at': null, 'limitations': '<what_has_and_has_not_been_processed>' } } }

**Reviewed label: partial.** Partial. Per-collection coverage and gaps distinguish some states, but a per-contribution-unit disposition and target map with deferred, rejected and unprocessed reasons is not defined. CORRECTION to the earlier rationale: entries are keyed by coverage_id, not by collection_path; collection_path describes their declared scope.

**Unresolved.** A separate linked coverage artifact is a valid candidate remedy; it need not be embedded in every book.

**Smallest proposed remedy.** Provide a per-contribution-unit disposition and target map with deferred, rejected and unprocessed reasons; a separate linked coverage artifact is a valid candidate.  ·  **Responsibility:** template change

### KA-A12 — matter isolation  ·  **explicit**

**Requirement (structural).** The template declares a one-matter book identity, a matter scope on records, and external client links that are references rather than book containment.

**Design quotation.** Each matter has its own independent book. A client association or shared metadata never authorises cross-matter reads. No client-level book contains matter books.

*Location:* METHOD.md §2 'Matter boundary and input contract', first lines (effective isolation is excluded from structural scoring)

**Concrete template pointers (resolved).** `/scope`, `/instance/matter_id`, `/record_envelope_template/matter_id`, `/record_envelope_template/access/scope`, `/record_envelope_template/access/permitted_uses`, `/record_envelope_template/access/authorisation_reference`, `/matter/metadata/client_links/<client_link_id>/external_client_id`, `/matter/metadata/client_links/<client_link_id>/relationship_basis`

**Shorthand (not resolvable; context only).** there is no client-level book node anywhere in the template hierarchy

**Excerpt.** top level 'scope': 'one-matter-per-book' ; envelope 'access': { 'scope': 'this-matter-only', 'permitted_uses': [], 'authorisation_reference': null } ; client_links carry external_client_id and '<source_of_client_association_not_assumed_authority>'

**Reviewed label: explicit.** Explicit for declared one-matter book identity, record matter scope, external client links, and the absence of client-book containment. This is NOT proof of effective isolation; the template states that no access enforcement is supplied.

**Unresolved.** None. The label must not be read as executable isolation.

**Smallest proposed remedy.** None required for structure. Effective isolation is a runtime obligation.  ·  **Responsibility:** runtime responsibility (not a template gap)

## Proposed exact Jev instruction (revised)

```json
{
 "representation": {
  "type": "choice",
  "instructions": "You are auditing one design template against one requirement from a design method. SOURCE A is the complete template. SOURCE B is the complete definitions document. Decide only whether the named STRUCTURAL requirement is represented in the template AS SUPPLIED, using the answer vocabulary exactly as defined. Rule 1: judge structural representation in the supplied template only; this is a question about fields and references for named information, not a check that anything actually happens. Rule 2: do not infer runtime enforcement, database behaviour, access control, validation, population or semantic quality from the existence of a field. Rule 3: BOOK-v1 defines the intended meaning and ownership of template fields. Its aspiration that some capability should exist is not evidence that an absent structure exists. Rule 4: conversely, a defined generic mechanism or a prose-valued field counts as representation when it actually represents the named element; require neither an enum nor a typed edge unless the requirement itself calls for one. Rule 5: a placeholder value is not verified knowledge, and reference presence does not establish the truth or verification of what is referenced. Rule 6: a question about behaviour or quality that structural inspection cannot determine is not_assessable_from_template. Rule 7: mixed behavioural clauses are excluded from this structural assessment rather than counted as satisfied.",
  "criteria": {
   "explicit": "The inspected template supplies an explicit structural representation - fields or references - of every element the requirement names.",
   "partial": "The inspected template supplies an explicit structural representation of some but not all of the elements the requirement names.",
   "not_explicit": "The inspected template supplies no explicit structural representation of the requirement's elements.",
   "not_assessable_from_template": "The requirement is a question about behaviour or quality that structural inspection cannot determine."
  }
 }
}
```

## Predeclared conventions

- Majority tie: PREDECLARED: a three-way or two-way tie for the modal label resolves to 'partial'. Recorded per unit whether a tie occurred.
- Macro-F1: PREDECLARED: macro-F1 over the four defined labels. The two labels with zero reference support contribute zero and are reported as unassessed rather than folded in silently; macro-F1 over the two present labels (explicit, partial) is reported alongside.
- Absent classes: not_explicit and not_assessable_from_template have zero reference support. Their precision, recall and F1 are UNASSESSED, not zero-quality. No forced examples were created.
- Baseline: predeclared majority-label constant baseline computed from the reviewed reference distribution (6 explicit / 6 partial), using the same tie convention

## Pre-dispatch controls

- ids_are_class_neutral: True
- source_region_identical_across_requirements: True
- every_requirement_receives_full_template: True
- every_requirement_receives_full_definitions: True
- no_label_or_note_in_state: True
- vocabulary_block_present_exactly_once: True
- behavioural_clauses_stripped_from_requirement_wording: True
- every_stripped_clause_is_recorded_in_the_runtime_note: True
