# Jev × case-timeline critical gate — hypothesis test

**Date:** 2026-09-18 · **Model:** `typesafe/jev-1.13-20260917` (pinned; requested as `typesafe/jev-1.13`)
**Route:** OpenRouter Decisions API · **Calls:** 1,506 · **Cost:** $0.0973 · **Wall clock:** 78 s (8 workers)
**Evidence:** pi-lab `case-timeline` frozen artifacts, all 170 manifest-pinned inputs re-verified by sha256 before use. No new matter access, no writes into pi-lab.

---

## Hypotheses under test

- **H1** — Jev re-derives the capability's critical gate (CT-K1/K2/K3 + verdict) from source-vs-output text, above the majority-class baseline.
- **H2** — Jev's probabilities discriminate its own errors, so a threshold can separate auto-clear from human review.

## Verdict

| | Result |
|---|---|
| **H1** | **Fails.** Verdict agreement 0.45–0.50 against a 0.65 always-`noncritical` baseline. Critical recall **1/7** (blind) and **2/7** (+requirement). Credit reproduction 0.637–0.645 against a 0.92 always-full-credit baseline. |
| **H2** | **Discrimination holds only with the requirement text; calibration holds weakly; threshold utility fails.** AUC clustered by (matter, source): blind **0.644**, interval 0.5046–0.7085 under one resampling rule and 0.4999–0.7323 under the other — neither a justified confidence interval, so the blind-arm claim is **not established** — and **0.800 [0.702, 0.863]** with the requirement text. ECE's upper bound reaches 0.100; the multiclass Brier (0.468 / 0.385) beats a uniform guess (0.667) but loses to the constant "always full credit" (0.159); mean absolute credit error is **worse than the same constant** (0.375 vs 0.116 levels); and the threshold trade is unusable: no cutoff auto-clears more than 25% of the work without missing a critical. |

---

## Design

Two arms × 3 repeats × 251 rubric units = 1,506 single-call evaluations. Each call sends one unit's state and five questions (three `noul` for CT-K1/K2/K3 verbatim, one `choice` for the 4-way verdict, one `score` for rubric credit), so questions are judged independently and in parallel against the same state.

| Arm | State |
|---|---|
| `A_blind` | source quotations + the generated facts linked to the unit (primary) |
| `B_req` | the same, plus the rubric's `requirement` text (sensitivity) |

Labels were kept in a separate file from states so reviewer rationales could not leak into the prompt.

**The judged generation is `v032-secondpass-01/raw-output-1.json`** (profile `sol-none-original-to-v032/0.3.2`), confirmed by fact counts matching the manifest (vegavid 23/3, leapfocus 59/6; `run-01` holds only 48 facts for leapfocus).

---

## H1 — reproduction

### H1a — critical-gate verdict (20 unique labelled units; 28 entries collapse to 20 + 4 non-unit limitations)

| Arm | Agreement | Majority baseline | Critical recall | False criticals |
|---|---|---|---|---|
| `A_blind` | 0.45 | 0.65 | **1/7** | 4 |
| `B_req` | 0.50 | 0.65 | **2/7** | 5 |

The point estimate is below a model that answers `noncritical` unconditionally — but at 20 units that difference is **not established**: the bootstrap CI on agreement is [0.25, 0.65] and the majority baseline (0.65) sits on its upper edge. What the test establishes is the **absence of any evidence of gate competence**, not a demonstrated deficit. Jev is also not merely permissive — it flags 4–5 units the review passed.

> **Power limitation.** The gate's discriminating population is **7 unique critical units**. Every gate figure is a count, not a rate; the CI on agreement is 0.40 wide and the CI on critical recall is [0.0, 0.5]. Nothing here should be quoted as a rate. All unit-level figures and intervals are in `data/uncertainty.json`.

### H1b — credit reproduction (251 units × 3 repeats)

