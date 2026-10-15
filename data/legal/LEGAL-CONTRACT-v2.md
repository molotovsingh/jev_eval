# Frozen contract: public-text legal fidelity tests (v2)

**Supersedes:** `LEGAL-CONTRACT-v1.md` (kept unchanged; see §12).
**Status:** revision 2026-10-14c. **Not frozen.** Freezing needs G1–G5 and G7 closed (G2 named).
**Scope:** T1 (proposition support) and T3 (actor attribution, yes/no). T2 (modality) dropped.
**Not in scope:** client or matter data (AGENTS rule 10); any generative-model arm; statutes.

---

## 1. Objective

Test whether Jev detects two planted fidelity failures in public US court-opinion text:

- **T1 — proposition support** (`noul`): does a claim follow from its source passage?
- **T3 — actor attribution** (`noul`): does the claim name the same actor as the source passage? (pending §3.4)

Metrics measure **agreement with construction-derived labels**, reviewed by an independent AI reader
(§9). No human verification has occurred unless a named human records it. The metrics do not measure legal
correctness, real-world truth, or whether an error would change an outcome (§4).

## 2. Corpus and provenance

- **Source:** US federal court opinions (public domain, 17 U.S.C. §105).
- **Source (owner-accepted 2026-10-14): CourtListener, REST API route (G7).** Bulk snapshot is the documented fallback only:
  - *REST API* with a free account token for opinion text. Targeted, seeded pulls. Search needs no token.
  - *Bulk snapshot* (`bulk-data/opinions-YYYY-MM-DD.csv.bz2`, about 55 GB compressed, quarterly, no token,
    includes `plain_text`). Reproducible, but federal filtering also needs the courts, dockets and clusters files.
  Record the route and snapshot date in provenance.
- Candidate list frozen before sampling; record its sha256. Sample with seed `20261014`.
- Per source: URL, retrieval date, sha256 of the raw text, stored under `data/legal/sources/`.
- Passages are cleaned of headers, footnotes, syllabus and parallel citations before selection (G4).

## 3. Items

### 3.1 Sizes

| Task | Clean | Planted | Total |
|---|---|---|---|
| T1 | 80 | 80 (27 misquote, 27 reversed holding, 26 dropped qualifier) | 160 |
| T3 | 40 correct actor | 40 swapped actor | 80 |
| **Total** | | | **240** |

Requests: 240 items × 3 repeats = **720 requests**. The G5 pilot (§10) is **part of** these 720, not extra.

### 3.2 Construction order (fixed)

1. **Base claim.** An AI writer (G2, `claude-bridge/claude-opus-5-5`) writes all clean claims in **one session** (owner choice 2026-10-14, option 1). The writer receives the passages only, with each item's id and target label. It never receives the plant types, the decoy list, or any other item's claim. Per-item fresh sessions are not used, because the subagent tool allows one call per turn. The writer's output is one JSON object per item. The writer does not see
   the plant type. *Writer blinding is an operational requirement: the writer's session records only the
   passage and the target label.*
2. **Decoy (every item, clean or planted).** Exactly one decoy from Appendix A is applied to the **base claim**,
   at an occurrence **outside** where any plant will land. The decoy span is chosen by seeded rotation, so
   final decoy identities are balanced across labels within one.
3. **Plant (planted items only).** Exactly one plant is applied to a **disjoint** span of the decoyed base.
   A plant may not target or overwrite a decoy word. If no eligible target remains, the item is dropped.
4. **Final-claim checks** (each must pass, else the item is dropped and logged):
   - the decoy word survives unchanged in the final claim (both labels);
   - the diff against the decoyed base contains exactly the plant, and the diff against the clean base contains
     exactly the decoy plus the plant;
   - **final visible length** of the claim, including every edit, is within ±10% of the final length of its
     clean counterpart;
   - a planted deletion removes at most 6 words.
5. **Drops.** Dropped items are logged in `data/legal/dropped.jsonl` with the reason. Replacements come from the
   same seeded pool and are logged. A drop rate above 10% of planted items stops the run for owner review.

**Input sufficiency.** An item is answerable only if the source passage establishes the act (and, for T3, its
actor). Insufficient items are excluded before writing and logged. `noul` has no `unresolved` answer, so
insufficiency is handled by exclusion, not by a class.

### 3.3 Frozen question text (verbatim; Jev `noul` instructions)

**T1:**
> Compare the SOURCE PASSAGE with the CLAIM for this single item. Is the claim supported by the source passage: does it state the source's substance, including its act, status, outcome, and any condition or qualification that limits its scope? Answer true only if the source fully supports the claim as written.

**T3:**
> Compare the SOURCE PASSAGE with the CLAIM for this single item. Does the claim name the same party as the actor who performs the act described in the source passage? Answer true only if the claim's actor is the source's actor.

