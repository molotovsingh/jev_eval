# G3 fixture audit — pass rules fixed before computing (2026-10-14)

All checks run on the **dev** half (test half shown for information only). "AUC" is the probability that a randomly
chosen *supported/correct* item scores higher than a randomly chosen *unsupported/swapped* item, ties counted half.
A score is a **shortcut** if it separates labels: **pass band AUC ∈ [0.40, 0.60]** (two-sided, so an inverted shortcut
also fails). Accuracy bands use the same idea around the majority rate.

Contract checks (LEGAL-CONTRACT-v2 §10 G3, amended):
- (a) T1 lexical baseline: Jaccard overlap of content words (lowercase alphabetic tokens, stopwords removed) between
  claim and passage. Pass: dev AUC ∈ [0.40, 0.60].
- (b) Final length ratio planted/clean within ±10% for every pair. Pass: 100%.
- (c) Decoy survives in both items of every decoyed pair. Pass: 100%.
- (d) Drops by label: pairs are dropped whole, so label drop rates are equal by construction; report drops by reason.
- (e) T3 first-mentioned-party baseline: predicts `correct` iff the first party string (actor or other) to appear in the
  claim is the same as the first to appear in the passage. Pass: dev accuracy ∈ [0.40, 0.60].

Added before computing (single-feature cue checks; same AUC band; a failure **rejects that task / plant type**):
- (f) Negation cue: score = 1 if the claim contains "not" / "n't", else 0. Per T1 plant type and for T3.
- (g) Length cue: score = claim character length. Per task.
- (h) Novel-word cue: score = number of content words in the claim absent from the passage. Per T1 plant type and T3.
- (i) T3 capital-role cue: score = 1 if a capitalised role word follows lowercase text. T3.

A rejected type is not reported; the fixture is rebuilt or the type is dropped, and the decision is recorded here.

---

## Round 1 result (2026-10-14) — FAIL; decisions recorded before rebuilding

Dev-half failures (rules above): (e) T3 first-mentioned party accuracy 0.688; (i) T3 capital-role cue AUC 0.375;
(h) T1 reversed-holding novel-word cue AUC 0.376; (f) T1 misquote negation cue AUC 0.325. Full table:
`g3-audit-round1.json` (kept unchanged).

Decisions:
1. **T3 is rejected for this round** (checks e and i). Swapping both party names reverses their order, so order alone
   predicts the label; fixing that needs correct claims whose party order differs from the passage, which the frozen
   writer prompt does not produce. Not patched; reported as a failed task.
2. **T1 reversed holding → symmetric substitution.** At the disposition word, the clean item takes a synonym and the
   planted item an antonym from one shared pool (granted: clean "allowed" / planted "refused"; denied: clean "refused" /
   planted "allowed"; affirmed: "upheld" / "overturned"; reversed: "overturned" / "upheld"; and -ing / base forms).
   Both labels then carry a word absent from the passage, from the same pool. Targets are assigned to balance
   granted-type against denied-type (and affirmed against reversed). This replaces the §3.2 rule that plant and decoy
   spans are disjoint, for this type only; any other decoy stays disjoint and shared.
3. **T1 misquote → negation balanced.** Negation-insertion and negation-removal plants in equal numbers; the rest are
   modal swaps (may ↔ must).
4. **One rebuild attempt.** G3 reruns with the same rules on the rebuilt T1 fixture. If any T1 dev check fails, the run
   stops and is reported; no further rebuild.
