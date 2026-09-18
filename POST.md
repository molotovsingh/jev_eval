# The Model That Won't Write Anything

**TypeSafe's Jev answers questions instead of generating text. I ran 1,506 calls through it against a legal capability lab's acceptance gate. Its probabilities turned out to be real. Its judgment didn't.**

---

### What Jev is, and why it's odd

1. Jev is a model that never generates a sentence — it fills in an answer form instead.
2. You hand it a block of text (your "state") plus questions you wrote in advance, each typed as yes/no, pick-one, or position-on-a-scale.
3. It samples every answer in parallel in a single pass: ~100 ms end-to-end, $0.042 per million input tokens, output priced at zero.
4. It cannot return an out-of-schema value, so it can't emit malformed JSON or invent an answer outside the options you defined.
5. What it absolutely can do is confidently pick the *wrong* option — and that is the whole question I spent ten cents trying to answer.

---

## Why I had a real test sitting on disk

For the last while I've been working inside a legal capability lab. The discipline there is unusual: every capability has a **method**, an **evaluation**, a **rubric**, and a **frozen evidence trail** with SHA-256 hashes on every input. Nothing gets a score it didn't earn.

One of those capabilities is `case-timeline` — it turns a pile of case documents into a structured chronology. Its acceptance rule is a **critical gate**: three named failure rules (`CT-K1` material actor/relationship loss, `CT-K2` consequential meaning error, `CT-K3` temporal fabrication), plus a four-way verdict: `critical`, `noncritical`, `limitation`, `unresolved`.

The lab's own record says the same thing in package after package:

> *"hash-bound reviewed-judgment replay; fresh semantic grading not implemented"*
>
> *"reviews are Lab judgment, not independently calibrated"*

That is a **grader-shaped hole**. And Jev is a grader-shaped tool.

So: 251 rubric units, 20 of them carrying a recorded gate classification, 7 of them `critical`. Two arms (source-plus-output, and source-plus-output-plus-rubric-requirement), three repeats each, five questions per call.

**1,506 calls. $0.0973. 78 seconds.**

## Hypothesis 1: can it reproduce the gate? No.

| Arm | Agreement | Always-`noncritical` baseline | Critical recall |
|---|---|---|---|
| Source + output | 0.45 | 0.65 | **1 / 7** |
| + rubric requirement | 0.50 | 0.65 | **2 / 7** |

It scores *below* a model that answers "noncritical" unconditionally. And it isn't merely permissive — it also flagged four units the review had passed.

The credit-reproduction arm was worse: 0.637 exact agreement against a **0.92** always-full-credit baseline. On units the review scored at zero credit (critical), Jev returned **full credit on all three repeats**.

## The finding I didn't expect

Here's where it gets interesting.

On **five of the seven** recorded critical units, Jev's *rule-level* probability for the correct rule exceeded 0.5:

```
E01  K1 = 0.66   verdict: noncritical
E02  K1 = 0.65   verdict: noncritical
E03  K1 = 0.59   verdict: noncritical
E04  K1 = 0.58   verdict: noncritical
E08  K1 = 0.56   verdict: noncritical
```

It *perceives* the defect. Then its verdict question overrules it.

So I measured the coherence: **Jev's verdict agrees with its own three rule answers on 33% of calls.**

The verdict is not a function of the rule questions. They are independent draws against the same state — which is exactly what TypeSafe's architecture promises, and exactly why you must not treat the `choice` answer as a summary of the `noul`s. Read the rule probabilities. Compose the verdict in your own code.

Composing it that way lifts critical recall to 6/7 — but agreement stays at 0.55, i.e. it becomes a trigger-happy detector with no idea what to ignore. Not a gate.

## I got the calibration number wrong first

My first pass said Jev's probabilities were **anti-informative**: AUC of 0.44, reliability curve inverted, high confidence predicting *wrong* answers.

That was my bug. Recorded credit is on a 0/0.5/1 scale; Jev's score answer is on 0–2. I compared the wrong scales.

Corrected:

| Arm | Top-1 accuracy | Mean confidence | Brier | AUC | ECE | Reliability 60–80 / 80–100% |
|---|---|---|---|---|---|---|
| Source + output | 0.665 | 0.683 | 0.469 | **0.640** | 0.043 | 0.656 / **0.849** |
| + requirement | 0.663 | 0.726 | 0.386 | **0.817** | 0.073 | 0.641 / **0.914** |

The probabilities are **real**. Reliability is monotone. When Jev says it's confident, it is genuinely more likely to be right. AUC clearly above 0.5 — it can rank its own right answers above its own wrong ones. That is the property that separates a calibrated decision model from a language model wearing a probability costume.

**But good calibration is not good accuracy.** 92% of units are full credit. Always answering "full credit" scores 0.92 accuracy. Jev scores 0.665. Its probabilities are scrupulously honest about decisions that are frequently the wrong decision.

## And as a gate, it's unusable

Take Jev's own P(critical) and use it as a threshold:

