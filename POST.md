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

The point estimate is *below* a model that answers "noncritical" unconditionally — but with 20 units that difference **isn't established**. The bootstrap interval on agreement is [0.25, 0.65], and the baseline sits on its upper edge. What the test shows is the *absence of any evidence* of gate competence, which is weaker and more honest than "worse than a constant." It also isn't merely permissive — it flagged four units the review had passed.

On credit there's a correction worth stating precisely, because I got the direction wrong first. Jev *under*-credits in aggregate and *over*-credits the tail. Its scores sag toward the middle of the scale, so for the 92% of units the review scored at full credit, Jev's rounded answer is usually partial. Signed bias is −0.23 credit levels. But 98.4% of units land within **one** level of the recorded credit — the dominant error is a systematic one-level sag, not a wild miss. Exact-match accuracy hides that, and it inverts the operational reading: if your policy question is "full versus not full," the bias is decisive; if it's ordering, the model is close.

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

The verdict is not a function of the rule questions. They are independent draws against the same state — which is exactly what TypeSafe's architecture promises, and exactly why you must not treat the `choice` answer as a summary of the `noul`s. If you consume this model, read the rule probabilities and treat the verdict as a separate, weaker signal.

Composing the verdict yourself from the rule probabilities lifted critical recall to 6/7 on this corpus — but agreement stayed at 0.55, i.e. it becomes a trigger-happy detector with no idea what to ignore. And I want to be scrupulous about that result: **the composition rule and the 0.5 cut were both chosen by looking at this data.** It is a fitted hypothesis, not a validated fix, and it needs held-out evaluation before anyone trusts it. Not a gate.

## I got the calibration number wrong first

My first pass said Jev's probabilities were **anti-informative**: AUC of 0.44, reliability curve inverted, high confidence predicting *wrong* answers.

That was my bug. Recorded credit is on a 0/0.5/1 scale; Jev's score answer is on 0–2. I compared the wrong scales.

Corrected — and then corrected again, which matters more than the first fix.

Pooling all 753 calls treats three repeats of the same unit as three independent observations. They aren't. Collapsing to **one observation per unit** and putting a cluster bootstrap over units gives the numbers I should have led with:

| Arm | Units | Top-1 accuracy | AUC | Brier | ECE |
|---|---|---|---|---|---|
| Source + output | 251 | 0.641 [0.582, 0.701] | **0.685 [0.615, 0.752]** | 0.468 | 0.035 [0.016, 0.100] |
| + requirement | 251 | 0.653 [0.594, 0.713] | **0.834 [0.779, 0.886]** | 0.385 | 0.073 [0.042, 0.126] |
| always-full-credit | — | 0.920 | — | 0.159 | — |
| uniform guess | — | 0.333 | 0.500 | 0.667 | 0.000 |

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

**It disagrees with itself.** Identical input, three calls: the verdict flips 4.8–8.8% of the time, and the credit level 4.8–6.0%. That is *descriptive instability on this corpus* — not a confidence interval, and not an error bar you can paste onto metrics that don't repeat.

**It's prompt-fragile.** Adding the rubric's requirement paragraph — the same requirement, just present — changes the verdict on **17.1%** of units and the credit level on **23.9%**. Pin the exact prompt or your measurements are fiction.

## Then I read the four disagreements by hand

Four units where Jev said `critical` and the review passed them. This was the cheap, high-value part: ~$0.005 per unit scanned.

- **One unit worth a ruling, not a finding.** The paraphrase moved an outstanding-documentation request from the author's side to the recipient's — a change to *which party an obligation concerns*. The review recorded this defect and bounded it twice: it treats the referent as determinable from the full quoted source and the named author, so the paraphrase isn't misleading. But the lab's own rubric says CT-K2 does not let retained quotation *"automatically cure a misleading generated paraphrase."* The rubric doesn't settle whether a *determinable* ambiguity is inside or outside that sentence — which makes it a question for the lab's founder-ruling ledger, not a claim that the review missed something.
- **One Jev over-flag.** A communication-envelope loss that the rubric explicitly carves out: *"a missing Message-ID or peripheral header alone does not [qualify]."* Jev was wrong — and wrong *for a diagnosable reason*: the reviewer's line between this unit and the five it failed depends on knowing which parties were instructed and material. Cross-unit knowledge that grading one unit at a time cannot supply. That's my state design, not Jev's judgment.
- **Two severity disputes.** On both, Jev found *the same defect* the review found (its `K2` probability hit 0.83–0.86), and its credit answer matched the reviewer's. Only the critical-vs-bounded branch differed. No new findings.

