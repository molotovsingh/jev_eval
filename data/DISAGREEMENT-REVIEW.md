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
| `vegavid` R15 | 0.48–0.64 (straddles; flips in arm B) | **Candidate reviewer miss — Jev's reading is better supported** |
| `vegavid` E05 | 0.42–0.58 | **Jev over-flags; reviewer's reading better supported** |
| `leapfocus` FILE-0003 | 0.52–0.58 | Severity-line dispute, no new defect |
| `leapfocus` FILE-0004 | 0.53–0.55 | Severity-line dispute, no new defect |

---

## R15 — candidate reviewer miss (vegavid, relationship_qualifier_preservation)

**Recorded:** noncritical, credit 0.5. Reviewer rationale: the generated paraphrase is ambiguous about *which side* the outstanding-documentation request concerns, but the verbatim source quotation is retained alongside it and the message author is named, "so the intended side is recoverable; bounded clarity loss, not an established reversal."

**What Jev flagged:** the paraphrase attaches the outstanding-documentation request to the *recipient's* side, where the source attaches it to the *author's* side. That is a change of which party an obligation concerns.

**Why Jev's reading is better supported:** the reviewer's rationale rests on the retained verbatim quotation. CT-K2 in `RUBRIC.md` anticipates and rejects exactly that defence:

> *"Correct quotation elsewhere does not automatically cure a misleading generated paraphrase."*

Under CT-K1's third limb — *"which party/group an obligation concerns"* — the paraphrase shifts the obligation to the wrong group. The rubric does not offer a "the quote is right there" mitigation.

**Against Jev:** it is at its decision boundary. P(critical) straddles 0.5 (0.64 / 0.61 / 0.56 blind; 0.48 / 0.49 / 0.49 with the requirement text), so this is not a confident call. Jev's own credit answer for the unit is *partial* (≈1.15, mass 0.68 on the partial level), which agrees with the reviewer's 0.5 credit — the two Jev channels disagree with each other here.

**Disposition:** worth a lawyer's minute. This is the one disagreement where a defect the review bounded as a clarity loss may be a genuine role-reversal under the rubric's own wording.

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

1. **One candidate miss in twenty units.** The second-reader value proposition is real but thin at this sample size: 1 unit worth a human's eyes, at ~$0.005 per unit scanned.
2. **The two Jev channels split cleanly.** On all four, Jev's *credit* answer sided with the reviewer (partial credit) while its *verdict* said critical — including on the two where it also detected the right rule. This is the same verdict-versus-rule incoherence the aggregate analysis found (33% coherence).
3. **The rubric's own text is the tie-breaker, and it does not consistently favour either side.** R15's reviewer rationale is contradicted by CT-K2's last sentence; E05's is protected by CT-K1's carve-out. The rubric is a genuine arbiter here, which is a point in the capability's favour.
4. **One of the four is an artifact of grading one unit at a time** (E05), and it is the kind of artifact that will recur wherever the reviewer's standard depends on cross-unit context.