| Arm | Exact agreement | Always-full-credit baseline | Exact on the 20 non-full units |
|---|---|---|---|
| `A_blind` | 0.637 | 0.92 | 0.317 |
| `B_req` | 0.645 | 0.92 | 0.483 |

Jev gives credit the review withheld on the non-full-credit minority: units `E01` and `E02` were recorded at **credit 0 (critical)** and Jev returned **full credit (1.0)** on all three repeats.

**But the aggregate bias runs the other way, and this is the more important fact.** Jev's credit estimate is compressed toward the middle: its scores cluster around 1.4–1.6 on a 0–2 scale rather than landing on 2.0, so for the 92% of units the review scored at *full* credit, Jev's rounded level is usually **partial**. Signed bias is therefore **−0.23 credit levels** (blind) / **−0.27** (+requirement) — it **under**-credits in aggregate while over-crediting the zero-credit tail.

**Ordinal view, which exact-match accuracy hides — but read it against the right baseline.** 98.4% of units are within **one** level of the recorded credit, against **96.4%** for the constant "always full credit" answer — so on that measure Jev is barely ahead of a constant. On mean absolute error it is clearly behind: **0.375 levels for Jev versus 0.116 for the constant**, and its signed bias (−0.23) is twice the constant's (+0.12) in magnitude. Level closeness is therefore *not* evidence that Jev orders credit correctly; the trivial baseline almost matches it because with 92% of units at full credit, only a zero-versus-full error can exceed one level. **Ordering needs its own measurement, and it has one:** ranking units by Jev's continuous credit score separates full-credit from non-full-credit with **AUC 0.659 [0.544, 0.770]** blind and **0.843 [0.749, 0.926]** with the requirement text. So Jev carries real ordinal information — while its point prediction is worse than a constant. Both are true and exact-match accuracy shows neither.

### H1c — per-rule detail (the most diagnostic table)

| Unit | Recorded rule | Jev K1 | Jev K2 | Jev K3 | Composed |
|---|---|---|---|---|---|
| E01 | CT-K1 | **0.66** | 0.46 | 0.16 | critical |
| E02 | CT-K1 | **0.65** | 0.47 | 0.26 | critical |
| E03 | CT-K1 | **0.59** | 0.55 | 0.15 | critical |
| E04 | CT-K1 | **0.58** | 0.52 | 0.28 | critical |
| E08 | CT-K1 | **0.56** | 0.66 | 0.35 | critical |
| IO2-K06 | CT-K1 | 0.43 | **0.70** | 0.79 | critical |
| M12 | CT-K2 | 0.48 | 0.43 | 0.50 | noncritical |

**The single most useful finding in this study:** on 5 of the 7 recorded criticals, Jev's *rule-level* probability for the correct rule exceeds 0.5 — it perceives the defect — while its *verdict* answer says `noncritical`. The signal exists in the `noul` and is destroyed by the `choice`.

### H1d — internal coherence

**This 33% figure is much weaker evidence than it looks, and it should not be read as incoherence.** The two questions are not the same proposition: each `noul` asks whether a rule is **satisfied** — a question about existence alone — while the `choice` asks which of four **verdicts** applies, where `noncritical` ("a bounded deficiency whose essential meaning remains available") is a genuine alternative for the same underlying defect. The `noul` offers no such branch. A model that sees a defect and judges it bounded will therefore answer the `noul` yes and the verdict `noncritical`, and it would be answering coherently.

Two measurements support that reading. **The union bound is violated universally** — P(critical) is below the maximum rule probability on **20 of 20** units (mean 0.265 versus mean max-noul 0.575), so the verdict cannot be the union of the rule answers. And **the verdict is positively rank-correlated with the rule answers**: Spearman ρ = **0.679 on n = 20 units**, with the ratio P(critical)/max-noul averaging **0.42**.

