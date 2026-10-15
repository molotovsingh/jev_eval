# Use-case specificity — where the decision-model Pareto applies across MWB, Pi Lab, Junior and Matter Desk

**Companion to:** `PARETO-REPORT.md` (JevBench v1.6.1 Intelligence × cost, accessed 2026-10-13).
**Question:** for the actual decision surfaces in these four repositories, *which* decision
model should serve, and does the Pareto ranking survive contact with their constraints?

**Files read for this pass (the set, named per AGENTS.md rule 7):**
- MWB: `AGENTS.md`, `docs/model-routing.md`, `docs/listofdates-model-bakeoff-2026-05-02.md`, `docs/decision-registry.md` (headings), `evals/` listing.
- Pi Lab: `NORTH-STAR.md`, `capabilities/README.md`, `capabilities/*/capability.json` (stages), `capabilities/case-timeline/README.md`, `capabilities/legal-matter-routing/PACKAGE.md`.
- Junior: `PROJECT.md`, `docs/current-decisions.md` (D-register rows), `docs/interaction-policy-v1.md` (unapproved draft).
- Matter Desk: `PROJECT.md`, `NORTH-STAR.md`, `ARCHITECTURE.md`, `app/` listing (`natural-router.mjs`, `v4-assessment.mjs`, `v4-party-map.mjs`), `specs/` listing.

This is a hypothesis-level mapping. Nothing here is an admitted capability, a production
routing change, or an authorisation to call a provider. It is an analysis of fit.

---

## 1. The single most important use-case fact

**At these projects' decision volumes, cost is not the binding constraint — calibration,
latency and legal-risk posture are.**

- MWB's own policy states it: *"Cost matters, but in a legal workflow it is not the first
  axis. Risk and auditability come first… never silently downgrade a lawyer-facing skill to
  a weaker model because the cheaper option was available."* (`docs/model-routing.md`)
- Junior's D46: *"Task policy—not a lawyer-facing selector—assigns models. Narrow pipeline
  steps may move to smaller proven models; closure and final semantic review remain frontier
  work until evidence supports evidence otherwise."*
- Pi Lab's North Star: *"A cheaper response that requires more correction or omits something
  consequential is not necessarily cheaper professional work."*
- The jev_eval study itself: **1,506 decisions cost $0.0973** — i.e. ≈ **$0.065 per 1,000
  decisions** all-in, on a 251-unit matter.

At the frontier prices in `PARETO-REPORT.md` ($0.0173–$0.0236 per 1,000 on the full set),
the *entire* price difference between the cheapest and the best-intelligence full-set model
is **less than a cent per 1,000 decisions**. For a launch cohort of ten solo lawyers, even a
generous 50,000 decisions/month costs **under $1.20/month** on `d1` versus **$1.65/month** on
`wity-1`. The cost axis that decides the Pareto chart is nearly inert for the product.

**Consequence:** the useful question here is not "who is on the frontier?" but "*does this
decision surface need calibration, latency, or fail-closed behaviour that some frontier
points do not provide?*" Below, cost is reported but never used as the selecting axis.

---

## 2. Decision surfaces found, by repository

A surface fits a decision model only when it has: a **known answer set**, **repetition**,
an **actable confidence**, and a **cheap wrong call** (wrong → review, not filing). These are
the shapes actually present.

### 2.1 Matter Workbench (backend / spine) — the richest surface

| Surface (code/ doc) | Decision shape | Fit | Notes |
|---|---|---|---|
| `shared/model-policy.mjs` **skill router / MECE overlap check** (`SKILL_ROUTER`) | choice over the registered skill set | **Strong** | Policy already says "cheap, fast, no matter documents". Bounded option set = registered skills. |
| `source_description` second-pass label polish (`SOURCE_DESCRIPTION`) | choice / score over label options | **Moderate** | High-volume descriptor work. **Counter-evidence:** JevBench rates the descriptor-class models low (Fastino GLiNER-2.5-Decide Intelligence 7.0). A decision model may polish, not originate, labels. |
| `CONFIGURABLE_SKILL_VALIDATION` for legal/high-risk skills | noul rubric scoring (citation / evidence / tone / artifact contract) | **Strong** | Explicitly "judge whether generated output obeys contracts". This is rubric scoring. |
| Two-pass `/create_case_timeline` (`PASS1` harvest → `PASS2` editor) | noul/score verification between passes | **Strong** | A decision model can adjudicate which harvested rows the source supports, before the editor runs. |
| **Case Timeline critical gate** (CT-K1/K2/K3 + 4-way verdict) | noul per rule + a severity verdict | **Strong for rule-level; do NOT use the verdict** | This is the exact surface jev_eval already tested. See §3. |
| Matter Copilot transient Q&A | open-ended synthesis | **No** | Generative; not decision-shaped. |
| `source_backed_analysis` chronology generation | generation | **No** | Keep frontier model. |

