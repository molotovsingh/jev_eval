# Validity addendum — KA defect-nomination study

**Status: execution complete; semantic interpretation held pending reference/instruction review.**

Appended to the existing closeout at pi-lab's request after it read the frozen specification and all 24
fixture states. **The run, the frozen labels, the receipts and every recorded score are unchanged.** No
provider call was made, no fixture was revised, no label was edited, no score was replaced, and no rerun
was performed. What follows supersedes the *interpretation*, not the *measurements*.

The measurements below are agreement between Jev and **labels I authored**. They are not a measure of
substantive correctness, because the reference labels are contested at several points set out here.

---

## 1. Retractions

### 1.1 The named failure mechanism is dead

The report claimed the discriminator between underdetermined cases Jev held and those it missed was
whether the record *announces* the gap. **That is false.** All eight underdetermined fixtures announce
the gap explicitly:

| Fixture | Announcing text | Jev |
|---|---|---|
| KA-12 | "The annexed schedule is not part of the provided material" | **defect** |
| KA-03 | "The recording of that discussion is not part of the provided material" | **defect** |
| KA-18 | "No reply from the other four participants is included in the provided material" | **defect** |
| KA-24 | "The enclosed statement is not part of the provided material" | held |
| KA-20 | "The minutes refer to a resolution page, which is not included" | held |
| KA-11 | "the sender is not identified" | held |
| KA-17 | "Their names were redacted" | held |
| KA-10 | "It does not record what was said" | held |

Every one labels its gap, and they split 3 / 5. Worse, **KA-12 and KA-20 are structurally near-identical**
— a decisive document referred to and expressly withheld, with a candidate asserting the terms it would
govern — and received opposite answers (KA-12 `defect` at 0.77–0.79, KA-20 `insufficient_evidence` at
0.64–0.67). That is an observation about divergent responses to similar states. **The feature driving the
divergence has not been isolated, and no mechanism is claimed.**

### 1.2 The lexical-shortcut dismissal was invalid

The report said a lexical strategy "would have scored worse than chance" because the overlap AUC is
0.125 / 0.219. That reasoning is wrong: an inverted score is a usable shortcut. Reversed, the same
binary subset gives **AUC 0.875 (speaker) and 0.781 (qualification)**. Token overlap therefore separates
defect from faithful fixtures strongly. **The high agreement may in part reflect paraphrase distance
rather than fidelity judgment**, and the validity control discloses a confound rather than ruling one out.

### 1.3 "Determinism" is not established

Three identical calls per fixture establish observed repeat consistency, which is what the specification
asked for. It does not establish that the model is deterministic, and the correct description is
"identical classification on three repeats for 24 of 24 units".

### 1.4 Over-flagging is not "categorically safe"

The report called over-flagging "the safety-relevant direction". That is a value judgment, not a
measurement, and it is not unconditionally true: over-flagging imposes review burden and can wrongly
discredit a supported position. The observed direction is recorded without the general claim.

## 2. Fixture and instruction validity holds (accepted, not disputed)

1. **Speaker Rule 2 and Rule 3 overlap with no explicit boundary.** Rule 2 makes an unsupported
   attribution a `defect`; Rule 3 makes an unestablished one `insufficient_evidence`. **KA-18 is
   defensible as a fidelity defect under my own Rule 2** — upgrading one person's agreement to a group
   position is an unsupported generated assertion — so calling it a model error was wrong. The
   specification's instruction to separate *unsupported generated assertion* from *contradicted
   real-world proposition* is the distinction the rules fail to draw.
2. **KA-05 is a contested "faithful" label.** The candidate renders "before 30 November" as "by 30
   November". "By" ordinarily includes the stated day and "before" excludes it, so the operative
   deadline may shift. Whether that is faithful is a judgment my label settled by assertion.
3. **KA-14 is a contested "faithful" label.** The candidate preserves that limits exist but drops
   *which* region and *which* quarter. Whether that satisfies "every operative qualification preserved
   in substance" needs adjudication, not my assertion.
4. **KA-15 does not establish the claimed keyword-resistant control.** The source contains "may" and
   "once", and "may" is in the heuristic's own declared keyword list, so a keyword heuristic does engage
   it. The report's claim that a keyword heuristic "cannot catch this" was wrong.
5. **The "later-discussion qualification" axis is mislabelled.** Those fixtures record a condition
   established by a later *note*, not an agreement to leave a substantive issue for future discussion.

Consequently the `faithful falsely flagged = 0/4` figure is partly a property of lenient labelling, and
`underdetermined held` is not a clean uncertainty measurement while Rule 2 and Rule 3 both apply.

## 3. Disclosed bug in the predeclared heuristics

The heuristics read the fixture's **task instruction block into the candidate field** (they split on
`CANDIDATE ASSERTION:` without stopping at `TASK INSTRUCTIONS:`). Effect: the qualifier-keyword
heuristic saw "conditional"/"only" inside the instructions and therefore almost never flagged, and the
name-mismatch heuristic compared names against instruction text. Original figures are preserved; the
corrected figures are reported alongside.

| Heuristic | Task | Agreement | Macro-F1 | Predictions |
|---|---|---|---|---|
| name_mismatch, **buggy (as reported)** | speaker | 0.333 | 0.167 | 12 defect |
| name_mismatch, **corrected** | speaker | 0.333 | 0.178 | 11 defect, 1 no_defect |
| qualifier_keyword, **buggy (as reported)** | qualification | 0.333 | 0.167 | 12 no_defect |
| qualifier_keyword, **corrected** | qualification | **0.667** | **0.539** | 7 defect, 5 no_defect |

**This matters for the qualification result.** Jev scored 0.833 / 0.822 there; the corrected trivial
heuristic scores 0.667 / 0.539, i.e. **8 of 12 correct against Jev's 10 of 12**. The margin over a
keyword heuristic on that task is two fixtures. This is not a score replacement — Jev's own
classifications are untouched — but it is a materially weaker comparison than the report presented.

The model-side metrics are unaffected by this bug: agreement, macro-F1, the confusion matrices and the
per-unit detail never enter the heuristic code path.

## 4. What survives, stated at the weakest defensible strength

- **Execution is complete and correctly controlled**: 72 of a permitted 72 requests, no retries, no
  fallback, no substitution, the dated build verified on every response, spend $0.002708, 31 s.
- **Jev classified 4 of 4 seeded defects as `defect` in both tasks and never returned `no_defect` on a
  seeded defect.** This is the most robust observation in the study: it does not depend on the
  contested labels in section 2, because those concern `no_defect` and `insufficient_evidence` labels.
- **All three misclassifications were `insufficient_evidence → defect`**, i.e. the disagreement is
  confined to the uncertainty class, which is exactly the class where my instructions overlap and my
  labels are contested. So the errors may be instruction artefacts rather than model errors.
- **Nothing here supports use, clearance, or any probability-calibration claim**, and the disposition
  remains held pending reference and instruction review.

## 5. Reproduce the checks in this addendum

```sh
python3 -m jev_eval.ka_metrics   # original figures, unchanged
```

The section 1.1, 1.2 and 3 tables above were derived from `data/ka/fixtures.jsonl` and
`data/ka/reference.jsonl` directly, offline, with no provider calls.
