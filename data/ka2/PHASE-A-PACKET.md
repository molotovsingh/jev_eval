# Phase A review packet — KA Maker design-to-template gap audit

**Sources pinned and verified:** METHOD 403d904fd98f, BOOK a85c05f33b09, TEMPLATE e3709ec42233

**Status: Phase A only. No provider call has been made and none will be until the reviewer
releases Phase B.** These labels are the AUTHOR's proposals for review, not accepted gold.
No label below means executable enforcement, populated content or semantic quality.

## Label definitions (non-overlapping)

- **explicit** — The inspected template supplies an explicit structural representation of every element the requirement names.
- **partial** — The inspected template supplies an explicit structural representation of some but not all of the elements the requirement names.
- **not_explicit** — The inspected template supplies no explicit structural representation of the requirement's elements.
- **not_assessable_from_template** — The requirement is not a question about structural representation that a template can answer.

## Proposed labels

| ID | Area | Proposed |
|---|---|---|
| KA-A01 | competing claims, denials and alternative arguments | **partial** |
| KA-A02 | assertion versus finding; characterisation of a position | **partial** |
| KA-A03 | assertion versus finding | **explicit** |
| KA-A04 | attribution and capacity | **explicit** |
| KA-A05 | supporting and contrary evidence | **partial** |
| KA-A06 | qualifications and ambiguous attachment | **partial** |
| KA-A07 | authoritative record ownership and references | **explicit** |
| KA-A08 | contribution and run provenance | **explicit** |
| KA-A09 | corrections and supersession | **partial** |
| KA-A10 | book revision, base and input identity | **partial** |
| KA-A11 | coverage and deferred units | **partial** |
| KA-A12 | matter isolation | **explicit** |

Distribution: explicit 5, partial 7, not_explicit 0, not_assessable_from_template 0. Not balanced artificially: the commission permits combination or splitting to reach twelve and forbids forcing class balance. Zero `not_explicit` follows from the template's density plus the rule that a defined generic mechanism counts as representation. **The reviewer should challenge this if the template does not in fact supply the generic mechanism claimed.**

## Evidence-linked gap list (proposals for owner consideration, not authorised changes)

| ID | Proposed | Missing or ambiguous structure | Smallest proposed remedy | Template or runtime |
|---|---|---|---|---|
| KA-A01 | **partial** | competing claims, denials and alternative arguments | Add one explicit disputed-issue record carrying the canonical identity, referenced by its positions; or state that open_items/conflicts is that identity. | template change |
| KA-A02 | **partial** | assertion versus finding; characterisation of a position | Add an enumerated characterisation field on positions (allegation, denial, admission, alternative argument, finding) and a representation for 'silence is not an admission' that carries its check scope rather than relying on absence. | template change |
| KA-A03 | **explicit** | assertion versus finding | None required for structure. Consider whether 'evidenced status' should be a stated field rather than inferred from reference arrays. | template change (optional) |
| KA-A04 | **explicit** | attribution and capacity | None required. | none |
| KA-A05 | **partial** | supporting and contrary evidence | Make link entries objects carrying the proposition supported and a basis, and extend unassessed-support representation below authority level. | template change |
| KA-A06 | **partial** | qualifications and ambiguous attachment | Add an explicit unresolved-attachment representation (a typed candidate or unresolved qualifying link) instead of relying on the generic uncertainties array. | template change |
| KA-A07 | **explicit** | authoritative record ownership and references | None required. | none |
| KA-A08 | **explicit** | contribution and run provenance | None required. | none |
| KA-A09 | **partial** | corrections and supersession | Add a supersession record naming what changed and why, and an enumerated change type (correction, new development, competing position, unresolved relationship). | template change |
| KA-A10 | **partial** | book revision, base and input identity | Add a book-revision record carrying its input manifest and an explicit base_revision. | template change for the revision record; the pinned base at invocation time is a separate runtime responsibility |
| KA-A11 | **partial** | coverage and deferred units | Add coverage entries keyed by contribution unit with a disposition (processed, deferred, rejected, unprocessed) and a reason, alongside the existing per-collection coverage. | template change |
| KA-A12 | **explicit** | matter isolation | None required for structure. Enforcement, retention and permitted-use checking remain runtime obligations that this template explicitly does not supply. | runtime responsibility (not a template gap) |

