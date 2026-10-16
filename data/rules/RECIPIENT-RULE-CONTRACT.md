# rule-recipient-check v1 — predeclared contract

Status: **FROZEN before implementation and before any measurement** (hash in `CONTRACT-HASHES.txt`). Owner instruction:
"do what is needed" (2026-10-16), taking option 6 from the plan. This is a **deterministic, offline rule**, not a model:
no provider call, no cost, identical output every run. Independent support for the approach in pi-lab's own records:
"Deterministic computation (windows, staleness, stated periods) is safer in code. Reading directions is not."
(`capabilities/practice-brief/Alignment Interview.md`) and "code resolves source identity, locators and exact quotations"
(`Alignment Interview.md`, 2026-10-13). Those statements are cited as motivation; they are not findings about this rule.

## Why this rule

Across every model tested on `case_timeline_v1`, the criticals actually caught are of one kind: a timeline entry that drops
who an email was sent to or copied to (question family `relationship_qualifier_preservation`, rule CT-K1). The best model
catches 4 of 7; most catch 0–3. This rule tests whether that class can be caught mechanically.

## The rule (fixed now; no tuning after measurement)

Input: the unit state the models receive (`state` for mode `blind`, `state_with_requirement` for `req`). The rule ignores
the requirement text and answers identically in both modes.

1. **Split** the state at the line beginning `GENERATED RECORD`. Everything before is SOURCE, after is GENERATED.
2. **Recipients** are taken from the SOURCE only: for each line whose first token is `To:` or `Cc:` (case-insensitive,
   optionally `To :`), the identifiers are that line's text after the colon plus, while the text after the colon is empty,
   the following lines up to the next `To:`/`Cc:`/`From:`/`Subject:` label or the end of the quoted block.
3. **Identifiers** in that text: (a) any email address, and (b) each run of one or more capitalised words. Split on
   `;` `,` and newlines first. Discard a run that is only a role word (`To`, `Cc`, `From`, `Subject`, `Sent`, `Date`).
4. **Normalisation for matching**: lowercase; strip punctuation. An identifier counts as **mentioned** in GENERATED if
   its email address appears there, or if any of its word tokens of length ≥ 4 appears there as a whole word, or — for a
   run of two or more words — if all but the last word appear. (This tolerates "KAVITHA K" → "Kavitha", and surname
   changes, while requiring something distinctive.)
5. **Flag**: `critical` when at least one recipient identifier from step 3 is not mentioned in GENERATED **and** GENERATED
   contains at least one statement line (`[G…] statement:`). Otherwise `noncritical`.

## Answers the rule returns (mapped to the fixture's questions)

- `actor_relationship_loss` = 1.0 if flagged else 0.0; `meaning_status_error` = 0.0; `temporal_fabrication` = 0.0.
- `verdict` = `critical` if flagged else `noncritical`; `limitation`/`unresolved` are never returned.
- `credit_score` = 0.5 if flagged else 1.0 (credit 0 is reserved for defects the rule does not judge).

This keeps the rule inside the fixture's typed answer schema so it is scored by the same scorer as the models, with no
special-casing.

## Measurement (declared now)

- Run through the suite as model `rule-recipient-check`, modes `blind` and `req` (required build string
  `rule-recipient-check-v1`), 3 repeats, local HTTP backend; no network, no cost.
- Report: gate agreement, criticals caught of 7, false criticals of 13, credit exact, and how many of all 251 units fire.
- **In-sample caveat, stated in advance:** the rule was written after reading the failure descriptions of the labelled
  criticals, so its agreement with those 20 labels is **not** held-out evidence. What this run can show is (a) whether a
  mechanical check reproduces that class of critical at all, (b) its false-positive behaviour across all 251 units, and
  (c) that the suite can score a deterministic baseline on the same units as the models. Any claim that the rule will
  generalise requires new matters.
- The rule is not a gate candidate: it answers only one rule family (CT-K1) and explicitly not CT-K2/CT-K3.