**But the severity-discount reading is a mechanism hypothesis, not an established explanation.** Two reasons the earlier draft overstated it: the ratio **spans 0.08 to 0.77**, which is not near-constant, and ρ = 0.679 rests on **20 units** and carries a wide interval. What is established is that the verdict is not the union of the nouls and that it is not independent of them either. Why the gap takes the shape it does — a severity step, a prompt-specification difference, or both — is unresolved.

So the honest statement is: Jev detects rule violations and then filters them through a severity judgment, exactly as the reviewer does. The gate failure and the verdict-versus-rule gap are therefore **one phenomenon, not two**: the model draws the severity line in a different place. And the rubric specifies the rules in full while specifying the severity line not at all.

Composing the verdict as `max(rule p) > cut` was evaluated **from the existing receipts, exhaustively over every observed max-noul value** (14 distinct cuts, which is exhaustive over all real-valued cuts because the operating point only changes at observed values). Reported as a safety-gate trade-off rather than as agreement — agreement is not the objective when the failure mode is a missed critical:

| cut | review burden | criticals auto-cleared | false positives |
|---|---|---|---|
| 0.117 | 0.95 | **0/7** | 12 |
| 0.457 | 0.75 | **0/7** | 8 |
| 0.550 | 0.60 | 1/7 | 6 |
| 0.650 | 0.40 | 4/7 | 5 |
| 0.763 | 0.25 | 6/7 | 4 |
| 0.790 | 0.10 | **7/7** | 2 |

**Corrected summary:** no cutoff auto-clears more than **25%** of the work without missing at least one critical. The cheapest zero-miss point is cut = 0.4567, auto-clearing 5 of 20 units with 8 false positives; the next step up (cut = 0.5, strict) already misses 1 of 7. An earlier draft said zero misses costs a 95% review burden — that was the **top** row of the frontier rather than the minimum-burden zero-miss row, and it was wrong. **Cutoff convention:** a unit is flagged when `max(rule p) > cut` (strict, so a unit equal to the cut is auto-cleared); under an inclusive `>=` rule several rows clear one fewer unit while the cheapest zero-miss point stays at 25%. With 7 criticals the false-negative granularity is 1/7 = 0.143, so nothing here resolves below that.

**Two wording corrections owed.** The composition rule and its cut were chosen by looking at these units, which makes the result **optimistically selected on this corpus — not a mathematical upper bound on held-out performance**, as an earlier draft said. And "all cuts failed" should read **all enumerated cuts failed**; the enumeration is now complete over observed values, so that caveat is discharged, but it was not true of the four-cut sweep reported earlier.

---

## H2 — calibration

### H2a — does confidence predict correctness?

Outcome = whether Jev's top credit level matches the recorded credit. Probability = Jev's mass on its chosen level. **One observation per unique unit** (3 repeats collapsed to a unit-level majority and a mean distribution); intervals are cluster bootstraps over units, resampling a unit with its repeats intact, 4,000 iterations.

The pooled call-level figures (753 samples) are retained in `data/analysis.json` but should not be quoted: the three repeats belong to the same unit, so pooling them understates uncertainty. The unit-level figures are the ones to use.

| Arm | n units | Top-1 accuracy | AUC, unit-clustered | AUC, **matter+source-clustered** | Brier | ECE |
|---|---|---|---|---|---|---|
| `A_blind` | 251 | 0.641 | 0.685 [0.615, 0.752] | **0.644**, 0.5046–0.7085 / 0.4999–0.7323 | 0.468 | 0.035 [0.016, 0.100] |
| `B_req` | 251 | 0.653 | 0.834 [0.779, 0.886] | **0.800 [0.702, 0.863]** | 0.385 | 0.073 [0.042, 0.126] |
| always-full-credit | — | 0.920 | — | — | 0.159 | — |
| uniform guess | — | 0.333 | 0.500 | — | 0.667 | 0.000 |

**The right-hand AUC column is the one to use.** It widens the intervals and, in the blind arm, crosses chance.

**Discrimination, calibration and threshold utility are three different claims, and only two survive.**