## Requirements, evidence and proposed labels

### KA-A01 — competing claims, denials and alternative arguments

**Requirement.** A disputed issue has one canonical identity that can carry multiple incompatible positions, each of which is retained.

**Design quotation.** A disputed issue has one canonical identity; it can have multiple incompatible positions. Each position retains:

*Location:* METHOD.md §4 'SSOT of competing legal claims', first line

**Template pointers.** `/positions/party_positions/{position_id}`, `/positions/party_positions/{position_id}/opposing_position_refs`, `/positions/party_positions/{position_id}/prior_position_refs`, `/record/assertions/{assertion_id}`, `/open_items/conflicts/{conflict_id}/affected_record_refs`

**Excerpt.** '<position_id>': { ... 'opposing_position_refs': [], 'prior_position_refs': [] } ; '<conflict_id>': { 'affected_record_refs': [], 'description': '<competing_accounts_or_candidate_inconsistency>', 'check_scope': '<records_and_versions_actually_checked>', 'finding_status': 'not_assessed' }

**Proposed label: partial.** Multiple incompatible positions are explicitly representable and cross-linked (a keyed map of positions with opposing_position_refs and prior_position_refs), so the multiplicity element is explicit. What is absent is an explicit home for the canonical identity OF THE DISPUTED ISSUE: no issue or disputed-proposition record exists that positions attach to as one identity.

**Unresolved.** open_items.conflicts is the nearest candidate home and BOOK-v1 §7 places conflict findings there 'for v1's proposed test only'. If conflicts is intended as the canonical disputed-issue identity then this becomes explicit; its field set (description, comparison_basis, check_scope, finding_status) reads as a check RESULT rather than an issue identity. Left unresolved for the reviewer.

**Smallest proposed remedy.** Add one explicit disputed-issue record carrying the canonical identity, referenced by its positions; or state that open_items/conflicts is that identity.

**Responsibility.** template change

### KA-A02 — assertion versus finding; characterisation of a position

**Requirement.** Each retained position records whether it is an allegation, denial, admission, alternative argument, generated hypothesis or finding, and silence is not treated as an admission.

**Design quotation.** Whether it is an allegation, denial, admission, alternative argument, generated hypothesis or finding. Silence is not an admission; lack of a denial in selected sources is not proof none exists.

*Location:* METHOD.md §4, bullet 2 of 'Each position retains:'

**Template pointers.** `/positions/party_positions/{position_id}/position`, `/record_envelope_template/kind`, `/record_envelope_template/state/evidential_status`, `/positions/party_positions/{position_id}/assertion_refs`, `/proceedings/orders/{order_id}/finding_assertion_refs`, `/analyses/records/{analysis_id}`

**Excerpt.** 'position': '<attributed_party_position_not_generated_advice>' ; envelope 'kind': '<record_kind>' and 'evidential_status': 'not_assessed' ; order 'finding_assertion_refs': []

**Proposed label: partial.** Separate homes exist for three of the six categories: a party position (positions.party_positions), a generated hypothesis (analyses.records), and a court finding (proceedings.orders.finding_assertion_refs). Within party positions, allegation, denial, admission and alternative argument share one free-text 'position' field with no enumerated taxonomy. 'Silence is not an admission' has no structural representation.

**Unresolved.** A generic envelope 'kind' could carry the values without an enumerated field, and the task definition says a missing dedicated field does not by itself prove absence if a defined generic mechanism represents it. Judged partial rather than not_explicit on that basis; the reviewer may prefer not_explicit if the taxonomy itself is the requirement.