### 2.2 Pi Lab (capability foundry) — evaluation and routing

| Capability (`capability.json` stage) | Decision shape | Fit |
|---|---|---|
| `legal-matter-routing` (synthetic-routing-evidence-not-production; 90/100, zero-critical target) | choice over matter/intent classes | **Strong** — the synthetic harness already exists |
| `case-timeline` (current-critical-clearance-held) | rule-level noul + critical gate | **Strong (rule-level only)** |
| `stenographer` (reviewed-draft-candidate) | noul semantic verdict on record/trace checks | **Moderate** — exact checks stay deterministic; semantic labels are the decision-model part |
| `source-backed-qa` (m3-method-and-fixture-prepared-not-executed) | noul: "does this source support this proposition" | **Strong** — retrieval/support adjudication; also the best externally-evidenced Jev use case (reranking) |
| `layered-authority-currentness` (synthetic-experimental-evidence) | choice: current / superseded / unclear | **Strong** |
| `procedural-diagnosis` (above target) | choice over enumerated procedural postures | **Strong** |
| `client-identification` (founder-question-quality-pass) | noul match/no-match on name+phone signals | **Moderate** — D70/D72 make it a *warning*, never identity proof; must never gate a silent save |
| `matter-story`, `practice-brief`, `ka-maker` | mixed extraction / narrative | **Mixed** — only the structured sub-decisions fit |
| `legal-research`, `legal-opinion`, `writ-petition`, `pleading-formats` | generation / proposed | **No** |

### 2.3 Junior (lawyer-facing shell)

| Surface | Decision shape | Fit |
|---|---|---|
| D31 intent router — "routes plain-language intent automatically **only across registered, admitted capabilities**; a model may route but never invent one" | choice over admitted capabilities | **Strong** — the option set is closed by construction |
| Cmd+K natural-language palette (draft) — "type → see interpreted action → select"; "an uncertain match must not become an invented command" | choice + confidence gate | **Strong** — ideal typing: low stakes, latency-sensitive, must refuse when unsure |
| D31 "minimal information by default; a human-facing card appears when judgment is needed" | accept / escalate threshold | **Strong** — this *is* a calibration-gated decision |
| Client/matter disambiguation (D72 phone collisions) | noul with confidence | **Moderate** — warning only; identity stays explicit |
| Launch line intake → chronology → story → procedural-posture diagnosis (D19) | chained; each hop is a decision | **Strong** at hops, **not** at generation |
| Cmd+K name/number search | deterministic | **No** — must stay local and fast |

### 2.4 Matter Desk (`pi_sdk_powered`) — assessment and routing

| Surface (code) | Decision shape | Fit |
|---|---|---|
| `app/natural-router.mjs` + `app/routing-cases.json` + `routing-trial.mjs` | provisional routing each turn | **Strong** — already has a trial harness |
| `app/v4-assessment.mjs` (`record_assessment`) — eight assessment values incl. `confidence`, `expertise_needed`, task-fit, predicted model-sufficiency (RFC-0004 / RFC-0007) | score + confidence, observation-only | **Very strong** — this packet is already decision-shaped and explicitly "no routing or construction" yet |
| Builder/evaluator "useful checks" on a candidate capability | noul: did the candidate pass its checks | **Strong** |
| `v4-party-map.mjs` party map | entity extraction (generative) | **No** — generation |
| Ordinary answer / construction | generation | **No** |

---

## 3. The one hard lesson the Pareto cannot override (from jev_eval)

`data/REPORT.md` tested Jev on MWB's `case-timeline` critical gate and found:

- On **5 of 7** recorded critical units, Jev's **rule-level** probability for the correct rule
  exceeded 0.5 while its **verdict** said `noncritical`. The verdict agreed with its own rule
  answers on only **33%** of calls.
- Probability quality was real **only with the rubric requirement text present** (AUC 0.80 with
  it, 0.64 blind), and calibration was good while point accuracy was worse than an
  always-`noncritical` constant.

**Therefore, for every surface in §2 that is a rubric/critical gate:**
1. Ask **rule-level questions** (`noul`/`score`) and compose the verdict in code — never take
   the model's verdict field.
2. Include the **requirement/rubric text** in the state; the calibration result depends on it.
3. Treat the output as a **routing signal to human review**, not as clearance. In the study,
   catching all 7 criticals left ~90% of units for review.
4. Do not adopt any of this without the JevBench **calibration** column checked for the chosen
   model, not just Intelligence.

This is also why Pi Lab's `stenographer`/`case-timeline` boundaries say "reviewed-draft
candidate" and "not unattended writes" — the decision model is a signal, not an authority.

---

## 4. Recommended model per surface (from the frontier, cost not the selecting axis)

Three evaluation subsets exist on JevBench (**S∪P** 1,500 items; **A4∪P** and **A5∪P** 600 items,
equated and *not merged*). Recommendations respect the subset and the Jev-class envelope. Prices
are per 1,000 decisions from `PARETO-REPORT.md`; the **strict** frontier excludes estimate-priced rows.

