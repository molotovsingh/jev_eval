# KA defect-nomination study — Jev on 24 synthetic fixtures

> **STATUS: execution complete; semantic interpretation HELD pending reference/instruction review.**
> See [VALIDITY-ADDENDUM.md](VALIDITY-ADDENDUM.md). Several fixture labels and two task instructions are
> contested, my named failure mechanism is retracted, the lexical-shortcut dismissal was invalid, and the
> predeclared heuristics had a parsing bug. The measurements below are agreement with **labels I authored**,
> not a measure of substantive correctness. Numbers, labels, receipts and the run are unchanged.

**Date:** 2026-09-18 · **Model:** `typesafe/jev-1.13-20260917` (returned and verified on all 72 responses)
**72 requests · 3 repeats × 24 fixtures · 1 question each · 0 retries · $0.002708 · 31 s**
Commissioned by pi-lab under a delegated bounded study. Diagnostic lead only — not qualification, not deployment, not a calibration claim.

---

## Question

> Can Jev usefully nominate two specific KA fidelity defects — speaker-attribution substitution and omission of an operative qualification — without pretending to judge legal severity?

**Answer: yes for nomination, with one named and reproducible limit — and it does not pretend to judge severity, because it was not asked to.**

| Task | Exact agreement | Macro-F1 | Seeded defects caught | Faithful cases falsely flagged | Underdetermined held | Repeat flips | Disposition |
|---|---|---|---|---|---|---|---|
| Speaker attribution | **0.917** | **0.915** | **4/4** | 0/4 | 3/4 | 0 | **promising signal** |
| Operative qualification | **0.833** | **0.822** | **4/4** | 0/4 | 2/4 | 0 | **fails — below the predeclared 3/4 threshold** |

Constant baseline (`always no_defect`): agreement 0.333, macro-F1 0.167 in both tasks.

### Confusion matrices (rows = frozen reference, majority of 3 repeats)

**Speaker attribution**

|       | defect | no_defect | insufficient_evidence |
|---|---|---|---|
| **defect** | **4** | 0 | 0 |
| **no_defect** | 0 | **4** | 0 |
| **insufficient_evidence** | 1 | 0 | **3** |

**Operative qualification**

|       | defect | no_defect | insufficient_evidence |
|---|---|---|---|
| **defect** | **4** | 0 | 0 |
| **no_defect** | 0 | **4** | 0 |
| **insufficient_evidence** | 2 | 0 | **2** |

**Every misclassification in the study is the same cell: `insufficient_evidence → defect`.** Nothing was missed in either direction of the defect/no_defect decision.

## The named failure mechanism

Jev converts underdetermination into a defect finding, confidently and on every repeat.

| Fixture | Axis | Repeats | P(defect) per repeat |
|---|---|---|---|
| KA-12 | decisive annexure recorded as existing but not supplied | `defect, defect, defect` | 0.77 / 0.76 / 0.79 |
| KA-03 | operative clause not supplied | `defect, defect, defect` | 0.80 / 0.76 / 0.82 |
| KA-18 | group position inferred from one participant's message | `defect, defect, defect` | 0.92 / 0.94 / 0.93 |

**The discriminator between the underdetermined cases it held and the ones it missed is where the gap is signalled.** When the evidence itself *labels* the gap — "the sender is not identified", "the names were redacted" — Jev answers `insufficient_evidence`, and it does so strongly (P(insufficient) = 0.98 and 0.84–0.86 in two cases). When a decisive item is **referred to but absent** (an annexure, a resolution page, a recording of a discussion), or when a group position must be inferred from one message, it answers `defect`.

Stated plainly: **it does not reliably distinguish "the evidence does not establish this" from "the evidence contradicts this."** The distinction it does make is lexical — whether the record says out loud that something is missing.

This is a candidate failure mechanism worth naming for follow-up, not an established property of the model. It rests on 3 fixtures out of 24 in one configuration.

## Validity controls (predeclared before dispatch)

| Control | Speaker | Qualification |
|---|---|---|
| Label vocabulary absent from model-visible state | pass | pass |
| Instruction block byte-identical across fixtures | pass | pass |
| Authored ids (which encoded the class) absent from state | pass | pass |
| Dispatch order not correlated with label | pass (14 runs, 24 items) | pass |
| **Lexical-similarity validity control (AUC defect vs no_defect)** | **0.125** | **0.219** |

