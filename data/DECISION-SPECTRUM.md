# The decision spectrum — which tier should make each judgment

**Date:** 2026-10-16. **Status:** design note and proposals. Nothing here is implemented, commissioned or admitted in
Junior, MWB, Pi Lab or Matter Desk; each proposal needs its owner's decision and its own frozen evaluation.
**Owner's direction (2026-10-16):** expensive models must not do what decision models can do super-fast; the use cases
need refinement.

## 1. The rule

> If a question can be answered **from one piece of supplied text, in one step, with a fixed set of answers**, a
> decision model answers it fast and cheaply — use one, never a frontier model. If it requires **combining several
> steps or standards, or judging whether something matters**, send it up a tier. Never ask a decision model for the
> overall verdict: ask narrow questions, combine them in code, show a person a **flag**, not a verdict.

| Tier | Question shape | Who answers | Cost / latency (measured here) |
|---|---|---|---|
| **0 Code** | counting, dates, arithmetic, exact match, presence of a name or field | deterministic code | free, ~1 ms |
| **1 Decision model** | one question, one passage, fixed answers | Decider, d1-ultra, span-02, Jev | ~$0.000003–0.00004 per call, ~0.5 s |
| **2 Decision model + escape** | tier 1, with unsure cases escalated | tier 1; low-confidence band → tier 3 | tier-1 price for most items |
| **3 Frontier model** | multi-step, standards, "does this matter?", drafting, synthesis | GPT/Claude-class | ~100–1,000× tier 1 |
| **4 Lawyer** | where careful readers still disagree | the lawyer | their time |

## 2. Evidence

**This repository** (scorecards in `data/suite/`, leaderboard `data/suite/LEADERBOARD.md`):
- Tier 1 works: one claim vs one passage, AUC 0.99–1.00 (`legal_t1_v1`); four-way grounding on Indian Supreme Court
  passages, Decider 92.9 % accuracy, false clearance 2.4 % (`legal_grounding_v1`); ~$0.000007–0.00002 per check.
- Tier-3 work fails at tier 1: on the case-timeline gate ("is this entry a serious mistake?") the best checker catches
  half the criticals (`case_timeline_v1`). The materiality layer is contested even among careful readers: the owner
  reversed 3 of 5 disputed reference labels, the assistant disagreed with the owner on 1–2, and two frontier labellers
  split on 2 (`data/adjudication/ADJUDICATION-01.md`, `data/case_timeline_v2/REPORT.md`).
- Tier 0 beats models where the task is mechanical: a 60-line recipient rule matched or beat every model on dropped
  recipients at $0 (`data/rules/REPORT.md`, in-sample).
- A local 4B model (Kev Q4/fp8) is usable on single-question claim checking (AUC 0.92) and collapses on the 5-question
  gate; quantisation was not the cause (`data/suite/KEV-4B-LOCAL-NOTES.md`).

**Published by others** (their claims, not reproduced here):
- Parallel, 2026-10-14 — Jev, d1, Decider, Kev and others on four production tasks: reranking and routing easy (Kev-4B
  and Nimble 9B > 91 on routing); "did the page change in a *meaningful* way?" hardest, larger models better; prompt
  rewriting from ~800 labels +~10 points; a fine-tuned reranker +3.8 points over the best decision model.
  <https://parallel.ai/blog/are-all-system-one-models-created-equal>
- Yi Jing, 2026-10-03 — legal/financial tasks: Jev ≈ a frontier model without thinking at ~1/20 the cost; thinking
  helped on clause-vs-legal-standard checks (MAUD, FinDVer), not on semantic reading (ContractNLI); a cascade sending
  the least-confident ~quarter to the frontier model was never worse than either alone. <https://yii-jing.github.io/posts/system1/>
- arXiv 2610.00346, 2026-09-29 — fine-tuned DeBERTa best where labels exist; Jev's gap to stronger judges widens on
  multi-step derivations; accuracy falls as option count grows (risk/authorisation decisions); **swapping "yes"/"no"
  flipped 50.5 of 100 Jev answers** — option wording must be fixed and tested; a cascade reached the big model's
  accuracy at about Jev's price. <https://arxiv.org/html/2610.00346>
- Earlier (in `data/JEV-USE-CASES.md`): Juan Macías — legal corpus classification 98.2 % with a 0.2–0.8 abstention
  band holding all errors; "can't count", "no evidence span", "window decides". Common thread across write-ups: *let
  the model decide what; let code decide how*.

## 3. Anti-patterns (each observed here or reported above)

1. Asking for a combined verdict over several rules (verdict ≠ its own rule answers; gate failure here).
2. Ordinal credit judgments without a baseline check (models below "always full credit" here).
3. Counting, dates, arithmetic — tier 0.
4. Unfixed option wording or order (yes/no swap sensitivity).
5. Growing option sets; more than a handful of options per question.
6. Treating the probability as an evidence span — locators and quotes are resolved by code.
7. Inputs over the model's window (~32k tokens for Jev); extra context lowers accuracy.

## 4. Junior — refined use cases

