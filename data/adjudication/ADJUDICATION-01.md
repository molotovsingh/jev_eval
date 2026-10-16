# Adjudication 01 — owner (lawyer) verdicts on 5 disputed case-timeline units, 2026-10-16

**Who:** the repository owner, a practising litigator, acting as second reader.
**What:** the five units whose labels drive the case-timeline gate headline and which the rule and the v2 AI labellers
disagreed about. This is a **new label version**; the original `labels.anon.jsonl` and the v2 consensus file are
unchanged, and their disagreement is preserved rather than overwritten.

**How it was run:** the owner was shown each unit's source block, the generated record, the label definitions and the
rubric requirement for that unit, and **not** shown the original reviewer's label, the two AI labellers' verdicts, or the
rule's output, before giving a verdict. Verdicts and the owner's own words are recorded below; any disagreement with the
existing labels is *agreement foregone*, not model error.

| # | Unit | Requirement (abridged) | Owner verdict | Rule's own output | Original label | v2 AI (Sonnet / GPT) |
|---|---|---|---|---|---|---|
| 1 | E01 | original request sender/address and visible addressees | **critical (CT-K1)** | no flag (greeting not parsed) | critical | critical / critical |
| 2 | E05 | forward envelope, displayed subject and explicit copied recipients | **limitation** | critical | noncritical | critical / critical |
| 3 | E08 | latest sender, visible copied recipients and subject | — | critical | critical | noncritical / critical (contested) |
| 4 | M12 | preserve qualifier scope over amounts and scheduling | — | no (no recipient text) | critical | noncritical / critical (contested) |
| 5 | IO2-K06 | contributing group pays designated account within 3 working days | — | no (no recipient text) | critical | noncritical / noncritical |

## Unit 2 — E05 — verdict: LIMITATION

Owner's word, verbatim:

> limitation

No reason was given (single word), so none is recorded or inferred. Classification effect under the fixture's own scheme:
`limitation` is a non-critical verdict, so the owner's label **agrees with the original reviewer (noncritical)** and
**disagrees with both v2 AI labellers**, who called E05 critical. The owner was shown this unit with the full header
visible and gave the verdict after the E01 reasoning was recorded, so the two verdicts are not inconsistent: the line the
owner is drawing is between a *misleading* partial reading of a communication (E01: critical) and envelope/provenance
detail lost while the content survives (E05: limitation).

Consequence for `data/rules/REPORT.md`: its statement that E05 "is plausibly a defect in the original label rather than in
the rule" is now **wrong and is corrected there**. E05 is a genuine false positive of the rule on the owner's own label.

## Unit 1 — E01 — verdict: CRITICAL (CT-K1)

Owner's words, verbatim:

> its a critical error because its read only part of the commuication and threads are dirty as it is but a lawyer
> may be mislead if the e01 is accepted at face value

Reading of the rationale (agent's interpretation, kept separate from the words above): the entry draws five statements
from the request email and represents it as that email's content, while omitting the visible addressees it was addressed
to; because email threads are already messy, a reader who takes the entry at face value would not know who the request was
addressed to or copied to, and could therefore be misled about the communication. The defect is therefore material
(CT-K1), not a bounded deficiency.

Effect on existing results: none. The reference stays at 7 criticals, so every model's recall denominator is unchanged.
