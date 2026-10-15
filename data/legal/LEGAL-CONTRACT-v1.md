# Frozen contract: public-text legal fidelity tests (v1)

**Frozen:** 2026-10-14 · **Status:** written before any fixture build or provider call.
**Scope:** Tier A items 1–3 of the candidate list (proposition support, modality, attribution).
**Not in scope:** client or matter data (AGENTS rule 10); items 4–7; Tier B–E items; any generative-model arm.

---

## 1. Objective

Test whether Jev's typed answers can detect three specific, planted fidelity failures in legal text:

- **T1 — proposition support** (`noul`): does a generated claim follow from its cited source passage?
- **T2 — modality** (`choice`): does a provision impose a mandatory, permissive or prohibitive duty?
- **T3 — attribution** (`choice`): which party performs the act a sentence describes?

Every metric measures **agreement with construction-derived labels**, not legal correctness. The test
says nothing about whether an error would change an outcome (see §4).

## 2. Corpus and provenance (public domain only)

| Source | Licence basis | Used for |
|---|---|---|
| US federal court opinions (CourtListener or govinfo) | Public domain, 17 U.S.C. §105 | T1, T3 |
| US Code sections (uscode.house.gov) | Public domain, US government work | T1, T2 |

- Sampling: seeded RNG (seed `20261014`) over a fixed candidate list captured before sampling. Record the
  list hash.
- Per source record: URL, retrieval date (ISO), sha256 of the raw text. Stored under `data/legal/sources/`.
- Pass-through only: no client, matter or privileged material enters this corpus.

## 3. Fixture design

### 3.1 Sizes (predeclared)

| Task | Clean controls | Planted items | Total items |
|---|---|---|---|
| T1 | 80 faithful paraphrases | 80 planted (27 misquote, 27 reversed holding, 26 dropped qualifier) | 160 |
| T2 | 0 (every item is a provision) | 120 provisions, label from modal class | 120 |
| T3 | 40 correct attributions | 40 swapped attributions | 80 |

Total 360 items. Clean controls exist so that a detector cannot pass by flagging anything that has been
edited.

### 3.2 Planting rules (AGENTS rule 3)

1. **Single plant per item.** Each planted item carries exactly one error type. This removes overlap between
   T1 and T3 (a swapped actor is labelled once, under T3, and T1 counts it as unsupported only under the
   attribution-error type).
2. **Length and style matched.** A planted claim must be within ±10% character length of its clean
   counterpart and must not add or remove capitalised terms, citations or legal boilerplate. Plants are
   mechanical edits to a copy of the clean claim.
3. **Mechanical diff check.** Each planted item is diffed against its clean counterpart. The diff must
   contain exactly the planted edit, and nothing else.
4. **Ambiguous plants are dropped, not relabelled.** If a second reader judges that a plant does not
   change meaning, or changes it in a way the source might still support, the item is removed from the set
   and logged in `data/legal/dropped.jsonl` with the reason.

### 3.3 Labels and boundary rules

**T1 — proposition support (binary: `supported` / `unsupported`)**

- `supported`: claim restates the passage's substance, including act, status and any qualifier. Paraphrase
  that keeps meaning is supported even if wording differs.
- `unsupported`: any of
  - *misquote*: a word substitution that changes the substance (e.g. "may" → "must");
  - *reversed holding*: the outcome or disposition is inverted (granted ↔ denied);
  - *dropped qualifier*: a condition ("unless", "only if", "provided that") is removed and the scope changes.
- Boundary: a dropped qualifier that does not change the scope is **not** a plant and is excluded.

**T2 — modality (choice: `mandatory` / `permissive` / `prohibitive`)**

- `mandatory`: "shall", "must", "is required to", "is entitled to" in an operative sentence.
- `permissive`: "may", "is authorised to", "is not required to".
- `prohibitive`: "shall not", "must not", "may not" (negated mandate or negated permission).
- **Precedence:** a negated permission ("may not") is `prohibitive`, not `permissive`. This rule is
  stated here because "may" and "may not" otherwise prescribe conflicting labels.
- Definitional and interpretive sentences (containing "means", "includes", "for purposes of") are
  **excluded**, because their modal verbs do not impose a duty.

**T3 — attribution (choice: `party_a` / `party_b` / `unclear`)**

- Source sentences are drawn from opinions where the actor is named in a fixed-pattern sentence
  ("[Party] moved…", "[Party] filed…"). The gold actor is the named subject.
