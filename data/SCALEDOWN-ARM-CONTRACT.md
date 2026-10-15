# Frozen contract: ScaleDown Classify-1 drop-in arm (blind)

**Date frozen:** 2026-10-13
**Status:** written before any dispatch of this arm. No calls made under this contract yet.
**Author:** agent session (author of this contract), under owner approval ("sure", 2026-10-13).
**Extends:** `data/REPORT.md` (case-timeline study), `data/pareto/PARETO-REPORT.md` (decision-model Pareto).

---

## 1. Objective

Test whether **`scaledown/classify-1`**, used as a **drop-in replacement for `typesafe/jev-1.13`** on the
OpenRouter Decisions API, reproduces the same frozen case-timeline gate labels at comparable or better
agreement, calibration, latency and cost.

Predeclared directional expectation, stated so it can fail: ScaleDown is marketed as cheaper per token
($0.04/M in, $0 output) and is request-compatible with the Jev Decisions API, so a naive read predicts
**≥ agreement at ≤ cost per call**. A single pre-contract probe (1 synthetic unit, reported in
`/tmp/scaledown-probe/`) produced **1.8× the cost per call** because it billed 1.9× the input tokens.
This arm exists to test that reading at n=251 rather than n=1.

## 2. What this arm will and will NOT establish

- **Will:** verdict agreement (H1a), credit agreement (H1b), critical recall, rule/verdict consistency
  (H1d), calibration AUC/ECE/Brier (H2), run-to-run stability (H3), measured latency and **measured
  billed cost per call** — all on the frozen units, directly comparable to the existing arms.
- **Will NOT:** accuracy. Ground truth remains the *same single unblinded reviewer* already recorded as
  `"not independent gold"` in `data/REPORT.md`. Every number here measures **agreement with those
  labels**, not correctness. No new labels are authored by this arm.
- **Will NOT:** generalize beyond the 251 frozen units, whose critical class is 7 unique units wide.
- **Will NOT:** establish provider reliability. Pre-dispatch reading of the OpenRouter model page
  (2026-10-13) recorded provider uptime **97.27% / availability 98.52%** for Classify-1; failures are
  recorded as failures, not treated as model behaviour.

## 3. Task, inputs, and sufficiency (unchanged from the existing study)

- Task and `state` construction are **inherited verbatim**: `state_for(row, "A_blind")` → `row["state"]`.
  No prompt edit, no question edit, no rubric edit. `jc.build_questions(fz.critical_rule_text())` is the
  identical question set used by A_blind/B_req.
- Input-sufficiency requirement is inherited: a unit is answerable from the supplied source+generated text
  alone; `unresolved` is a legitimate answer and is **not** scored as a miss.
- Raw matter text stays out of git (`.gitignore`); this arm writes only receipts and normalized rows.

## 4. Labels and label-boundary rules (inherited, not re-authored)

- Labels are the existing frozen `data/labels*.jsonl`. This arm **does not touch, re-derive, or extend** them.
- Boundary rules are the frozen CT-K1/CT-K2/CT-K3 rule text and the four-way `VERDICT_CRITERIA`
  (`critical` / `noncritical` / `limitation` / `unresolved`) already in `jev_client.py`.
- **Precedence audit performed for this arm:** the four verdict options are mutually exclusive as written,
  and the three rules are each gated on the *supplied text* establishing the defect. No new overlap or
  contradiction is introduced by this arm because no rule or label text is changed.
- Four distinct things kept separate (AGENTS 1): fidelity to supplied evidence, an unsupported generated
  assertion, real-world falsity, and legal criticality. The gate is about the **first two**; this arm does
  not silently promote either into the latter two.

## 5. Arms, scope, and caps

| Item | Value |
|---|---|
| Primary arm | `C_classify1` — state = `row["state"]` (blind), the same construction as `A_blind` |
| Optional arm | `D_classify1_req` — state = `row["state_with_requirement"]`, the same construction as `B_req` |
| Model slug (requested) | `scaledown/classify-1` |
| Endpoint | `POST https://openrouter.ai/api/alpha/decisions` (unchanged from `jev_client.py`) |
| Units | all 251 frozen units (not `--only-labeled`) |
| Repeats | 3 (identical to the existing arms) |
| Primary call budget | **753 calls** (251 × 3) for arm C |
| Optional call budget | +753 for arm D, **only if** arm C completes and the owner approves |
| Hard USD cap | **$1.00** total for this arm set |
| Retry policy | inherited from `jev_client.py` (`max_retries=4`, backoff, retries on 429/5xx only) |
| Concurrency | 8 workers (identical to the existing runs) |

