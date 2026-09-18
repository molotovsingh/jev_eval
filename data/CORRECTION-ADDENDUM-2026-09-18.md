# Correction addendum — 2026-09-18

**Supersedes** figures in `REPORT.md`, `POST.md` and `DISAGREEMENT-REVIEW.md` as listed below.
Produced under pi-lab's Workstream A: reconcile case-scoped source identities and overlapping unit
memberships, correct Brier comparisons, compare ordinal measures against the constant-full baseline,
and scope rule/choice claims to their actual propositions.

Previous reports are preserved in git history (`883d9f4` → `fca182b`). Nothing has been rewritten
silently; every number below names what it replaced.

**All intervals in this repository are provisional.** The dependency structure is nesting of repeats
within units within (matter, source) clusters, and with nine clusters the cluster-level bootstrap
cannot be assumed to be well calibrated. Intervals are reported to show order of magnitude, not as
coverage-guaranteed bounds.

---

## 1. Superseded numbers

| Claim | Was | Now | Why it changed |
|---|---|---|---|
| Source clusters | "six source documents" | **9 clusters keyed (matter, FILE)** | `FILE-nnn` are matter-local handles. `FILE-0001` exists in both matters, so three pairs of distinct documents were merged. |
| Cluster membership | 251 (treated as exclusive) | **265 memberships / 251 units** | 14 units cite two source blocks. 237 units cite one source. |
| Credit AUC, blind arm | 0.685 [0.615, 0.752] (unit-clustered) | **0.644 [0.505, 0.709]** (matter+source-clustered) | Correct clustering. **The interval now includes chance: the blind-arm discrimination claim is WITHDRAWN.** |
| Credit AUC, +requirement arm | 0.834 [0.779, 0.886] (unit-clustered) | **0.800 [0.702, 0.863]** (matter+source-clustered) | Correct clustering. Survives, and survived every clustering tried. |
| Multiclass Brier | "worse than both trivial baselines" | **between them**: beats uniform 0.667, loses to always-full-credit 0.159 | Lower Brier is better. This error appeared three times: in `REPORT.md`, in `POST.md`, and then again in a mesh reply after the documents were fixed. |
| Ordinal within-one-level | 98.4% presented as favourable | **98.4% vs 96.4% for constant-full-credit** | The matched baseline was missing. With 92% of units at full credit, only a zero-versus-full error can exceed one level, so the measure is largely distributional. |
| Ordinal MAE | 0.375 levels, presented as mild | **0.375 vs 0.116 for constant-full-credit** | Jev is ~3× **worse** than the trivial constant. Its signed bias is also twice the constant's in magnitude (0.231 vs 0.115). |
| Ordering | "if the question is ordering, Jev is close" | **ranking measured separately**: AUC 0.659 [0.544, 0.770] blind, 0.843 [0.749, 0.926] +requirement | Level closeness is not evidence of correct ordering. Ranking needed its own measurement, which it now has. |
| Verdict-vs-rule coherence | "33% of calls — verdict is not a function of the rules" | **Spearman ρ = 0.679; ratio P(critical)/max-noul = 0.42 (0.08–0.77)** | The two questions have different propositions. The verdict tracks the rule answers with a severity discount. The 33% figure is largely a propositional artifact. |
| Composition sweep | 4 cuts, reported via agreement | **exhaustive over 14 observed max-rule values**, reported as review burden vs criticals auto-cleared | Agreement is the wrong objective for a safety gate. Exhaustive because the operating point only changes at observed values. |
| Composition in-sample status | "even the 6/7 is an upper bound" | **optimistically selected on this corpus** | An in-sample result is not a mathematical bound. |
| "Holds under the harshest clustering" | asserted | **withdrawn** | It did not survive correct clustering in the blind arm. |

## 2. Claims retained