| Surface class | Latency need | Recommended | Intelligence / Calibration | Cost /1k | Latency | Why |
|---|---|---|---|---|---|---|
| **Interactive router** (skill router, Cmd+K palette, per-turn routing, Matter Desk `natural-router`) | < 0.5 s | **d1** (Liquid AI) — full set | 62.1 / 86.8 | $0.0173 | 0.27 s | Cheapest frontier point, fast, inside the env; a wrong route opens the wrong form and is cheaply corrected |
| Interactive router, higher accuracy wanted | < 0.5 s | **Mercury Decide** (Inception) — full set | **65.9** / 81.3 | $0.0184 | 0.33 s | +3.8 Intelligence for +$0.001; cost is an **estimate** (free-only endpoint), so it is an estimate-inclusive pick, not strict-frontier |
| Router for **legal-risk** hops | < 1.2 s | **wity-1** (Wity) — full set | **70.3** / 87.9 | $0.0236 | 1.57 s **breaks latency cap** | Highest full-set Intelligence; use only off the interactive path |
| **Rubric / critical gate** (case-timeline rules, skill validation, stenographer semantics) | batch, seconds OK | **Instinct** (ZooWork) — equated subset | 47.8 / **93.2** | $0.0154 | 0.29 s | Best calibration available cheaply; use rule-level probabilities only |
| Critical gate where Intelligence matters more | batch | **wity-1** (full set) or **GPT-6 Luna low** (equated, out-of-class) | 70.3 / 87.9 or 96.6 / 99.0 | $0.0236 / $0.1081 | 1.57 / 1.85 s | wity-1 is in-envelope on cost; GPT-6 Luna is **outside class** and should be treated as a different tier |
| **Output/answer verification** (skill validation, capability checks) | batch | **wity-1** (full set) | 70.3 / 87.9 | $0.0236 | 1.57 s | Best full-set reasoning; still rule-scoped questions |
| **Retrieval / source-support adjudication** | batch | **Mercury Decide** or **instinct** | 65.9 / 81.3 or 47.8 / 93.2 | $0.0184 / $0.0154 | 0.33 / 0.29 s | Source-support is a noul; calibration matters |
| **Source labels (high volume)** | batch | **not a decision model by default** | — | — | — | JevBench rates descriptor models low (GLiNER-2.5-Decide I 7.0); keep a generative labeller with a decision-model *second pass* |

**Not on the unconstrained frontier:** `Jev 1.13.0` (dominated on the full set by `Mercury Decide`
and `wity-1`) and `Microsoft-Decision-1` (dominated by `d1`). Neither is *bad* — Jev remains the
named reference and the only model with a dedicated jev_eval contract — but on this benchmark
neither is on the unconstrained Intelligence–cost frontier, so any adoption argument for them has
to be made on grounds other than the two plotted axes (auditability, provider terms, existing
integration). **Jev is not dominated once a latency ceiling applies** — see below.

**Latency note.** For interactive surfaces, build a latency ceiling into the policy (MWB writes
one already). Under **≤1.233 s**, the strict full-set frontier becomes `d1` → **`Jev 1.13.0`**
(63.6 @ $0.0323, 0.24 s), because `wity-1` drops out; the estimate-inclusive version is
`d1` → `Mercury Decide`. At **≤0.5 s** the strict full-set frontier is `d1` → `Jev`, and the A4∪P
frontier is `Instinct Dual 4B` → `Instinct`. Every GPT-6/Qwen general-LLM option falls out.

---

## 5. What this changes in the Pareto deliverable

- The Pareto chart answers a **cross-vendor** question. For these four repos the operative
  constraint is **calibration + latency + fail-closed posture**, and the cost spread on the
  frontier is under a cent per 1,000 decisions — so the chart's main value here is the
  **dominated list** and the **calibration column**, not the cost ordering.
- The cleanest decision surfaces to prototype are: MWB `SKILL_ROUTER`; Junior Cmd+K palette
  intent; Matter Desk `natural-router` / `record_assessment`; Pi Lab `legal-matter-routing` and
  the `case-timeline` rule-level gate.
- Every one of these needs a **frozen contract, a reviewed reference and a calibration check**
  before it is called admission-ready. None of that exists yet, and this document is not it.

---

## 6. Limits of this pass

1. This is a **file-read mapping**, not a measured experiment. No provider call was made.
2. I read the named set in §0; I did **not** read every capability's experiment log, so I do not
   claim any capability is *silent* on decision-model fit.
3. The `case-timeline` gate finding is from one unblinded reviewer on 7 criticals — agreement,
   not accuracy — and carries the limits recorded in `data/REPORT.md`.
4. Pi Lab's and Junior's model strategy explicitly require **evidence before model admission**;
   these recommendations are candidates for evaluation, not admissions.