**Arm D is gated.** It is not authorized by this contract. It requires a separate owner decision after
arm C's numbers are read. This follows AGENTS rule 12 (stay proportionate).

## 6. Staging gate (before the full 753)

A **9-call pilot** (`--limit 3`, repeats 3) runs first and must satisfy all of:
1. every response parses into the expected `noul` / `choice`+`probabilities`+`confidence` /
   `score`+`legend`+`probabilities`+`confidence` shape;
2. reported build string is recorded and differs from the requested slug (pin evidence);
3. measured cost per call and p50 latency are recorded, not estimated.

If (1) fails for any call, **stop and report**; do not substitute a different model, endpoint, or shape.

## 7. Metrics, direction, and baselines

Direction is stated explicitly for each (AGENTS 5). All are computed by the existing `analyze.py` on
`data/results.jsonl` keyed by `arm`, so arm C is printed beside A_blind automatically.

| Metric | Direction | Comparator on the same units |
|---|---|---|
| H1a verdict agreement | higher better | `A_blind` (Jev) + its `majority_baseline` (always-`noncritical`) |
| H1a critical recall | higher better | `A_blind` Jev (1/7) |
| H1b credit agreement | higher better | `A_blind` + `always_full_credit_baseline` |
| H1c / H1d rule-answer consistency | higher better; **diagnostic, not a target** | `A_blind` |
| H2a calibration (AUC, ECE, Brier) | AUC higher better; **ECE and Brier lower better** | `A_blind` (+requirement variant for the B arm) |
| H3 run-to-run stability | lower dispersion better | `A_blind` reported spread |
| Cost per call (measured) | lower better | `A_blind` ≈ $0.0000638/call (measured, 753 calls, $0.04804) |
| Latency p50 | lower better | `A_blind` |

**Explicitly not conflated:** confidence discrimination (AUC), calibration (ECE/Brier), ordinal error
(credit distance) and operational threshold utility (how many units a gate sends to review) are reported
separately and never substituted for one another.

**Baseline discipline (AGENTS 4):** arm C is compared against tested baselines (always-`noncritical`,
always-full-credit) and against Jev on **identical units and identical prompts**. No model advantage is
claimed against an untested baseline.

## 8. Receipts and provenance

Written by the existing `jev_client.py` to `data/receipts/C_classify1/<uid>__r<n>.json`, plus one
normalized row per call appended to `data/results.jsonl`. Each receipt records: `request_sha256`,
`state_sha256`, `state_chars`, the full question set, **`model_requested`**, the full provider response,
`latency_s`, `attempt`, `ended_at`.

Five separate facts recorded, never collapsed (AGENTS 10): requested slug, returned build
(`response.model`), provider, outbound attempts (the `attempt` field), and retries/failures. A failed call
is written as a failure; it is never silently retried into the sample without the `attempt` field showing it.

## 9. Predeclared analysis plan and tie rule

1. Read arm C's H1a against `A_blind` and against the majority baseline.
2. Read H2a AUC/ECE/Brier against `A_blind`; report blind and +requirement separately.
3. Report measured cost per call and latency p50 next to `A_blind`'s.
4. **Tie rule:** if arm C and `A_blind` differ by less than the observed run-to-run spread from H3, the
   result is reported as **indistinguishable on these 251 units**, not as a win.
5. Underpowered by construction (7 unique criticals): any critical-recall difference is reported with that
   limit in the same sentence.

## 10. Known risks specific to this arm

| Risk | Mitigation |
|---|---|
| Schema drift (Classify-1 is dated `20260928`; the provider may roll it) | record returned build per call; report the date span observed |
| `noul`/verdict self-inconsistency (already documented in Jev at 33% agreement) | H1d is computed for arm C as well and reported beside Jev's |
| Provider availability 98.5% | failures recorded as failures; the arm's `n` is reported against the 753 attempted |
| Score-field semantics may differ between providers | credit agreement uses the same threshold rule for both arms; raw score distribution reported |
| Cost surprise (probe showed 1.9× tokens) | cost is **measured** per call from `usage.cost`, not estimated from list price |
| Over-reading a cheap-but-uncalibrated model | discrimination, calibration and threshold utility reported separately (§7) |

## 11. Decisions requiring explicit owner approval before dispatch

1. **Dispatch arm C** (753 calls, ≤ $1.00 cap). — *approved: "sure", 2026-10-13*
2. **Arm D** (`D_classify1_req`, +753 calls) — **not yet approved**; decide after reading arm C.
3. Whether arm C's receipts and rows should be committed to the repository.

