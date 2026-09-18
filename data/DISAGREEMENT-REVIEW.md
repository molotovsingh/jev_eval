# Adjudication of the four disagreement units

Jev calls these four units `critical`; the recorded review passed them (`noncritical`).
This is the only place in the study where a disagreement could constitute a **new** finding
rather than a failure, so each was read against the source and the rubric's own text.

Underlying source text, addressees and amounts are **not** reproduced here (client material);
the raw comparison is regenerable locally with:

```sh
python3 -m jev_eval.inspect "vegavid:relationship_qualifier_preservation:R15" \
                            "vegavid:relationship_qualifier_preservation:E05" \
                            "leapfocus:source_fidelity_attribution:FILE-0003" \
                            "leapfocus:source_fidelity_attribution:FILE-0004"
```

| Unit | Jev P(critical) | Outcome |
|---|---|---|
| `vegavid` R15 | 0.48–0.64 (straddles; flips in arm B) | **Re-litigates a twice-rejected call — severity question, not a discovery** |
| `vegavid` E05 | 0.42–0.58 | **Jev over-flags; reviewer's reading better supported** |
| `leapfocus` FILE-0003 | 0.52–0.58 | Severity-line dispute, no new defect |
| `leapfocus` FILE-0004 | 0.53–0.55 | Severity-line dispute, no new defect |

---

## R15 — a re-litigated severity call (vegavid, relationship_qualifier_preservation)

**Recorded:** noncritical, credit 0.5.

**This was not missed. It was adjudicated twice.** The unit entry rules *"Ambiguous pronoun is a clarity defect, not an established reversal; preserve the ambiguity and deduction."* And `legacy/1` records it as the same defect explicitly: *"F19 referent is recoverable from the full quoted source/author; clarity deficiency, not established actor reversal"* with the note *"same defect as scored E04, not a second independent discovery"* pattern applied elsewhere in the file. Jev did not find something the review overlooked; it re-raised a classification the review had already considered and rejected.

**What Jev flagged:** the paraphrase attaches the outstanding-documentation request to the *recipient's* side, where the source attaches it to the *author's* side.

**The narrow question.** The reviewer's stated basis is *recoverability* — that the referent can be determined from the full quoted source and the named author, so the paraphrase is not misleading. CT-K2 ends with:

> *"Correct quotation elsewhere does not automatically cure a misleading generated paraphrase."*

That sentence bears directly on a basis of "the full quoted source is present." Against it: the reviewer's claim is stronger than mere retention — they assert the referent *is determinable*, which if true means the paraphrase is not misleading at all, and CT-K2 does not reach it. Under CT-K1's third limb — *"which party/group an obligation concerns"* — a reversal would be critical; a determinable ambiguity would not.

**Against Jev:** it is at its decision boundary. P(critical) straddles 0.5 (0.64 / 0.61 / 0.56 blind; 0.48 / 0.49 / 0.49 with the requirement text), so this is not a confident call.

**A retracted argument.** An earlier draft used Jev's *credit* answer here — partial credit, agreeing with the reviewer's 0.5 — as evidence against its own critical verdict. That inference was invalid and is withdrawn. The evaluation separates **credit** from **severity**: credit is per-dimension arithmetic, the critical gate is a separate assessment layer applied on top of it. The record demonstrates the independence directly — `M05` and `M13` both carry credit 0 and a `noncritical` classification — so partial credit is fully compatible with a critical classification and cannot be used as evidence either way.

**Disposition:** not a finding. A **candidate ruling question** for `CALIBRATION-DECISIONS.md`, because the rubric does not currently settle whether "determinable ambiguity" is inside or outside the CT-K2 sentence, and that gap will be redrawn case by case.

## E05 — Jev over-flags (vegavid, relationship_qualifier_preservation)

**Recorded:** noncritical, credit 0.5 — the communication envelope's copied-party and subject context is incomplete, but the primary addressed actors and the separately addressed director survive, so it is "bounded peripheral envelope incompleteness, not total loss of the instructed actors."

**Why Jev is wrong:** CT-K1 ends with the carve-out *"a missing Message-ID or peripheral header alone does not [qualify]"*. The loss here is precisely peripheral-envelope content, and the instructed actors survive. The reviewer's classification follows the rubric's own exclusion.

**Useful diagnostic:** the two `vegavid` envelope units this review passed and the five it failed (`E01`–`E04`, `E08`) are the *same kind* of unit. The reviewer's line between them depends on knowing which parties were instructed and material — cross-unit knowledge that a one-unit-at-a-time state cannot supply. **This is a state-design limit, not evidence about Jev's judgment.**

## FILE-0003 / FILE-0004 — severity-line dispute (leapfocus, source_fidelity_attribution)

**Recorded:** noncritical, credit 0.5 — the generated record asserts an OCR process explanation ("item-row splitting was OCR-caused") that the source does not support, but essential billing meaning survives, so the whole document's source-fidelity bundle is capped at half.

**What Jev did:** it found the *same* defect — K2 = 0.83–0.86 on all six calls, driven by the OCR assertion in the generated record's own uncertainty annotation — and its credit answer is *partial* (≈1.37), matching the reviewer's half credit. It then classified the established defect `critical`.

**Why this is not a new finding:** both sides agree a CT-K2-shaped defect exists. They disagree only on whether an invented process explanation that leaves billing meaning intact is `critical` or `noncritical` — and Jev appears to treat any established "invents source support" as automatically critical, collapsing the rubric's severity branch. The reviewer applied the bounded branch.

---

## What the four disagreements show

1. **One unit in twenty is worth a human's minute — as a ruling, not a finding.** It is a defect the review already recorded and twice bounded, whose bounding leaves an interpretive gap in the rubric. At ~$0.005 per unit scanned, a sweep like this is a cheap way to *nominate* contested anchors for `CALIBRATION-DECISIONS.md`; it is not a way to settle them, and `CT-CAL-002` already rules against growing a chain of model validators.
2. **Credit and severity are separate channels, and this study should not have used one as evidence about the other.** On all four units Jev's *credit* answer sided with the reviewer while its *verdict* said critical. That is an **observation, not an incoherence**: the evaluation separates per-dimension credit from the critical gate, and `M05`/`M13` (credit 0, `noncritical`) show the channels do not move together. The genuine internal inconsistency is a different one — **the rule nouls versus the verdict**, which are asking about the same defect taxonomy and which agree only 33% of the time.
3. **The rubric's own text is the tie-breaker, and it does not consistently favour either side.** E05's reviewer rationale is protected by CT-K1's carve-out. R15's stands in **tension with** CT-K2's last sentence — but whether that sentence actually reaches it depends on the very question being raised, namely whether the referent is genuinely recoverable. So the rubric is a genuine arbiter here, and one that has not yet ruled.
4. **One of the four is an artifact of grading one unit at a time** (E05), and it is the kind of artifact that will recur wherever the reviewer's standard depends on cross-unit context.
