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
| **H2** | **Passes on the credit question, fails as an operational gate.** Confidence predicts its own correctness: AUC 0.64 (blind) / 0.82 (+requirement), ECE 0.043 / 0.073, monotone reliability. But the threshold trade is unusable: catching all 7 criticals requires reviewing 18 of 20 units. |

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

Both arms score **below** a model that answers `noncritical` unconditionally. Jev is also not merely permissive — it flags 4–5 units the review passed.

> **Power limitation.** The gate's discriminating population is **7 unique critical units**. These figures are counts, not rates; no percentage here should be quoted with a confidence interval narrower than ±30 points.

### H1b — credit reproduction (251 units × 3 repeats)

| Arm | Exact agreement | Always-full-credit baseline | Exact on the 20 non-full units |
|---|---|---|---|
| `A_blind` | 0.637 | 0.92 | 0.317 |
| `B_req` | 0.645 | 0.92 | 0.483 |

Jev systematically gives credit the review withheld: units `E01` and `E02` were recorded at **credit 0 (critical)** and Jev returned **full credit (1.0)** on all three repeats.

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

Jev's verdict agrees with its own three rule answers on only **33% (blind) / 37% (+requirement)** of calls. The verdict question is **not** a function of the rule questions. Integration consequence: read the `noul`s and compose the verdict yourself; do not consume the `choice` as a summary.

Composing the verdict as `max(rule p) > 0.5` raises critical recall to **6/7** — but agreement stays at 0.55, i.e. it becomes a trigger-happy detector, not a gate.

---

## H2 — calibration

### H2a — does confidence predict correctness?

Outcome = whether Jev's top credit level matches the recorded credit. Probability = Jev's mass on its chosen level.

| Arm | n | Top-1 accuracy | Mean confidence | Brier | AUC | ECE | Reliability 40–60 / 60–80 / 80–100% |
|---|---|---|---|---|---|---|---|
| `A_blind` | 753 | 0.665 | 0.683 | 0.469 | **0.640** | 0.043 | 0.531 / 0.656 / **0.849** |
| `B_req` | 753 | 0.663 | 0.726 | 0.386 | **0.817** | 0.073 | 0.313 / 0.641 / **0.914** |

**The probabilities are meaningful.** Reliability is monotone in both arms and ECE is low. A unit Jev reports at high confidence is genuinely more likely to be right, and confidence cleanly ranks right from wrong (AUC well above 0.5). This is the property that distinguishes it from a chat model dressed as a judge.

**Two caveats.**

1. **Good calibration is not good accuracy.** 92% of units are full credit; always answering "full credit" scores 0.92 accuracy (Brier 0.159) versus Jev's 0.665 (Brier 0.469). Jev's probabilities are honest about decisions that are frequently the wrong decision.
2. **Accuracy and calibration move in opposite directions with state.** Adding the requirement text *improves* AUC (0.64 → 0.82) and Brier (0.47 → 0.39) while leaving top-1 accuracy flat and raising ECE (0.043 → 0.073).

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

Adding the requirement paragraph changes the verdict on **17.1%** of units and the credit level on **23.9%**. These are ground-truth-free facts: any integration must pin the exact prompt, and any accuracy figure must be quoted with a ±5–9% self-inconsistency band.

---

## What this means for pi-lab

1. **Do not adopt Jev as the critical gate.** Its verdict is below the trivial baseline, its critical recall is 1–2 of 7, and its error direction is the dangerous one — it uses probabilities to confidently excuse the K1 actor/relationship losses that the catalogue's most severe rule exists to catch.
2. **The signal worth keeping is the `noul`, not the `choice`.** CT-K1 responded correctly on 5 of 7 criticals while the verdict overrode it. If anything is integrated, it is three calibrated rule probabilities plus a threshold composed in your code — never the built-in verdict.
3. **The calibration claim holds up on this data.** AUC 0.64–0.82 with monotone reliability is real discrimination, measured against your own hash-frozen judgments — a genuine, if narrow, answer to the catalogue's repeated *"not independently calibrated"* caveat, for the credit question only, not the gate. It is **not** the capability's first calibration work: `evals/CALIBRATION-DECISIONS.md` (CT-CAL-001/002) and `timeline-eval-calibration-01/packet.json` already exist. This is evidence submitted to that process, not a replacement for it — and CT-CAL-002 already rules against growing a chain of model validators.
4. **The 4 disagreements worth a human's eyes** are `E05`, `R15`, `FILE-0003`, `FILE-0004`: Jev calls these critical, the single unblinded review passed them. These have now been adjudicated against the source and the rubric's own text — see [`DISAGREEMENT-REVIEW.md`](DISAGREEMENT-REVIEW.md). Result: **one raises a ruling question rather than a finding** (`vegavid` R15 — a defect the review recorded and twice bounded, whose bounding leaves an interpretive gap in CT-K2), **one is Jev over-flagging** (`vegavid` E05, protected by CT-K1's peripheral-header carve-out), and **two are severity-line disputes** in which Jev found the same defect the review found and disagreed only about `critical` versus bounded. At ~$0.005/unit, a sweep like this can *nominate* contested anchors for the calibration ledger; it cannot settle them.
5. **Reopening 7 units is not depth; it is width.** The gate has 7 discriminating items. Deepening H1a requires *more labelled criticals*, i.e. new matter material or a re-review of passed units — which is a different cost class from this test.

## Limitations

- **Ground truth is one unblinded reviewer**, recorded as `"not independent gold"`. Every H1 number measures agreement with that reviewer, not accuracy. A Jev disagreement may mean Jev is right.
- **n = 20 unique labelled units, 7 criticals.** H1a is underpowered by construction; H2 is well powered only because the credit arm uses 251 units × 3 repeats.
- **4 of the 28 gate entries are not unit-shaped** (`legacy/2`, `legacy/3`, `legacy/4`, and one lineage limitation) — cross-cutting provenance/lineage limitations with no single unit. A per-unit grader cannot reproduce them by construction; they are excluded from every rate above and are the reason "28 entries" reduces to 20 units.
- **State construction is a design choice, not a neutral act.** Units with no linked generated fact (M05, M13 — both boilerplate) present as "source proposition absent", which Jev reads as loss; and the 17–24% arm sensitivity shows framing materially drives the answer.
- **4 duplicate legacy rows** re-judge units already labelled; they were collapsed to avoid double-counting.
- **Labels are keyed by uid, not by entry name.** An entry name is unique only within a case, so keying by name would silently collapse a same-named unit across cases. No collision exists in this corpus, but the analysis no longer depends on that being true.

## Reproduce

```sh
cd ~/projectless/jev_eval
python3 -m jev_eval.extract      # rebuilds data/units.jsonl + data/labels.jsonl (labels separated)
python3 -m jev_eval.run          # 1,506 calls, ~80 s, ~$0.10, appends data/results.jsonl, resumes
python3 -m jev_eval.analyze      # H1/H2/H3  -> data/analysis.json
python3 -m jev_eval.supplement   # composed verdict, baselines -> data/supplement.json
```

Receipts (one per call, with `state_sha256` and the full response) are in `data/receipts/<arm>/`. pi-lab was read-only throughout.