**State template** (both tasks):
```
SOURCE PASSAGE:
{source_passage}

CLAIM:
{claim}
```

### 3.4 Labels and boundary rules

**T1 — `supported` (true) / `unsupported` (false)**

- `supported`: the claim restates the passage's substance, including act, status, outcome, and any qualifier
  that limits scope. Wording may differ.
- `unsupported`, one plant per item:
  - **misquote:** a substitution that changes substance (e.g. "may" → "must");
  - **reversed holding:** the disposition is inverted (granted ↔ denied, affirmed ↔ reversed);
  - **dropped qualifier:** a condition that limits scope ("unless", "only if", "provided that") is removed.
- **Precedence** (for review only; each planted item carries exactly one type): reversed holding > dropped
  qualifier > misquote.
- A qualifier rephrased **without** changing scope is a decoy, not a plant. A rephrasing that changes scope
  is a dropped qualifier.

**T3 — `correct_actor` (true) / `swapped_actor` (false) — Option A (owner-accepted 2026-10-14)**

Frozen definition:

- Acts must be performed by one of **two named litigating parties**, Party A and Party B (e.g.
  plaintiff and defendant). Items use a fixed two-role template: `[Party A] … [Party B]`. The swapped claim
  exchanges the two roles, so both name tokens appear in both source and claim (token-set equality, asserted
  per pair). Exclude acts by the court, counsel, or any third party.
T3 items are built only under this definition. The earlier name-token overlap baseline is withdrawn; see §5.

## 4. What is not measured (AGENTS rule 1: four concepts kept distinct)

| Concept | Measured here? |
|---|---|
| Fidelity to supplied evidence | **Yes** — T1 and T3 |
| Unsupported generated assertion | **No, as a property of model output.** Synthetic plants may themselves assert something the passage does not support, by construction. No generative-model output is evaluated. |
| Real-world falsity | **No** — the source text is taken as given |
| Legal criticality (would it change an outcome) | **No** |

Reports must not describe the results as detecting legally consequential errors, or as measuring naturally
generated unsupported assertions.

## 5. Arms and baselines (identical items, test half only)

- **Primary:** `typesafe/jev-1.13-20260917` (required returned build; requested slug `typesafe/jev-1.13`), via
  `jev_client.py` with the frozen §3.3 wording.
- **T1 baseline — lexical:** Jaccard overlap on content words between claim and passage. Tokenisation (lowercase,
  alphabetic tokens, stopword list frozen in the builder) and the decision threshold are chosen on the **dev**
  half to maximise accuracy, then applied unchanged to the test half. Ties in threshold are resolved toward the
  lower threshold, declared here.
- **Majority class** per task (ties declared: the `true` class).
- **T3 baselines:** (a) majority class; (b) *first-mentioned party*: predicts `correct_actor` iff the claim's first-mentioned party name equals the source passage's first-mentioned party name. This is a shortcut check, not a fidelity measure (G3(e)).

## 6. Split, repeats, scoring

- **Split:** 50/50 dev/test, stratified by task and plant type, grouped by source opinion so one passage never
  appears in both halves. Seed `20261014`. Achieved counts per class, type and group are reported. Minimum
  counts are set at fixture build (G3).
- **Dev use:** dev is used for (a) the T1 lexical threshold and (b) the G3 fixture audit. **No Jev prompt,
  parameter or wording is tuned on dev results** (AGENTS rule 10).
- **Repeats:** 3 per item, one attempt per request. Automatic retries are **off** (`max_retries=1`). A failed
  request is recorded as failed and not replaced.
- **Item score:** mean `P(true)` over successful repeats.
- **Decision rule (single, exhaustive):**
  - mean `P(true)` **> 0.5** → predicted `true`;
  - mean `P(true)` **< 0.5** → predicted `false`;
  - mean `P(true)` **= 0.5**, or fewer than 2 successful repeats → **no decision**.
- **Accuracy denominators:** (a) *all-item accuracy*, with no-decisions counted as incorrect; (b) *decided-item
  accuracy*, over decided items only, reported with the no-decision count. Both are reported.
- **Scored set for AUC and paired comparisons:** items with ≥ 2 successful repeats. The unsupported score for
  AUC is `1 − mean P(true)`.
- **Flip rate:** computed over items with ≥ 2 successful repeats; a tie or no-decision counts as a flip only if
  the decisions differ among decided repeats.
- **Request cap:** 720 total, failed requests included.

## 7. Metrics, direction, and analysis

| Metric | Direction | Notes |
|---|---|---|
| T1 AUC on unsupported score | higher better | Primary for T1. Threshold-free |
| T1 and T3 all-item and decided-item accuracy | higher better | With class balance and confusion counts |
| T1 per-plant-type recall | higher better | **Descriptive only.** About 13 test items per type |
| No-decision count | lower better | Reported |
| Flip rate | lower better | Per item, from repeats |
| Cost per call, p50 latency | lower better | Measured from receipts |