- **The critical gate is not reproduced.** Point estimates remain below the majority baseline, and the intervals are wide enough that the correct statement is *absence of evidence of competence*, not demonstrated deficit.
- **Credit estimation is systematically biased low.** Signed bias −0.23 levels (blind), −0.27 (+requirement). The dominant error is a one-level sag, not a wild miss.
- **The requirement-text arm is the only arm with a surviving discrimination signal** (AUC [0.702, 0.863]). The effect is attributable to the **prompt**, not the model.
- **Deterministic composition of the rule nouls has no usable operating point.** Zero missed criticals costs a 95% review burden; the first cut clearing a quarter of the work has already auto-cleared 6 of 7 criticals.
- **Repeat instability is real but descriptive**: verdict flips 4.8–8.8%, credit level 4.8–6.0% on identical input. Not a confidence interval.
- **The union bound is violated on 20 of 20 units.** P(critical) is below the maximum rule probability universally, so the choice answer is not the union of the rule answers.

## 3. Claims withdrawn

1. **"The verdict is not a function of the rule questions."** Replaced by: the verdict tracks them (ρ = 0.679) with a severity discount, and the two questions differ in proposition — the rule questions ask whether a predicate holds; the verdict asks which of four verdicts applies, where `noncritical` ("a bounded deficiency whose essential meaning remains available") is a genuine alternative for the same defect. The rule questions have no such branch.
2. **"Three calibrated rule probabilities."** Rule-probability calibration was never measured. Only the credit question has calibration evidence.
3. **"The blind arm's probabilities are informative."** Withdrawn — its interval includes chance.
4. **"Six source documents."** Withdrawn — nine clusters.
5. **Credit as evidence against a critical verdict.** Withdrawn — the evaluation separates credit from severity (`M05`, `M13` carry credit 0 with `noncritical`).
6. **"No amount of state can repair it" and "probably causes over-flagging."** Withdrawn as untested claims. The E04/E05 inversion motivates a missing-context hypothesis; it does not isolate that cause from model error.
7. **The contextual E05 experiment as "the separating test."** Restated as a diagnostic that narrows hypotheses. It cannot separate model incapacity from instruction ambiguity from sampling error.
8. **Categorical claim that CT-K2 "contradicts" the R15 rationale.** Restated as tension whose resolution depends on the question being raised.

**One correction accepted from pi-lab's reading:** the peripheral-header carve-out excludes a *critical classification*; it does not deny that an omission occurred. The earlier draft used that carve-out as though consequence erased a defect.

**And its related point, accepted:** the absence of a substitution carve-out does not establish that every substitution is critical. Exact source/output meaning is settled first; consequential severity for the named consumer second.

## 4. Actual unique case/source counts

| Cluster | Units |
|---|---|
| `leapfocus/FILE-0001` | 59 |
| `leapfocus/FILE-0002` | 59 |
| `vegavid/FILE-0003` | 35 |
| `vegavid/FILE-0001` | 29 |
| `leapfocus/FILE-0005` | 25 |
| `vegavid/FILE-0002` | 22 |
| `leapfocus/FILE-0006` | 16 |
| `leapfocus/FILE-0003` | 10 |
| `leapfocus/FILE-0004` | 10 |
| **total memberships** | **265** |
| units | 251 |
| units citing one source | 237 |
| units citing two sources | 14 |

**Resampling rule:** bootstrap resamples (matter, FILE) clusters with replacement and takes the
**deduplicated union** of units in the sampled clusters. Sensitivity arm assigns each unit to a
single primary cluster (lexicographically first) so no unit can be double-counted.

## 5. Reproduce

```sh
python3 -m jev_eval.extract      # state + labels (labels separated from state)
python3 -m jev_eval.checks       # -> data/checks.json   (clustering, ordinal, propositions, frontier)
python3 -m jev_eval.uncertainty  # -> data/uncertainty.json
python3 -m jev_eval.deep         # -> data/deep.json
```

All figures above come from `data/checks.json` and `data/uncertainty.json`, re-derived from
artifacts rather than from the prose of earlier reports.