**Smallest proposed remedy.** Add an enumerated characterisation field on positions (allegation, denial, admission, alternative argument, finding) and a representation for 'silence is not an admission' that carries its check scope rather than relying on absence.

**Responsibility.** template change

### KA-A03 — assertion versus finding

**Requirement.** A court's finding is structurally distinguishable from a party assertion and from a skill's assessment, and carries its scope, proceeding and evidenced status.

**Design quotation.** A court's finding is distinguishable from a party assertion and a skill's assessment; record its scope, proceeding and evidenced status.

*Location:* METHOD.md §4, paragraph after the position bullets

**Template pointers.** `/proceedings/orders/{order_id}/finding_assertion_refs`, `/proceedings/orders/{order_id}/proceeding_refs`, `/proceedings/orders/{order_id}/operative_directions`, `/proceedings/orders/{order_id}/status_basis_refs`, `/record/assertions`, `/analyses/records/{analysis_id}`

**Excerpt.** order: { 'proceeding_refs': [], 'operative_directions': '<source_faithful_directions_and_conditions>', 'finding_assertion_refs': [], 'operation_status': '<stay_modification_or_status_unknown>', 'status_basis_refs': [] }

**Proposed label: explicit.** Three separate homes exist (orders, assertions, analyses), so the distinction is structural rather than a field value. Scope and proceeding are carried by proceeding_refs and operative_directions; evidenced status by finding_assertion_refs and status_basis_refs.

**Unresolved.** No field labels a finding as 'evidenced'; evidence is represented by reference arrays. Whether reference presence satisfies 'evidenced status' is a definitional point for the reviewer.

**Smallest proposed remedy.** None required for structure. Consider whether 'evidenced status' should be a stated field rather than inferred from reference arrays.

**Responsibility.** template change (optional)

### KA-A04 — attribution and capacity

**Requirement.** Each position and record records who advances it, in what capacity and procedural context, with unknown capacity remaining explicit rather than filled.

**Design quotation.** Who advances it, in what capacity and procedural context; unknown capacity stays unknown.

*Location:* METHOD.md §4, bullet 1 of 'Each position retains:'

**Template pointers.** `/record_envelope_template/attribution/asserted_by`, `/record_envelope_template/attribution/recorded_by`, `/participants/roles/{role_id}/role`, `/participants/roles/{role_id}/capacity_limitations`, `/participants/roles/{role_id}/proceeding_refs`, `/participants/entities/{entity_id}/identity_uncertainty`, `/positions/party_positions/{position_id}/procedural_stage`

**Excerpt.** 'attribution': { 'asserted_by': '<speaker_or_author_reference_or_unknown>', 'recorded_by': '<extractor_or_skill_reference_or_unknown>' } ; role: { 'role': '<role_in_this_matter_or_proceeding>', 'capacity_limitations': '<asserted_versus_established_capacity>' }

**Proposed label: explicit.** Attribution is explicit and separates the asserting party from the recording party. Capacity has a dedicated home with a dedicated limitations field, procedural context has both procedural_stage and proceeding_refs, and unknown capacity is representable through capacity_limitations and identity_uncertainty.

**Unresolved.** None identified.

**Smallest proposed remedy.** None required.

**Responsibility.** none

### KA-A05 — supporting and contrary evidence

**Requirement.** Each position records supporting and contrary evidence or authorities, the actual proposition each supports, and any support relationship that has not been assessed.

**Design quotation.** Supporting and contrary evidence or authorities, with the actual proposition each supports and any unassessed support relationship.

*Location:* METHOD.md §4, bullet 4 of 'Each position retains:'

**Template pointers.** `/record_envelope_template/links/supports`, `/record_envelope_template/links/opposes`, `/record_envelope_template/links/qualifies`, `/record/assertions/{assertion_id}/conflict_refs`, `/authorities/propositions/{legal_proposition_id}/support_assessment`, `/authorities/propositions/{legal_proposition_id}/contrary_authority_refs`