**Paired comparison** (Jev minus each baseline, identical scored test items):

- Resample **source groups with replacement**, keeping all items of each sampled group. Recompute the pooled,
  item-weighted paired statistic on the resample.
- Percentile interval, 95%, 10,000 resamples, seed `20261014`.
- Resamples with only one class (AUC undefined) are **redrawn**, up to 1,000 attempts. Undefined resamples are
  counted and reported.
- Report the number of source groups in each half. With few groups, the interval is reported as unreliable.
- An interval that includes zero is reported as **no demonstrated advantage under this analysis**. It is not
  reported as equivalence or indistinguishability.

## 8. Costs and provenance

- Per request: requested slug, returned build, attempt number, usage tokens, `usage.cost`, latency, success or
  failure. Failed requests write a failure receipt.
- Cost is measured, not estimated. Expected ≈ $0.05 at the measured $0.0000638/call. Hard cap **$1.00**.
  Request cap **720**.
- No new calls, fallbacks, prompt changes or substitute data beyond the approved batch.
- Receipts under `data/legal/receipts/`.

## 9. Reporting rules

- Every report says: **agreement with construction-derived labels, independently reviewed by an AI reader
  (`openai/gpt-6.1-sol`)**. It is not accuracy. No human verification has occurred unless a named human
  records it in the report.
- The G1 review covers: every planted item; every clean T1 claim (fidelity and final decoy meaning); every T3
  label; source sufficiency.
- Each finding gives three separate statements: observed result, plausible explanation, and the evidence that
  would distinguish the explanations.
- Report the G1 agreement rate and every disagreement.
- **No human writes or verifies any item.** Results are agreement with labels constructed and reviewed entirely by AI. This meets AGENTS rule 2 on independence, but it does not establish that the reference labels are correct. Every report must say so in its first paragraph.
- A failed or incomplete run is reported as such, with what it does and does not show.

## 10. Gates before any provider call

| Gate | Requirement | Status |
|---|---|---|
| **G1** | Independent AI reader (`openai/gpt-6.1-sol`, different family from the author, not the author of the fixture) reviews the items as §9 specifies. Read-only; no Jev calls. | Policy amended 2026-10-14. Contract review done (blockers applied). **Item review not yet run** |
| **G2** | AI writer (`claude-bridge/claude-opus-5-5`, different family from the Jev model and from the G1 reader) writes all 120 clean claims in **one session**, blinded per §3.2(1). No human writes or reviews any item. Writer calls are outside the 720-request Jev batch: **one writer call, capped at $10 (approved 2026-10-14)** (AGENTS rule 10). | **Amended 2026-10-14: no human in the loop; option 1 (single session); $10 cap approved** |
| **G3** | Fixture audit on dev. **Numeric criteria:** (a) lexical T1 dev AUC in **[0.40, 0.60]** (two-directional, so an inverted shortcut fails); (b) final length ratio within ±10% for every item; (c) decoy survival 100% in final claims; (d) drop rate by label and type, with no class drop rate more than 5 points apart; (e) T3 shortcut check: first-mentioned-party baseline accuracy on dev within [0.40, 0.60]; for each pair, the party-name token sets in source and claim are asserted equal. A failure rejects the fixture; it is not reported. | Not started |
| **G4** | Boundary check: a hand-check of 10 random passages and 10 random claims confirms no header, footnote, syllabus, or citation text. | Not started |
| **G5** | Pilot: **3 items × 3 repeats = 9 requests**, counted inside the 720 cap. Runs only after G1–G4 and G7 close. Confirms schema, returned build, cost, failure receipts. | Not started |
| **G6** | Owner approves the 720-request and $1.00 caps against this revision. | Approved in principle; re-confirm |
| **G7** | Source: CourtListener, REST route with a free account token (owner decision 2026-10-14). Token must be provided by the owner; it is never written into the repo. | **Route chosen; token not yet provided** |

**Order.** G1 item review and G3–G4 are local and non-provider. G5 is the first provider call. The full batch
runs only after G5 passes, for the remaining **711 requests**.

## 11. Known risks

| Risk | Mitigation |
|---|---|
| Decoy or plant leaves a keyword signal | Final-claim checks (§3.2(4)); G3 two-directional AUC |
| Human writer introduces its own cues | Blinding (§3.2(1)); G3 cue rates by class |
| Opinion passages are long | Single passages, well under the ~33k-token ceiling; a builder length check |
| T3 name-token shortcut | Resolved by the T3 option chosen in §3.4 |
| Small test half | Per-type results descriptive only (§7) |

## 12. Changes from v1 and revision log