Per AGENTS rule 2, the reference labels used here were **not** re-reviewed by a second reader for this arm;
the original study's limitation (`not independent gold`) is inherited unchanged and is restated in any
report that cites these numbers.

---

## Amendment 1 (2026-10-14): arm D run, code change, and reading decisions

Recorded after the fact. Nothing below changes the frozen arm C design or any earlier number.

### 1. Arm D was dispatched after owner approval
§11 item 2 was "not yet approved". The owner then said "run it", which approves arm D (`D_classify1_req`,
753 calls). It followed the §6 staging gate: 9/9 schema-valid, build `scaledown/classify-1-20260928`,
0 retries. Full run: 753 calls, 0 failures, $0.14719 measured (cap $1.00).

### 2. Code change to the harness (uncommitted)
`jev_eval/run.py`: `state_for` now maps `D_classify1_req` to `row["state_with_requirement"]`, the same as
`B_req`. The docstring gained two lines for C and D. Nothing else in the harness changed. `analyze.py` was
also changed: the requirement-effect block now runs for both pairs (A→B and C→D). Pre-existing sections
were re-checked after the change. Only the new key `H3_stability.arm_sensitivity_C_vs_D` differs.

### 3. Tie rule
`analysis.json` (repeat-level) breaks ties by `Counter.most_common` order, which is first-seen order.
The unit-level reanalysis (`jev_eval/reanalyze_unit.py`) uses an explicit rule: a tie goes to critical iff
mean P(critical) ≥ 0.5. Both are reported. They differ by one unit on A_blind and D.

### 4. Credit reading (primary, chosen before the unit-level run)
- **Primary:** exact, `round(credit_score) == recorded level`.
- **Secondary:** top-1, `argmax(credit_probabilities) == recorded level`. Reported, not headlined.
- **Why:** `credit_score` is the expected level from the probability vector. The check passed on every
  ScaleDown call (max deviation 0.0000). For Jev the deviation is at most 0.01, which is rounding.
  The score is the schema's credit answer, so it is the primary reading.
- **What differs:** round(score) ≠ argmax on 22% of ScaleDown calls, versus 2–6% for Jev. That is why the
  top-1 and exact readings disagree for ScaleDown.

### 5. Unit-level reanalysis (`data/analysis_unit_level.json`)
Each unit contributes one value per metric (its repeats averaged). Intervals are percentile bootstraps
over units (10,000 resamples, seed 20261014). The same-unit differences use paired bootstraps.
- AUC is not recomputed. It needs one binary outcome per unit, and the repeat-level AUC was
  pseudo-replicated.
- Gate intervals rest on 20 units with 7 criticals. Percentile bootstrap undercovers at that n, so the
  gate intervals are descriptive.
- ECE is not paired across arms. Its intervals overlap for A_blind and C.

### 6. Status of the earlier claims
- **Retracted:** "genuinely better" on credit (top-1, Brier) and coherence as a ScaleDown win. See the
  unit-level results for what survives.
- **Not done:** the second reader for the 20 gate labels (AGENTS rule 2). That needs the owner, and the
  labels remain unreviewed. Agreement with them is not correctness.

### 7. Reproduce
```sh
python3 -m jev_eval.analyze            # repeat-level, unchanged numbers + arm_sensitivity_C_vs_D
python3 -m jev_eval.reanalyze_unit     # unit-level, bootstrap intervals, paired differences
```

---

## Amendment 2 (2026-10-15): governance breach, recorded

Arms C and D sent the case-timeline **matter text** (`data/units.jsonl`, matters leapfocus and vegavid) to a
**new third-party provider, ScaleDown**, via OpenRouter: 1,506 requests on 2026-10-13/14. `data/REPORT.md` (section
"Authorisation — stated precisely, and the gap named") already recorded that no matter-level permission existed for
sending this text to any provider and that **"no further private material should be transmitted on this basis."**

That section was not read before dispatch; the owner's approval ("sure", "run it") was for the test, and the
transmission question was never put to the owner. This contract's §3 note ("raw matter text stays out of git") was a
custody control and was wrongly treated as sufficient. This is the AGENTS rule 7 failure: the governing document set
was not read in full before acting.

Status: open, for the owner. No further matter text is sent to any provider until the owner gives matter-level
permission for that provider. Found on 2026-10-15 while preparing a Perplexity Decider arm on the same data; that
arm was **not** dispatched.