**Excerpt.** envelope 'links': { 'supports': [], 'opposes': [], 'qualifies': [], 'derived_from': [], 'supersedes': [] } ; proposition: { 'support_assessment': 'not_assessed', 'contrary_authority_refs': [] }

**Proposed label: partial.** Supporting and contrary links exist as typed arrays, and an unassessed support relationship has an explicit value on legal propositions (support_assessment: 'not_assessed'). What is missing is per-link basis: the link arrays are bare reference arrays, whereas BOOK-v1 §4 requires links 'with basis for the relationship'. support_assessment exists only on authorities.propositions, not at assertion level, so 'unassessed support' is representable for legal propositions only.

**Unresolved.** Whether the envelope's typed link arrays are intended to carry a basis sub-field later, or whether BOOK-v1's 'with basis' is satisfied by the link type alone.

**Smallest proposed remedy.** Make link entries objects carrying the proposition supported and a basis, and extend unassessed-support representation below authority level.

**Responsibility.** template change

### KA-A06 — qualifications and ambiguous attachment

**Requirement.** Material qualifications are attached to the assertions they constrain so the relationship is available to the consumer, and uncertainty about a qualification's attachment is preserved rather than silently resolved.

**Design quotation.** Keep material qualifications attached to the assertions they constrain. A distant caution entry alone is insufficient; the relationship must be available to the consumer. / Preserve uncertainty about a qualification's attachment rather than silently choosing one interpretation.

*Location:* METHOD.md §5, bullets 5 and 6 (combined)

**Template pointers.** `/record/assertions/{assertion_id}/conditions`, `/record_envelope_template/links/qualifies`, `/record_envelope_template/state/qualifications`, `/record_envelope_template/state/uncertainties`, `/positions/party_positions/{position_id}/qualifications`, `/open_items/clarifications`

**Excerpt.** assertion: { 'proposition': '<complete_attributed_proposition_including_material_conditions>', 'conditions': '<all_material_conditions>' } ; envelope 'state': { 'qualifications': [], 'uncertainties': [] }

**Proposed label: partial.** Attachment is explicit: conditions live on the assertion itself, and a typed 'qualifies' link exists, so a distant caution is not the only mechanism. Preserved AMBIGUITY about attachment has no typed representation: links.qualifies is a definite link, and the only generic homes are untyped state.uncertainties and open_items.clarifications.

**Unresolved.** TWO METHOD bullets are combined into one requirement because the area list names them together. Split apart, attachment alone would read explicit and preserved ambiguity partial. Whether an unresolved-attachment link type is required, or untyped uncertainties suffice, is for the reviewer.

**Smallest proposed remedy.** Add an explicit unresolved-attachment representation (a typed candidate or unresolved qualifying link) instead of relying on the generic uncertainties array.

**Responsibility.** template change

### KA-A07 — authoritative record ownership and references

**Requirement.** One attributed proposition has one maintained canonical home, other chapters link to it rather than maintaining paraphrases, and references are not copies.

**Design quotation.** Give the same attributed proposition one maintained canonical home. / Repeated references to a claim are not new claims. Other chapters link to its canonical record rather than independently maintain paraphrases. / Cross-references are not copies.

*Location:* METHOD.md §5 bullets 1-2; BOOK-v1.md §4 'Address and reference convention'

**Template pointers.** `/record_envelope_template/canonical_address`, `/reference_template`, `/record_envelope_template/links/derived_from`, `/work_products/artifacts/{artifact_id}/derived_from_refs`, `(structural) every collection is a map keyed by stable record id, not an array of records`

**Excerpt.** 'canonical_address': '<path_to_this_record>' ; reference_template: { 'path': '<canonical_record_path>', 'revision': '<target_record_revision>', 'snapshot_id': '<target_book_snapshot_id>' }