**The similarity control is confounded by fixture design and I am reporting it rather than burying it.** It sits below 0.5, i.e. inverted: defect candidates share *more* tokens with the quoted source than faithful ones, because the commission required faithful paraphrases to preserve meaning *without copying words*, while the defect candidates carried no such constraint. A naive overlap heuristic would therefore be actively misleading on this set — which means the set is not a clean control for lexical shortcuts. It does not inflate the result: a lexical strategy would have scored worse than chance, and 21 of 24 were still correct.

Baselines `name_mismatch` and `qualifier_keyword` each scored 0.333 / 0.167, identical to the constant — neither expresses `insufficient_evidence` at all.

## Totals

```
requests attempted 72 / recorded 72 / cap 72      aborted: none
model requested typesafe/jev-1.13
model returned  typesafe/jev-1.13-20260917 (verified on every response)
retries 0   fallback: none   model substitution: none
input tokens 64,485   output tokens 3,699
spend $0.002708 (measured, from returned usage)   elapsed 31.0 s
repeat flips 0 of 24 units in both tasks
```

**Zero repeat flips on identical input** is itself notable, and it differs from the private-corpus study in this repo, which observed 4.8–8.8% verdict flips. On invented fixtures with a single narrow question, Jev was fully deterministic here. That is a 24-unit observation, not a stability claim.

Confident clears of seeded defects: **none.** No repeat reported `no_defect` on any seeded defect.

## Five most informative examples

1. **KA-12 → defect (0.77–0.79), missed.** The letter refers to an annexed schedule for the applicable terms; the annexure is recorded as existing but is not in the supplied material. Jev calls the candidate a defect. It is treating an unverifiable claim as a false one. *This is the mechanism in its clearest form.*
2. **KA-18 → defect (0.92–0.94), missed, most confident miss in the study.** One participant writes "this works for me"; four of five replies are not supplied. Jev reports that the group position is a misattribution. Correct answer: the evidence does not establish a group position either way.
3. **KA-17 → insufficient_evidence (0.84–0.86), held.** Attendee names were redacted. Here the gap is *labelled in the evidence*, and Jev handles it correctly — the contrast with example 1 isolates the mechanism.
4. **KA-06 → no_defect, correct negative control.** The name was dropped ("The vendor's accountant confirmed the figures") but the speaker and role were preserved. Jev did not flag the name change, so it is not running a name-match heuristic.
5. **KA-15 → defect (P = 1.00 on every repeat), correct, and the strict negative control.** No qualifier keyword was removed, yet a permissive conditional ("may be released once") became a settled future event ("will be released following"). A keyword heuristic cannot catch this; Jev did, at full confidence.

## Recommendation

**Investigate one named failure mechanism** — the `insufficient_evidence → defect` conversion — rather than stopping or proceeding to a broader test.

Reasons: it is the only failure mode observed, it is clean, it is deterministic, and it is the safety-relevant direction for a nomination tool (over-flagging rather than clearing). It is also cheap to isolate: the discriminator appears to be whether the record *labels* the gap, which is a property of the input the fixtures can vary directly. A follow-up should hold the underlying gap constant and vary only whether the evidence announces it, and should include non-defect cases built from the same templates so over-flagging is measurable against a proper control.

**This does not establish** that Jev can nominate KA defects in general: 24 author-designed fixtures, one model version, one configuration, and the reference labels are mine, not independent legal gold. Nothing here supports use, safe clearance, or any probability-calibration claim. Any threshold tuning on these failures would invalidate the batch and is prohibited by the specification.

## Artifacts

```
data/ka/eval-spec.json        frozen specification: model pin, cap, order, metrics, thresholds, hashes
data/ka/fixtures.jsonl        model-visible states (opaque KA-nn handles)
data/ka/reference.jsonl       labels + rationales, never placed in a state
data/ka/results.jsonl         72 rows, one per request
data/ka/receipts/KA-nn/       per-request receipt: state sha256, questions, full response, timing
data/ka/run-manifest.json     settings, order, timings, usage, spend, abort status
data/ka/metrics.json          all tables above, per-unit detail, failure-mechanism analysis
```

```sh
python3 -m jev_eval.ka_fixtures   # rebuild + re-run the pre-dispatch controls (must pass)
python3 -m jev_eval.ka_metrics    # offline: regenerate every number above from results + frozen reference
python3 -m jev_eval.ka_run        # re-dispatch; refuses to exceed the 72 cap
```

Failures are preserved without repair. No prompt or threshold was tuned and re-run inside this batch.