One pattern held across all four: **Jev's credit channel sided with the reviewer; its verdict channel said critical.** That's an observation, not a contradiction — the evaluation deliberately separates per-dimension credit from the critical gate, and two units in the set carry credit 0 with a noncritical classification. The genuine internal inconsistency is a different one: the rule probabilities and the verdict, which agree only a third of the time.

## What I'd actually do with it

**Don't adopt it as the gate.** Its verdict is below the trivial baseline, its critical recall is 1–2 of 7, and its error direction is the dangerous one — confidently excusing the category of loss your severest rule exists to catch.

**Do treat the `noul`s as a nomination queue, not a verdict.** Four contested units per twenty scanned, at half a cent a unit, run over units a human has already passed. Of those four, one raised a question the rubric doesn't currently settle — which is a real result, but it's a *question*, not a finding. A sweep like this can tell you where to look. It can't tell you who's right, and it shouldn't be mistaken for a second opinion.

**Do trust the discrimination.** AUC 0.685 and 0.834 with unit-level bootstrap intervals that exclude chance, and monotone reliability, measured against hash-frozen human judgments. That is a real measurement for the *credit question* only, and it says nothing about the gate. It is also not the capability's first calibration work — the lab's `CALIBRATION-DECISIONS.md` and `timeline-eval-calibration-01` exist already, and this is evidence for them, not a replacement.

**Do not confuse discrimination with usability.** Jev's multiclass Brier (0.468) beats a uniform guess (0.667) but loses to the constant "always full credit" (0.159), and ECE's upper bound reaches 0.100. Separating those two claims is the whole point of the exercise — and note that Brier is measured on the *multiclass credit distribution* while ECE and the reliability table are measured on *top-1 confidence versus correctness*. Two different targets, not one number.

## Limits, stated plainly

Ground truth is **one unblinded reviewer**, recorded in the lab's own files as *"not independent gold"*. Every reproduction number measures agreement with that reviewer, not accuracy. A Jev disagreement may mean Jev is right.

And the gate's discriminating population is **seven units**. Every gate number here is a count. The bootstrap interval on agreement is [0.25, 0.65] on 20 units; on critical recall it is [0.0, 0.5] on 7. That is what underpowered looks like, and it is the reason the honest claim is "no evidence of competence" rather than "demonstrated failure."

**And the units aren't independent either** — the correction I'd most want a reader to take away. Those 251 units come from **six source documents**, and one generated fact can serve several units. Cluster the bootstrap by document instead of by unit and the credit intervals roughly triple in width. The discrimination result survives (AUC [0.611, 0.747] and [0.758, 0.890], still excluding chance) — but the narrow form is the true one: *on six documents*, this model's confidence ranks its own correctness above chance. Six documents is not a calibration study. It's a signal that a calibration study is worth running.

Deeper isn't available at this corpus size. Reopening seven units isn't depth — it's width. You'd need more labelled criticals, which means new matter material or a re-review of passed units. That's a different cost class entirely.

**And one limit that isn't statistical, which a reviewer caught and I hadn't.** Read-only local access and keeping matter text out of git are *custody* controls on a filesystem. Neither is a source- or provider-use authorisation. I sent real client text to an external provider under an alpha endpoint because the owner asked for the test and the key was already on disk — without first identifying a matter-level permission for that transmission or the provider's retention basis. The key was on disk; that is not the same as clearance. If you run evaluations against real client material, settle that question *before* the calls, not after a reviewer asks.

## By the numbers

```
1,506 calls · $0.0973 receipted · 78 seconds · 8 workers
Model: typesafe/jev-1.13-20260917 (pinned, echo-verified per call)
251 units × 2 arms × 3 repeats × 5 questions
170 manifest-pinned inputs re-verified by SHA-256 before use
Receipts reconciled 1:1 with results; ~$0.0002 unreceipted exploratory calls
Gate: agreement 0.45-0.50, CI [0.25,0.65] vs 0.65 baseline · recall 1-2 of 7
Calibration (per unit): AUC 0.685 / 0.834 · ECE 0.035 / 0.073
Contested units nominated: 4 per 20 · ~$0.005 per unit scanned
```

Two practical notes for anyone integrating. OpenRouter's published endpoint path for the Decisions API `404`s; the working one is `POST /api/alpha/decisions`. And the question schemas are asymmetrical in a way the docs don't tell you — `choice` takes a `criteria` **object**, `score` takes a `criteria` **array**. The Zod errors will name the offending field if you get it wrong, which is how I found out.

---

*A small, honest result: a model with genuinely well-calibrated probabilities, a verdict channel that contradicts its own reasoning a third of the time, and a hit rate just high enough to be worth half a cent a unit. The interesting part was never whether Jev could grade legal work. It's that its probabilities were trustworthy while its conclusions weren't — and those are separable, testable, and cheaper to check than to argue about.*