**Proposed label: explicit.** A canonical_address field is required on every record envelope, all collections are keyed by stable record id rather than array position, and cross-chapter references use a reference_template carrying path, revision and snapshot. That combination represents one home plus referencing without copying.

**Unresolved.** None identified.

**Smallest proposed remedy.** None required.

**Responsibility.** none

### KA-A08 — contribution and run provenance

**Requirement.** Contributions retain raw output, source references and execution identity, generated content carries run/method/profile identity, and source extraction, party assertion, user report, model inference, reviewer finding and procedural determination remain structurally distinguishable.

**Design quotation.** Keep source extraction, party assertion, user report, model inference, reviewer finding and procedural determination distinguishable. / raw outputs + source references + execution identities / relevant run/method/profile identity for generated content, without inventing missing historic identities

*Location:* METHOD.md §3 item 4; §1 architecture diagram; BOOK-v1.md §4 'Provenance' row

**Template pointers.** `/record_envelope_template/provenance`, `/sources/skill_outputs/{raw_output_id}`, `/sources/user_inputs/{user_input_id}`, `/sources/source_materials/{source_id}`, `/record/assertions`, `/analyses/records/{analysis_id}`, `/analyses/second_passes/{second_pass_id}`, `/proceedings/orders/{order_id}`

**Excerpt.** envelope 'provenance': { 'raw_source_refs': [], 'source_locators': [], 'run_id': null, 'method_version': null, 'execution_profile': null, 'transformation_notes': '<how_this_record_was_derived>' } ; skill_outputs: { 'skill': ..., 'run_id': ..., 'pass_role': '<first_record_intrinsic_second_pass_or_revision>', 'raw_output_handle': ..., 'sha256': ... }

**Proposed label: explicit.** All six kinds named by the requirement have their own collection: source_materials, assertions (party assertion), user_inputs, analyses.records, second_passes.findings and orders. Execution identity is explicit through run_id, method_version and execution_profile, with raw_output_handle and sha256 on retained outputs.

**Unresolved.** No field represents 'inventing missing historic identities' as a prohibition; that is a method rule, not a structure. Not counted against the requirement.

**Smallest proposed remedy.** None required.

**Responsibility.** none

### KA-A09 — corrections and supersession

**Requirement.** A correction creates a new version, a supersession record identifies precisely what changed and why, the previous version and its review are not erased, and correction, new development, competing position and unresolved relationship are distinguished before a change is applied.

**Design quotation.** Corrections create new contribution versions. Supersession records identify precisely what changed and why; do not erase the previous version or its review. / Distinguish correction, new development, competing position and unresolved relationship before applying a change.

*Location:* METHOD.md §3 item 2; §4 final paragraph

**Template pointers.** `/record_envelope_template/links/supersedes`, `/record_envelope_template/revision`, `/sources/skill_outputs/{raw_output_id}/previous_output_refs`, `/positions/party_positions/{position_id}/prior_position_refs`, `/analyses/records/{analysis_id}/prior_analysis_refs`

**Excerpt.** envelope 'links': { ... 'supersedes': [] }, 'revision': '<record_revision>' ; assertions/positions/analyses each carry a prior_* or previous_* reference array

**Proposed label: partial.** Versioning and non-erasure are explicit: every record carries a revision, a supersedes link exists, and prior_* arrays preserve earlier versions. What is absent is a supersession record that states what changed and why, and any enumerated distinction between correction, new development, competing position and unresolved relationship.

**Unresolved.** transformation_notes sits on the record envelope and could carry 'why', but it describes how the record was derived rather than what a supersession changed. Whether that is sufficient is for the reviewer.

**Smallest proposed remedy.** Add a supersession record naming what changed and why, and an enumerated change type (correction, new development, competing position, unresolved relationship).

**Responsibility.** template change