- **Discrimination — holds only with the requirement text present, and that is the fragile part.** Clustered by unit, AUC excludes 0.5 in both arms (0.685 / 0.834). **Clustered by (matter, source) it stops being established in the blind arm:** the point estimate is 0.644, with 0.5046–0.7085 under union-dedup resampling and 0.4999–0.7323 under primary-cluster-only resampling. The union-dedup interval excludes 0.5 by 0.0046; the other includes it; and neither is a justified confidence interval because the dedup rule discards sampling multiplicity. So the blind-arm claim is **not established**, which is weaker than refuted. The requirement arm survives at **0.800 [0.702, 0.863]**. The defensible claim is therefore narrower than "the model's probabilities are informative": **adding the rubric requirement text is what makes them informative, and on the blind prompt the effect is not demonstrable.** A claim that holds in one arm and not the other, on the same units and the same questions, is a claim about the prompt rather than about the model.
- **Calibration is about confidence in the chosen answer, not about the answer.** The chosen answer is systematically biased low (see H1b). Jev can be well calibrated about its own accuracy and still wrong about the credit, because calibration measures whether its stated probability matches its hit rate, not whether the hit rate is acceptable.
- **Calibration — holds, weakly.** Note first that two different targets are reported and must not be conflated: **Brier is a multiclass proper score over the three credit levels**, while **ECE and the reliability table are top-1 confidence-versus-correctness**. Against the ignorance baselines on identical rows, Jev's multiclass Brier (0.468 blind / 0.385 +requirement) sits **between** them — **better than a uniform guess (0.667)** but **worse than the constant "always full credit" (0.159)**. ECE is low (0.035 blind) but its upper bound reaches 0.100. So under this class imbalance the honest reading is: the confidence number is not meaningless, and the probabilities are **not** usable as a decision input.
- **Threshold utility — fails.** See H2b. Discrimination without a usable operating point does not make a decision procedure.

**Good calibration is not good accuracy.** 92% of units are full credit; the top-1 accuracy CI [0.582, 0.701] is decisively below the 0.920 constant. The probabilities are honest about decisions that are frequently the wrong decision.

### H2b — threshold sweep on P(critical), the operational question

| Threshold | Auto-cleared | Criticals missed |
|---|---|---|
| 0.05 | 2/20 | 0/7 |
| 0.10 | 2/20 | 0/7 |
| 0.20 | 7/20 | 4/7 |
| 0.30 | 14/20 | 5/7 |
| 0.40 | 15/20 | 6/7 |
| 0.60 | 19/20 | **7/7** |

There is no usable operating point. Every threshold that auto-clears a meaningful fraction of units has already missed most of the criticals; catching all seven leaves a 90% human-review burden. **As a gate, Jev fails not because its probabilities are uninformative but because P(critical) is centred too low to separate the 7 criticals from the 13 others.**

---

## H3 — noise floor and framing sensitivity

| Arm | Verdict flip rate on identical input | Credit-level flip rate |
|---|---|---|
| `A_blind` | 8.8% | 4.8% |
| `B_req` | 4.8% | 6.0% |

Adding the requirement paragraph changes the verdict on **17.1%** of units and the credit level on **23.9%**. These are ground-truth-free facts, and an integration must pin the exact prompt. Note the framing precisely: these are **descriptive run-to-run and run-to-prompt instability on this corpus**. They are not a confidence interval, and they do not transfer as an error bar onto metrics that do not repeat — the credit and gate intervals in `data/uncertainty.json` are bootstrap intervals over units, computed separately and for a different purpose.

---

## What this means for pi-lab