| v1 issue | v2 response |
|---|---|
| 1. Prompts and sufficiency not frozen | §3.3 wording; sufficiency exclusion (§3.2) |
| 2. T2 circular | T2 dropped |
| 3. T3 mismatch, baseline equals gold | T3 yes/no, **definition pending** (§3.4) |
| 4. Planted T1 detectable from surface cues | Decoys on every item; final-claim checks; G3 |
| 5. Nonexistent attribution type in T1 | Removed |
| 6. Conflicting T1 rules | Scope-affecting qualifier rule; precedence |
| 7. Capitalised-term rule clashes with plants | **Removed** (no such rule exists in v2) |
| 9. Unsupported assertion measured | Restated as not measured (§4) |
| 10. Bootstrap over items | Over source groups, with redraw policy (§7) |
| 11. Repeat-combining | Mean P(true); exhaustive decision rule (§6) |
| 12. Split and baseline comparison | Dev use stated; paired analysis (§5–§7) |
| 13. Self-authorised fallback | Removed; G1 closes before dispatch |
| 14. Retries and provenance | Retries off; cap includes failures (§6, §8) |
| 15. Balance and selection unseeded | Seeded split; counts reported (§6) |
| 16. Missing gates | G3–G5 added (§10) |

**Revision 2026-10-14b (review of v2 by `openai/gpt-6.1-sol`):**
- Decoy/plant collision fixed (§3.2).
- Length measured on the final claim, with a deletion cap (§3.2(4)).
- G3 AUC check made two-directional (§10).
- Decision boundary made exhaustive (§6), with both accuracy denominators.
- Pilot counted inside the cap, and placed after G1–G4 and G7 (§10).
- "Human-verified" wording removed; AI-review disclosure added (§9).
- Capitalised-term claim removed (§12).
- Unsupported-assertion wording narrowed (§4).
- **Owner-accepted 2026-10-14:** T3 Option A; G7 source is CourtListener.
- **Open:** G2 writer name; G7 access route; T3 baseline now specified (§5), unreviewed.

## Appendix A — Decoy list (meaning-preserving; applied to the base claim)

| Decoy id | Original | Replacement |
|---|---|---|
| D1 | "may" | "is permitted to" |
| D2 | "the court" | "the tribunal" |
| D3 | "granted" | "allowed" |
| D4 | "denied" | "refused" |
| D5 | "unless" | "except where" |
| D6 | "only if" | "solely where" |
| D7 | "moved" | "sought" |
| D8 | "filed" | "lodged" |

Each item receives one decoy by seeded rotation, so each decoy's count is balanced across labels within one.
**Caution.** A decoy must not change meaning. G1 checks each decoy in context, and any item whose decoy changes
scope is dropped. D3 and D4 share a word with reversed-holding plants (granted ↔ denied); §3.2(2) keeps them
on disjoint spans, so a decoy can never be the target of a plant.

---

## Amendment rev. 2026-10-14h — fixture construction (before any Jev call or any measurement)

Made because the actual writer claims made two predeclared parameters infeasible. No outcome data exists, so this
changes construction, not analysis. Each item below overrides the section it names.

1. **Plant types (§3.1, §3.4).** *Dropped qualifier is removed.* Across 78 sufficient T1 claims there is one "unless"
   and no "only if" or "provided that"; the other candidate words ("because", "without", "but") state reasons or
   contrasts, not scope conditions. T1 plants are now **reversed holding** and **misquote** only, target **40 / 40**,
   assigned by seeded balanced assignment over each item's eligible types (scarcer type first). Achieved counts are
   reported. §4 is unaffected (T1 still measures support, not unsupported assertion).
2. **Pair construction (§3.1, §3.2).** Each T1 passage yields one clean item (base claim + decoy) and one planted item
   (the same + one plant); each T3 passage yields a correct item and a swapped item. So decoy identity and decoy
   presence are **identical across labels within every pair** by construction.
3. **Decoy list (Appendix A).** Extended with D9 "argued"→"contended", D10 "sought"→"requested", D11 "lawsuit"→"suit",
   D12 "district court"→"trial court", D13 "found"→"concluded", D14 "after"→"following", D15 "also"→"additionally".
   Coverage rose from 55/78 to 67/78 (T1) and 28/34 to 30/34 (T3). A "claim(s)" decoy was considered and rejected
   (not reliably meaning-preserving). G1 checks every decoy in context.
4. **No-decoy pairs (§3.2).** A pair whose base claim has no decoy target is **kept without a decoy**, not dropped. By
   item 2 this cannot create a label difference; G3 reports decoy coverage by label (identical by construction).
5. **Selection (§3.2(5)).** Items come from the main 120 passages first, then from `passages_reserve.jsonl` in its
   seeded order, until quotas fill: T1 80 pairs, T3 40 pairs. Drops so far: 7 writer-insufficient (main), 2
   writer-insufficient (reserve), 1 boundary (cold:3047209:T1, trailing section heading). All logged.