### KA-A10 — book revision, base and input identity

**Requirement.** Actual book revisions and their input manifests are preserved, and outputs identify the pinned input/base combination.

**Design quotation.** Preserve actual book revisions and their input manifests. Model re-execution is not a byte-reproducible reconstruction guarantee. / Outputs must identify the pinned input/base combination

*Location:* METHOD.md §3 item 3; §6 'Outputs must identify...'

**Template pointers.** `/instance/{book_id,snapshot_id,matter_id,as_of}`, `/reference_template/{path,revision,snapshot_id}`, `/work_products/artifacts/{artifact_id}/input_snapshot_id`, `/sources/skill_outputs/{raw_output_id}/input_snapshot_refs`

**Excerpt.** 'instance': { 'book_id': '<book_id>', 'snapshot_id': '<snapshot_id>', 'matter_id': '<matter_id>', 'as_of': null }

**Proposed label: partial.** Book and snapshot identity are explicit at instance level, references pin path/revision/snapshot, and generated products record input_snapshot_id or input_snapshot_refs. There is no book-revision record and no per-revision input manifest, and no base_revision field, so 'its input manifests' has no structural home.

**Unresolved.** METHOD §2 requires a pinned base revision as an invocation input. That is a runtime input rather than a template structure, so it is not counted here; the reviewer may treat the invocation contract as a separate requirement.

**Smallest proposed remedy.** Add a book-revision record carrying its input manifest and an explicit base_revision.

**Responsibility.** template change for the revision record; the pinned base at invocation time is a separate runtime responsibility

### KA-A11 — coverage and deferred units

**Requirement.** A contribution-to-record coverage map accounts for deferred, rejected and unprocessed units with reasons, and coverage is scoped to the declared input scope with absent, not supplied, not processed and unknown distinguished.

**Design quotation.** Contribution-to-record coverage map, including deferred, rejected and unprocessed units with reasons. / Completeness means coverage of the declared input scope, not proof of whole-matter completeness. Distinguish absent, not supplied, not processed and unknown.

*Location:* METHOD.md §6 output contract; §5 final bullet

**Template pointers.** `/coverage/{default_state,entries}`, `/coverage/entries/{coverage_id}/{collection_path,source_scope_refs,state,checked_by,checked_at,limitations}`, `/open_items/gaps/{gap_id}/{expected_knowledge,expected_address,source_availability,population_status,consequence}`

**Excerpt.** 'coverage': { 'default_state': 'not_populated', 'entries': { '<coverage_id>': { 'collection_path': '<collection_being_assessed>', 'source_scope_refs': [], 'state': 'not_populated', 'limitations': '<what_has_and_has_not_been_processed>' } } }

**Proposed label: partial.** A coverage block exists and is per collection with a state, a limitations field and checked_by/checked_at, and gaps carry source_availability and population_status. What is absent is a contribution-to-record map: coverage is keyed by collection path, not by contribution unit, so a per-unit deferred, rejected or unprocessed reason has no structural home.

**Unresolved.** Whether per-collection coverage with a free-text limitations field is accepted as the map, or a per-contribution map is required.

**Smallest proposed remedy.** Add coverage entries keyed by contribution unit with a disposition (processed, deferred, rejected, unprocessed) and a reason, alongside the existing per-collection coverage.

**Responsibility.** template change

### KA-A12 — matter isolation

**Requirement.** Each matter has its own book, client association or shared metadata does not authorise cross-matter reads, and no client-level book contains matter books.

**Design quotation.** Each matter has its own independent book. A client association or shared metadata never authorises cross-matter reads. No client-level book contains matter books.

*Location:* METHOD.md §2 'Matter boundary and input contract', first lines

**Template pointers.** `/scope`, `/instance/matter_id`, `/record_envelope_template/matter_id`, `/record_envelope_template/access/{scope,permitted_uses,authorisation_reference}`, `/matter/metadata/client_links/{client_link_id}/{external_client_id,relationship_basis}`, `/template_instructions`

