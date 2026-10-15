# Legal fidelity test (T1, proposition support) — report, 2026-10-14

**Every number here is agreement with AI-constructed labels, reviewed blind by an AI reader. No human wrote or checked
any item (owner's choice).** That meets AGENTS rule 2 on independence; it does not establish that the labels are correct.
This is not legal accuracy, not real-world truth, and not legal criticality (contract §4).

## What ran

- **Contract:** `LEGAL-CONTRACT-v2.md` (amendments 2026-10-14 b–h, all before any Jev call), hashes in `CONTRACT-HASHES.txt`.
- **Source:** COLD Cases (Harvard LIL, CC0, CourtListener bulk-derived) @ `5d8d0d84…`, shards 11 and 9, federal circuits,
  published, 2000–2023. CourtListener REST was abandoned (50/hour, 125/day limits).
- **Fixture:** 120 passages + 19 reserve → Opus 5.5 writer (2 blinded calls, blinding verified from session logs) →
  mechanical decoys and plants → **65 pairs, 130 items** (33 dev / 32 test pairs), after drops by G3/G4/G1.
- **Model:** `typesafe/jev-1.13` requested; every response returned `typesafe/jev-1.13-20260917`.
- **Calls:** 390 requests (130 × 3), one attempt each, **0 failures, 0 retries**, measured **$0.0087** total
  ($0.000022/call), p50 latency 0.50 s. Caps were 720 requests / $1.00.

## Numbers (test half, predeclared, `analysis.json`)

| Metric | Jev | Majority | Lexical (threshold fit on dev) |
|---|---|---|---|
| AUC, unsupported score | **0.992** | — | ≈0.50 |
| All-item accuracy at 0.5 | **0.891** (57/64) | 0.500 | 0.500 |
| Unsupported caught | 25/32 | — | — |
| Supported wrongly flagged | **0/32** | — | — |
| No decision / flip rate | 0 / 0.000 | — | — |

Paired, Jev minus baseline, bootstrap over 32 source groups: accuracy vs majority **+0.39 [0.31, 0.45]**; vs lexical
**+0.39 [0.31, 0.45]**; AUC vs lexical **+0.49 [0.48, 0.51]**. All three: advantage demonstrated under this analysis.
Dev half, for information only: AUC 0.994, accuracy 0.924 (Jev was never tuned on dev).

Planted items caught, by subtype (dev + test, descriptive; small n):
reversed holding — grant 13/13, deny 11/12, affirm 4/5, reverse 2/2; misquote — negation removal 12/13,
negation insertion 11/13, **modal may↔must 0/7**.

## What survived

1. **Jev separates supported from unsupported claims almost perfectly by score** (AUC 0.99 on both halves) on paired
   items that differ by one word, where length, lexical overlap, negation presence and novel-word count carry no
   label information (G3 round 2, dev, all in [0.40, 0.60]).
2. **It never flagged a supported claim** (0/32 test, 0/33 dev).
3. **Repeats are identical in decision** (flip rate 0 on 130 items). The earlier case-timeline run had a verdict
   flip rate of 0.088, so this stability is specific to this short yes/no task, not a general property.

## What failed or was retracted

- **T3 (actor attribution) was rejected before any Jev call** by its own shortcut audit: swapping both party names
  reverses their order, so "same party first as in the passage" predicted the label 69% of the time. Not run.
- **Modal swaps (may ↔ must) were never caught: 0/7.** Real weakness on this fixture, small n.
- **Two planted test items are construction defects** ("could not not", my negation pattern missed a guard). Both
  were misses. Post-hoc sensitivity `analysis_v1b_sensitivity.json` (a new version, not predeclared) excludes them:
  accuracy 0.917, caught 25/30, AUC 0.994. The predeclared v1 numbers above stand as the result.
- **The 0.5 threshold under-uses the score.** The lowest supported item scored 0.86 and only 3 planted items scored
  above it, but 7 sat above 0.5. Choosing a better threshold from these results would be in-sample tuning, not
  qualification (AGENTS rule 6).

## What remains a hypothesis

**Main confound: internal incoherence.** Many planted claims contradict themselves as well as the passage, e.g.
"the trial court *refused* the government's motion to dismiss … *finding* SunRise showed no secured interest."
Jev may be detecting incoherent claims rather than checking them against the source.
- *Observed:* near-perfect separation.
- *Explanations:* (a) source fidelity checking; (b) claim-internal implausibility; (c) both.
- *What would distinguish them:* a **claim-only control**, i.e. the same 130 claims with the passage removed. If
  AUC stays near 0.99, the result is not about fidelity. **Run afterwards (frozen in `ARMS-v1.md`); see the addendum
  below: the claim-only AUC was 0.55, so the claim-internal explanation is not supported.**

## Reference quality

- G1 (GPT-6.1 Sol, blind, shuffled, no labels): **142/146 = 0.973** agreement with construction labels. All 4
  disagreements were genuine defects (a party named "Grant" turned into "Allow"; three uses of "denied" meaning "said
  it was untrue" turned into "refused"); those pairs and 4 boundary-defect pairs were dropped.
- Builder bugs found and fixed before any Jev call: case-insensitive header filter, swap capitalisation cue, possessive
  artifact, "sought for", month "May" → "Must", month check fooled by a second month. One bug ("could not not")
  survived to the run; see above.

## Reproduce

```sh
/tmp/legal-venv/bin/python -I jev_eval/legal_sample_cold.py data/legal/sources/passages.jsonl 11:<shard11> 9:<shard9>
python3 -m jev_eval.legal_build && python3 -m jev_eval.legal_g3
python3 -m jev_eval.legal_finalize && python3 -m jev_eval.legal_g3 items_final.jsonl g3-audit-final.json
python3 -m jev_eval.legal_run --pilot && python3 -m jev_eval.legal_run
python3 -m jev_eval.legal_analyze
```
Artifacts: `items_final.jsonl` (sha256 `736366b3…`), `results.jsonl`, `ledger.jsonl`, `receipts/`, `analysis.json`,
`g3-audit-round1.json`, `g3-audit-round2b.json`, `g3-audit-final.json`, `g1/g1-report.json`, `G4-BOUNDARY-CHECK.md`.

---

## Addendum 2026-10-14 — ARMS-v1: claim-only control and ScaleDown classify-1

Frozen before dispatch in `ARMS-v1.md` (sha256 `ca10640f…`), on owner authorisation for further testing. Same fixture,
question and scoring. 650 requests, **0 failures**, required builds on every response, **$0.0115** total.
Output: `analysis_arms_v1.json`.

| Test half | Jev, with passage | Jev, claim only | ScaleDown, with passage | ScaleDown, claim only |
|---|---|---|---|---|
| AUC, unsupported score | **0.992** | 0.548 | **0.954** | 0.447 |
| Accuracy at 0.5 | 0.891 | 0.500 | 0.828 | 0.500 |
| Unsupported caught | 25/32 | 32/32 | 21/32 | 32/32 |
| Supported wrongly flagged | 0/32 | 32/32 | 0/32 | 32/32 |
| Pairs ordered clean > planted | 32/32 | 10/32 (16 ties) | 32/32 | 12/32 |
| Cost per call | $0.0000222 | $0.0000167 | $0.0000192 | $0.0000141 |
| p50 latency | 0.50 s | 0.50 s | 0.57 s | 0.58 s |

**Q1 — does the result depend on the passage? Yes, for both models (predeclared reading: claim-only AUC ≤ 0.65).**
- Observed: without the passage, both models call every claim unsupported, and their scores do not separate the classes.
- Strength: ScaleDown's claim-only scores spread over 0.19–0.41 (28 distinct values) and still show no separation (clean
  mean 0.290, planted 0.297): strong evidence. Jev's sit at a floor (0.03–0.11, 9 distinct values): weaker evidence,
  because a floor leaves little room to show signal; its means are still equal (0.061 vs 0.056).
- Not excluded: a model could use claim-internal incoherence *only when* a passage is present. That would need claims
  that are internally coherent but contradict the passage, or an unrelated-passage control.

**Q2 — ScaleDown vs Jev on identical items (test, bootstrap over 32 source groups).**
- AUC: Jev minus ScaleDown **+0.038 [0.001, 0.082]**, Jev better under this analysis, by a small margin.
- Accuracy at 0.5: **+0.063 [0.000, 0.141]**, no demonstrated difference under this analysis.
- Both never flagged a supported claim. Both missed every modal swap (0/7 each, dev+test). ScaleDown also missed both
  "reverse" plants (0/2) and more negation insertions (9/13 vs Jev 11/13).
- Cost: on these short inputs ScaleDown is **14% cheaper per call** than Jev, unlike the case-timeline study, where it
  cost 2.96× Jev. The per-call cost gap depends on input shape, so it can't be read off list prices.

Every number remains agreement with AI-constructed, AI-reviewed labels.

---

## Addendum 2026-10-15 — ARMS-v2: Perplexity Decider V1.1 27B

Frozen before dispatch in `ARMS-v2.md` (sha256 `776cc264…`). Same fixture, question and scoring; same OpenRouter
Decisions endpoint (drop-in, no code change beyond the arm entry). 520 requests, **0 failures**, returned build
`perplexity/pplx-decider-v1.1-27b-20261006` on every response, **$0.0032** total. Output: `analysis_arms_v2.json`
(`analysis_arms_v1.json` is unchanged).

| Test half | Jev | ScaleDown classify-1 | **Decider V1.1** |
|---|---|---|---|
| AUC, unsupported score | 0.992 | 0.954 | **0.993** |
| Accuracy at 0.5 | 0.891 | 0.828 | **0.906** |
| Unsupported caught | 25/32 | 21/32 | 26/32 |
| Supported wrongly flagged | 0/32 | 0/32 | 0/32 |
| Claim-only AUC (no passage) | 0.548 | 0.447 | 0.400 |
| Cost per call (measured) | $0.0000222 | $0.0000192 | **$0.0000068** |
| p50 latency | 0.50 s | 0.57 s | 0.56 s |

**Q2, paired bootstrap over 32 source groups (test):**
- Jev minus Decider — AUC −0.002 [−0.018, 0.014]; accuracy −0.016 [−0.047, 0.000]: **no demonstrated difference.**
  The vendor's "beats Jev" claim is neither confirmed nor refuted on this fixture; with 32 pairs the interval
  cannot resolve a gap of the size the vendor reports.
- ScaleDown minus Decider — AUC −0.040 [−0.083, −0.002]: **Decider better**; accuracy −0.078 [−0.156, 0.000]: no
  demonstrated difference.

**Q1 (passage dependence): passage drives the result for Decider too** (claim-only AUC 0.40 ≤ 0.65).
- Observed extra: the claim-only AUC is **below chance**, 95% interval [0.33, 0.47] by group bootstrap. Without a
  passage Decider rates planted claims very slightly more supported (mean 0.027 vs 0.024; all scores 0.010–0.093).
- This points the opposite way to the main result, so it cannot explain it. Mechanism unknown; a per-subtype
  claim-only breakdown would be the first thing to check. Not claimed as a finding.

**Subtypes (dev + test, planted caught):** Decider grant 13/13, deny 12/12, affirm 5/5, reverse 2/2, negation removal
12/13, negation insertion 10/13, **modal 1/7**. All three models are weak on may ↔ must swaps (Jev 0/7, ScaleDown 0/7).

**Cost:** Decider is about **3.3× cheaper per call than Jev** here ($0.0000068 vs $0.0000222). Measured: it bills
**337 input tokens per call vs Jev's 528** (ScaleDown 479) for the same request, at **$0.020/M vs $0.042/M** (ScaleDown
$0.040/M). Both factors matter; list price alone would predict only 2.1×.

Every number remains agreement with AI-constructed, AI-reviewed labels.