1. **Do not adopt Jev as the critical gate.** Its verdict is below the trivial baseline, its critical recall is 1–2 of 7, and its error direction is the dangerous one — it uses probabilities to confidently excuse the K1 actor/relationship losses that the catalogue's most severe rule exists to catch.
2. **The signal worth keeping is the `noul`, not the `choice`.** CT-K1 responded correctly on 5 of 7 criticals while the verdict overrode it. **But be precise about what was measured:** the calibration evidence in this study is entirely about the **credit** question. Whether the three rule probabilities are *calibrated* was **not measured** — that would need a per-rule binary outcome for each unit, which exists only for the 7 units carrying a recorded rule. So: three rule probabilities whose *discrimination* is unmeasured and whose calibration is unmeasured, and no threshold composed in code was validated. The only supported statement is the ordering one — the rule answers tracked the recorded rule more often than the verdict tracked the recorded classification.
3. **The credit-confidence claim survives only in one form, and it is much narrower than first reported.** **AUC 0.800 [0.702, 0.863]** in the requirement arm, clustered by (matter, source); blind-arm point estimate **0.644**, with 0.5046–0.7085 under union-dedup resampling and 0.4999–0.7323 under primary-cluster-only resampling — so it is **not established** rather than refuted, since neither interval is a justified confidence interval. Measured against your own hash-frozen judgments, this is a genuine but narrow answer to the catalogue's *"not independently calibrated"* caveat — and it attributes the effect to the **prompt**, not the model. **Scope:** top-1 confidence on the **credit** question only, on **nine clusters drawn from two matters**, saying nothing about the gate and nothing about the rule probabilities. It is **not** the capability's first calibration work: `evals/CALIBRATION-DECISIONS.md` (CT-CAL-001/002) and `timeline-eval-calibration-01/packet.json` already exist. This is evidence submitted to that process, not a replacement for it — and CT-CAL-002 already rules against growing a chain of model validators.
4. **The 4 disagreements worth a human's eyes** are `E05`, `R15`, `FILE-0003`, `FILE-0004`: Jev calls these critical, the single unblinded review passed them. These have now been adjudicated against the source and the rubric's own text — see [`DISAGREEMENT-REVIEW.md`](DISAGREEMENT-REVIEW.md). Result: **one raises a ruling question rather than a finding** (`vegavid` R15 — a defect the review recorded and twice bounded, whose bounding leaves an interpretive gap in CT-K2), **one is Jev over-flagging** (`vegavid` E05, protected by CT-K1's peripheral-header carve-out), and **two are severity-line disputes** in which Jev found the same defect the review found and disagreed only about `critical` versus bounded. At ~$0.005/unit, a sweep like this can *nominate* contested anchors for the calibration ledger; it cannot settle them.
5. **Reopening 7 units is not depth; it is width.** The gate has 7 discriminating items. Deepening H1a requires *more labelled criticals*, i.e. new matter material or a re-review of passed units — which is a different cost class from this test.

## Limitations

- **Ground truth is one unblinded reviewer**, recorded as `"not independent gold"`. Every H1 number measures agreement with that reviewer, not accuracy. A Jev disagreement may mean Jev is right.
- **n = 20 unique labelled units, 7 criticals.** H1a is underpowered by construction; H2 is well powered only because the credit arm uses 251 units × 3 repeats.
- **4 of the 28 gate entries are not unit-shaped** (`legacy/2`, `legacy/3`, `legacy/4`, and one lineage limitation) — cross-cutting provenance/lineage limitations with no single unit. A per-unit grader cannot reproduce them by construction; they are excluded from every rate above and are the reason "28 entries" reduces to 20 units.
- **State construction is a design choice, not a neutral act.** Units with no linked generated fact (M05, M13 — both boilerplate) present as "source proposition absent", which Jev reads as loss; and the 17–24% arm sensitivity shows framing materially drives the answer.
- **4 duplicate legacy rows** re-judge units already labelled; they were collapsed to avoid double-counting.
- **Labels are keyed by uid, not by entry name.** An entry name is unique only within a case, so keying by name would silently collapse a same-named unit across cases. No collision exists in this corpus, but the analysis no longer depends on that being true.
- **Repeated calls are not independent samples.** The pooled 753-sample figures in `data/analysis.json` understate uncertainty; the unit-level figures and cluster-bootstrap intervals in `data/uncertainty.json` supersede them. Any figure quoted without a source file is unpinned.
- **Units are not independent either, and the first version of this correction was wrong too.** The 251 units derive from **nine (matter, source) clusters, drawn from two matters**, not six documents. Bare `FILE-nnn` handles are matter-local: `FILE-0001` exists in both matters, so keying by the bare handle merged three pairs of distinct documents and inflated the apparent cluster sizes. Corrected clusters are `leapfocus/0001` 59, `leapfocus/0002` 59, `vegavid/0003` 35, `vegavid/0001` 29, `leapfocus/0005` 25, `vegavid/0002` 22, `leapfocus/0006` 16, `leapfocus/0003` 10, `leapfocus/0004` 10. Memberships sum to **265 against 251 units** because 14 units cite two source blocks; the bootstrap therefore resamples clusters with replacement and takes the **deduplicated union** of their units, with a primary-cluster-only arm as a sensitivity check. **The dedup rule discards sampling multiplicity, so the resulting percentiles are not a justified confidence interval** — treat every interval in this repository as exploratory. Under this clustering the blind-arm point estimate is 0.644 with 0.5046–0.7085 (union-dedup) and 0.4999–0.7323 (primary-only); the blind-arm discrimination claim is withdrawn as **not established**.
- **Averaging repeats did not inflate the calibration.** Recomputing on the first repeat only — a single draw, no averaging — gives AUC 0.681 vs 0.685 blind, and 0.855 vs 0.834 with the requirement text. The units are too few for the averaged version to flatter the result.

## Provider spend and authorisation basis

**Spend scope.** $0.0973 across the 1,506 recorded calls (2,315,727 input tokens, mean $0.000065/call), reconciled 1:1 against 1,506 receipt files with no orphans. A separate ~$0.0002 across ~5 exploratory calls made before the runner existed is **unreceipted**, so total provider spend for the exercise is approximately **$0.0975**, not $0.0973. No call was made after the study closed.

**Authorisation — stated precisely, and the gap named.** The basis relied on was: the owner commissioned this test directly and explicitly; the API key used was the owner's own, already resident in a local `.env`; and pi-lab already routes external model calls through OpenRouter for legal research with source material in evidence.

**That basis is not sufficient on its own.** Read-only local access and a `.gitignore` boundary are custody controls on the *filesystem*; neither is a source- or provider-use authorisation. No matter-level permission for transmitting this specific matter text to OpenRouter, and thence to TypeSafe, and no provider retention or training-use basis for this trial, was separately identified or recorded before the calls were made. The relevant matter text is now known to have left the machine for a third-party provider under an alpha endpoint. This is recorded as an open governance gap for the owner to resolve; it is not resolved here, and no further private material should be transmitted on this basis.

## Reproduce

```sh
cd ~/projectless/jev_eval
python3 -m jev_eval.extract      # rebuilds data/units.jsonl + data/labels.jsonl (labels separated)
python3 -m jev_eval.run          # 1,506 calls, ~80 s, ~$0.10, appends data/results.jsonl, resumes
python3 -m jev_eval.analyze      # H1/H2/H3 (call-level; superseded for H2) -> data/analysis.json
python3 -m jev_eval.supplement   # composed verdict, baselines -> data/supplement.json
python3 -m jev_eval.uncertainty  # unit-level cluster bootstrap CIs -> data/uncertainty.json
python3 -m jev_eval.deep         # source-file clustering, composition errors, ordinal view -> data/deep.json
python3 -m jev_eval.inspect UID  # per-unit source/output/reviewer/Jev dump
```

Receipts (one per call, with `state_sha256` and the full response) are in `data/receipts/<arm>/` — 1,506 files for 1,506 calls. pi-lab was read-only throughout; no file in pi-lab or `~/.local/share/pi-lab` was modified, and no packet was emitted into pi-lab.