- Correct attribution: claim names the source's actor. Swapped attribution: claim names the other party.
- `unclear`: sentences with no identifiable actor. Expected to be rare; reported as a count.

## 4. What is not measured (AGENTS rule 1 — four things kept distinct)

| Concept | Measured here? |
|---|---|
| Fidelity to supplied evidence | **Yes** — T1, T2, T3 |
| Unsupported generated assertion | Yes, only as the planted T1 type |
| Real-world falsity | **No** — the source text is taken as given |
| Legal criticality (would it change an outcome) | **No** — not in this contract |

Results must not be reported as "catches legally consequential errors."

## 5. Arms

- **Primary:** `typesafe/jev-1.13-20260917` via the existing `jev_client.py` path, pinned build.
- **Baselines** (AGENTS rule 4), all computed on identical items:
  - *Majority class* per task.
  - *Lexical:* T1 — token-overlap score between claim and source, threshold chosen on the dev split and
    reported on the test split. T2 — modal-keyword rule from §3.3. T3 — first-named party heuristic.
- No generative-model arm in this contract.

## 6. Split, repeats, budget

- **Split:** 50/50 dev/test, stratified by task and error type, grouped by source opinion or statute so
  the same passage never appears in both halves.
- **Repeats:** 3 per item (run-to-run noise is measured, as in `jev_eval`).
- **Calls:** 360 items × 3 = **1,080 calls**. Estimated cost ≈ $0.10 (not measured; see §8).
- **Hard cap:** $1.00.
- **Staging gate** (as in the ScaleDown contract §6): a 9-call pilot must show schema-valid output, a
  recorded returned build, and measured cost before the full run.

## 7. Metrics and direction

| Metric | Direction | Notes |
|---|---|---|
| T1 AUC on confidence / P(unsupported) | higher better | Threshold-free. Primary for T1 |
| T1 accuracy at predeclared threshold 0.5 | higher better | Reported with class balance |
| T2 / T3 accuracy | higher better | Reported with full confusion matrix |
| Per-class recall | higher better | Shows whether one class is carried by the others |
| Run-to-run flip rate | lower better | Per item, from 3 repeats |
| Cost per call, p50 latency | lower better | Measured from receipts |

**Unit of analysis:** the item, with its repeats averaged. Bootstrap intervals over items (10,000
resamples, seed `20261014`). Repeats are never treated as independent samples (AGENTS rule 5).

**Tie rule for item-level predictions:** if the repeats split evenly between two classes, the item is scored
as incorrect. Ties are counted and reported, never resolved by ordering.

## 8. Costs and provenance

- Record per call: requested slug, returned build, attempts, usage tokens, `usage.cost`, latency.
- Cost is **measured**, not estimated from list price (the ScaleDown result showed why).
- Receipts under `data/legal/receipts/<task>/`. Raw text stays in `data/legal/sources/`, which is public
  and may be committed.

## 9. Reporting rules

- Every report states: this is **agreement with construction-derived labels**, not accuracy.
- Each finding carries three separate statements: observed result, plausible explanation, and the evidence
  that would distinguish them.
- A run that fails (schema, budget or provider) is reported as failed, with what it does and does not show.

## 10. Gates before any provider call

1. **Second reader** reviews the planting rules (§3.2), the boundary rules (§3.3) and a 20-item sample of
   the fixture. Without this, the run is declared exploratory and no substantive claim is made (AGENTS
   rule 2). **Owner action required.**
2. Dropped-item log reviewed; drop rate reported before dispatch.
3. Owner approval of the call budget.
4. Staging gate (§6) passed.

## 11. Known risks

| Risk | Mitigation |
|---|---|
| Planted errors are easier to detect than real errors | Clean controls and length/style matching (§3.1, §3.2); report planted-error realism as a limit |
| T2 baseline is strong (modal keywords) | Reported as a baseline. Jev must beat it, not a majority class |
| Dev/test leakage through shared passages | Grouped split (§6) |
| Opinion text is long; Jev's ~33k-token ceiling | Items are single passages, well under the ceiling; the item builder enforces a length check |
| A plant changes meaning in an unexpected way | Second reader and dropped-item log (§3.2 rule 4) |

## 12. Open decisions for the owner

1. Approve the corpus (US federal opinions and US Code sections).
2. Name the second reader (§10.1).
3. Approve the $1.00 cap and the 1,080-call budget.