| Use | Tier | Model now | Why |
|---|---|---|---|
| Citation check on every answer sentence: supported / partly / not established / contradicted | 1 (+2 for doubtful) | Decider | strongest evidence; founder-named use |
| Intent → admitted capability (D31); low confidence → ask | 1 | d1 / Decider | closed option set |
| Timeline review **flags** (not verdicts): recipient presence, amount/date equality (code); "claim stated as fact?", "condition preserved?" (decision) | 0 + 1 | code + Decider | owner's line: a flag, the lawyer judges materiality |
| New-document alerts: "does this order/document bear on obligation or issue X?" (with D27 nudges, later) | 1 | d1 / span-02 | cheap enough for every document × issue |
| Materiality, qualifier scope, drafting, synthesis, final review | 3 / 4 | frontier / lawyer | multi-step and contested |

## 5. Matter Desk (`pi_sdk_powered`) — where it can benefit

**Read for this section (the set, per AGENTS rule 7):** `PROJECT.md`, `NORTH-STAR.md`, `docs/plans/v5-candidates.md`,
`app/natural-router.mjs`, `app/routing-cases.json`, `app/v4-assessment.mjs` (lines 1–120), the V4 system prompt in
`app/v4-session.mjs` (line 133), and the `ARCHITECTURE.md` section list. Not read: the 5,000-line `Alignment
Interview.md`, `CONSTITUTION.md`, the builder and evaluator code. So this section does not claim Matter Desk is silent
on anything below.

Governing constraints read there: *build first, harden on observed failures*; V5-C01 (decision-model adviser) is
**parked** — "not a replacement concierge, mandatory pre-router, permission authority or confidence-based delivery
gate"; its value test is **the main model alone vs the same model with advice**, on actions, supported claims,
unnecessary work, cost/latency and errors introduced by advice.

| Decision point (where) | Today | Proposed tier | What it would save or add | Evidence now |
|---|---|---|---|---|
| **Answer claim support** — V5-C01 judgment 2 | not checked | **1**, Decider | shows unsupported/partly-supported claims as visible uncertainty (North Star: "failed checks are part of the work product") | **Strongest.** `legal_grounding_v1` uses the *same four labels* as Matter Desk's CITATION-SMOKE-B1 probe: 224 items, Decider 92.9 %, false clearance 2.4 %. Claim extraction stays tier 3; locators tier 0 |
| **Reuse or reread?** — V5-C01 judgment 1; V4 prompt: "consider whether the conversation already contains the relevant source passage" | main model decides, implicitly | **1**: "do retained passages cover this request?" (complete / partial / absent) | fewer `read_source` calls and tokens on follow-up turns | JEV-STANDALONE-B1 3/3 only; untested at scale |
| **Retrospective assessment** — `submit_answer`'s typed fields (subjects, need, direct_answer_sufficient, candidate_tool) | the main model self-reports, low/medium/high | **1 as an independent observer**, beside the self-report; free-text fields stay with the main model | an outside, probability-bearing second record, comparable across turns; keeps feature 004's "observation only" contract | **new idea**, not in V5-C01; nothing tested |
| **Operation fit** — V5-C01 judgment 3 | main model's tool choice | 1, advisory only | catches "right subject, wrong operation" | none; anchoring risk named in V5-C01 |
| **V2/V3 natural router** (`natural-router.mjs`, 5 actions) | a full Pi LLM session per request | 0 + 1: code already computes `data.status`, so `unavailable_data` is tier 0; a decision model picks timeline / offer_builder / unsupported, and low confidence → `clarify` | one LLM session per request → one ~0.5 s call | 5 routing cases — too few to judge; historical surface (V4 routes through the main model's tools), and V5-C01 rules out a *mandatory* pre-router |
| Party map, timeline, answers, builder generation | frontier | stays 3 | — | generative work |
| Builder/evaluator checks | deterministic gates | 0; any semantic check 1 | — | not read in detail |

**Specialisation thesis (V5-C01, parked):** once a tier-1 judgment is proven and volume is high, a small local or
fine-tuned specialist may beat a general decision model on that one task (Parallel: +3.8 points on reranking; Kev-4B
> 91 on easy routing). Local evidence here: Kev-4B Q4 on the M4 Pro is $0 and adequate for single-question claim
checks (AUC 0.92, ~1.1 s), not for multi-question judgments.

**Suggested first commission, if the founder un-parks one slice:** claim support only — the main model alone vs
with the four-way advice, on matched founder questions over permitted sources, measuring supported answer claims,
advice-induced errors and added latency/cost. Our component result says the adviser is accurate enough to try; it
does not say the main model's answers get better.

## 6. Limits

- Component accuracy on AI-labelled fixtures is not product benefit; the founder's test (with vs without adviser) is
  unrun. Grounding labels are two AI families' agreement on public passages, not legal correctness.
- The case-timeline reference is one reviewer's labels corrected by one lawyer on 5 units, with a disclosed
  connection to both matters.
- External figures are as published, not reproduced.
- Cost per call is from our runs; per-task cost can rise when a decision model replaces few generative calls with many
  scoring calls (rtrvr.ai result in `data/JEV-USE-CASES.md`).