**Excerpt.** top level 'scope': 'one-matter-per-book' ; envelope 'access': { 'scope': 'this-matter-only', 'permitted_uses': [], 'authorisation_reference': null } ; client_links carry external_client_id and a relationship_basis placeholder '<source_of_client_association_not_assumed_authority>'

**Proposed label: explicit.** Isolation is structural rather than asserted: the template is declared one-matter-per-book, every instance and record carries a matter_id, the envelope default access scope is this-matter-only, and client linkage exists as an external reference with no client-level book node anywhere in the hierarchy.

**Unresolved.** This is structural representation only and says nothing about enforcement; the template itself states no access enforcement is supplied. The label must not be read as executable isolation.

**Smallest proposed remedy.** None required for structure. Enforcement, retention and permitted-use checking remain runtime obligations that this template explicitly does not supply.

**Responsibility.** runtime responsibility (not a template gap)

## Frozen dispatch design (not executed)

- 12 requirements x 3 repeats = 36 requests, cap 36, one question each.
- requested slug `typesafe/jev-1.13`, required returned build `typesafe/jev-1.13-20260917`.
- retries 0, max attempts per request 1, no fallback, no substitution, no smoke or repair call.
- Context supplied to every request: the COMPLETE template, the COMPLETE definitions document, and the single requirement. Nothing is cherry-picked and nothing is truncated.
- Not supplied: expected label, author rationale, reviewer rationale, prior findings, or any id encoding a class.

## Proposed exact Jev instruction (for review)

```json
{
 "representation": {
  "type": "choice",
  "instructions": "You are auditing one design template against one requirement from a design method. SOURCE A is the complete template. SOURCE B is the complete definitions document. Decide only whether the named structural requirement is represented in the template AS SUPPLIED, using the answer vocabulary exactly as defined. Rule 1: judge structural representation in the supplied template only. Rule 2: do not infer runtime enforcement, database behaviour, access control, validation or semantic quality from the existence of a field. Rule 3: a generic metadata envelope is not automatically a complete solution. Rule 4: a placeholder value is not verified knowledge. Rule 5: a missing dedicated field does not by itself prove absence if a defined generic mechanism in the template represents it. Rule 6: a structurally different question that a template cannot answer is not_assessable_from_template.",
  "criteria": {
   "explicit": "The inspected template supplies an explicit structural representation of every element the requirement names.",
   "partial": "The inspected template supplies an explicit structural representation of some but not all of the elements the requirement names.",
   "not_explicit": "The inspected template supplies no explicit structural representation of the requirement's elements.",
   "not_assessable_from_template": "The requirement is not a question about structural representation that a template can answer."
  }
 }
}
```

## Predeclared disposition

- Promising signal requires majority agreement on at least 10 of 12 requirements; no majority false-explicit judgement against a reviewed partial, not_explicit or not_assessable requirement.
- diagnostic aid only; predeclared for this tiny task and not general qualification.
- Prohibited: tuning instructions or references after observing Jev; treating post-run reference challenges as anything other than separate versioned findings.

## Pre-dispatch controls (all passing, offline)

- ids_are_class_neutral: True
- source_region_identical_across_requirements: True
- distinctive_answer_tokens_absent_from_source_region: True
- every_requirement_receives_full_template: True
- every_requirement_receives_full_definitions: True
- no_label_or_rationale_in_state: True
- vocabulary_block_present_exactly_once: True

Source-sufficiency: The three pinned files are sufficient for a question about what the TEMPLATE explicitly represents. They are not sufficient for questions about runtime behaviour, enforcement, populated content or semantic quality, and no such question is asked.

Boundary: Only these files enter the study. No populated book, private source or output, old matter dataset, session log, credential, calibration packet or newly fetched source. Placeholder examples are not matter facts. Private artifacts were not scanned.