| Threshold | Units auto-cleared | Criticals missed |
|---|---|---|
| 0.10 | 2 / 20 | 0 / 7 |
| 0.20 | 7 / 20 | **4 / 7** |
| 0.40 | 15 / 20 | **6 / 7** |
| 0.60 | 19 / 20 | **7 / 7** |

There is no operating point. Every threshold that auto-clears a meaningful share of the work has already missed most of the dangerous cases. Catching all seven leaves you reviewing 90% of units by hand — which is what you were doing before you bought the model.

## Two more numbers worth knowing

**It disagrees with itself.** Identical input, three calls: the verdict flips 4.8–8.8% of the time. Any accuracy figure carries a ±5–9% self-inconsistency band.

**It's prompt-fragile.** Adding the rubric's requirement paragraph — the same requirement, just present — changes the verdict on **17.1%** of units and the credit level on **23.9%**. Pin the exact prompt or your measurements are fiction.

## Then I read the four disagreements by hand

Four units where Jev said `critical` and the review passed them. This was the cheap, high-value part: ~$0.005 per unit scanned.

- **One unit worth a ruling, not a finding.** The paraphrase moved an outstanding-documentation request from the author's side to the recipient's — a change to *which party an obligation concerns*. The review recorded this defect and bounded it twice: it treats the referent as determinable from the full quoted source and the named author, so the paraphrase isn't misleading. But the lab's own rubric says CT-K2 does not let retained quotation *"automatically cure a misleading generated paraphrase."* The rubric doesn't settle whether a *determinable* ambiguity is inside or outside that sentence — which makes it a question for the lab's founder-ruling ledger, not a claim that the review missed something.
- **One Jev over-flag.** A communication-envelope loss that the rubric explicitly carves out: *"a missing Message-ID or peripheral header alone does not [qualify]."* Jev was wrong — and wrong *for a diagnosable reason*: the reviewer's line between this unit and the five it failed depends on knowing which parties were instructed and material. Cross-unit knowledge that grading one unit at a time cannot supply. That's my state design, not Jev's judgment.
- **Two severity disputes.** On both, Jev found *the same defect* the review found (its `K2` probability hit 0.83–0.86), and its credit answer matched the reviewer's. Only the critical-vs-bounded branch differed. No new findings.

One pattern held across all four: **Jev's credit channel sided with the reviewer; its verdict channel said critical.** Same incoherence, independently confirmed.

## What I'd actually do with it

**Don't adopt it as the gate.** Its verdict is below the trivial baseline, its critical recall is 1–2 of 7, and its error direction is the dangerous one — confidently excusing the category of loss your severest rule exists to catch.

**Do treat the `noul`s as a second reader.** One candidate finding per twenty units scanned, at half a cent a unit, run over units a human has already passed. That's a real, if thin, signal — and it's the only path in this dataset to a genuine second-opinion result.

**Do trust the calibration.** AUC 0.64–0.82 with monotone reliability, measured against hash-frozen human judgments, is the first calibrated number for the *credit question* in this capability. It is narrow, and it does not touch the gate. But it is a measurement submitted to the lab's existing calibration process — `CALIBRATION-DECISIONS.md` and `timeline-eval-calibration-01` already exist, and this is evidence for them, not a replacement for them.

## Limits, stated plainly

Ground truth is **one unblinded reviewer**, recorded in the lab's own files as *"not independent gold"*. Every reproduction number measures agreement with that reviewer, not accuracy. A Jev disagreement may mean Jev is right.

And the gate's discriminating population is **seven units**. These are counts, not rates. No percentage here should be quoted with a confidence interval narrower than ±30 points.

Deeper isn't available at this corpus size. Reopening seven units isn't depth — it's width. You'd need more labelled criticals, which means new matter material or a re-review of passed units. That's a different cost class entirely.

## By the numbers

```
1,506 calls · $0.0973 · 78 seconds · 8 workers
Model: typesafe/jev-1.13-20260917 (pinned, echo-verified per call)
251 rubric units × 2 arms × 3 repeats × 5 questions
170 manifest-pinned inputs re-verified by SHA-256 before use
Gate: agreement 0.45–0.50 vs 0.65 baseline · recall 1–2 of 7
Calibration: AUC 0.64–0.82 · ECE 0.043–0.073 · monotone reliability
Candidate findings: 1 per 20 units · ~$0.005 per unit
```

Two practical notes for anyone integrating. OpenRouter's published endpoint path for the Decisions API `404`s; the working one is `POST /api/alpha/decisions`. And the question schemas are asymmetrical in a way the docs don't tell you — `choice` takes a `criteria` **object**, `score` takes a `criteria` **array**. The Zod errors will name the offending field if you get it wrong, which is how I found out.

---

*A small, honest result: a model with genuinely well-calibrated probabilities, a verdict channel that contradicts its own reasoning a third of the time, and a hit rate just high enough to be worth half a cent a unit. The interesting part was never whether Jev could grade legal work. It's that its probabilities were trustworthy while its conclusions weren't — and those are separable, testable, and cheaper to check than to argue about.*
