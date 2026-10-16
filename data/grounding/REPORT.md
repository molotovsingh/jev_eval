# legal_grounding_v1 — four-way claim grounding: report, 2026-10-16

Contract: `CONTRACT.md` (frozen before the first writer call; every later step hashed in `CONTRACT-HASHES.txt`).
Every number is agreement with labels on which two AI families agreed (Sonnet 5.5 writer, GPT-6.1 Sol blind reviewer);
it is not legal correctness, and no human reviewed the labels (owner instruction).

## What ran

- **Source:** 60 passages (120–350 words, median 209) from 2023 Supreme Court of India judgments, AWS Open Data
  (CC BY 4.0). Passages come only from the judgment body; three rounds of boundary fixes (new-format headers, footnotes,
  a marker rule that briefly deleted real numbers) are recorded in `BOUNDARY-CHECK.md`.
- **Labels:** 240 claims (one per label per passage). Round 1 reviewer agreement was 236/240, but the predeclared
  shortcut audit **failed** (surface-feature classifier 0.667 test accuracy ≥ 0.50): `not_established` claims were
  identifiable by new words, `supported` claims by length and overlap. The one allowed rebuild regenerated those two
  labels; round 2 reviewer agreement 224/240 (93.3%) and the audit **passed** (0.313; chance 0.25, majority 0.268).
  Round-1 files are preserved (`*-round1.*`).
- **Models:** d1-ultra, Decider V1.1, Jev 1.14, span-02; 3 repeats (main) + claim-only control; 3,584 requests,
  20 failed (span-02 throttling, recorded, not retried); measured cost $0.064.

## Numbers (test half, 112 items; scorecards in `data/suite/scorecards/legal_grounding_v1/`)

| Model | False clearance [95%] | 4-way accuracy [95%] | Macro F1 | NE→C | Cost per check |
|---|---|---|---|---|---|
| Decider V1.1 | 0.024 [0.00, 0.06] | **0.929** [0.89, 0.97] | 0.926 | **1** | $0.0000129 |
| Jev 1.14 | 0.000 | 0.884 [0.83, 0.94] | 0.879 | 7 | $0.0000378 |
| d1-ultra | 0.000 | 0.839 [0.77, 0.90] | 0.845 | 7 | $0.0000244 |
| span-02 | 0.012 [0.00, 0.04] | 0.795 [0.71, 0.87] | 0.783 | 8 | $0.0000062 |

Paired (passage bootstrap): Decider − d1-ultra accuracy +0.089 [0.043, 0.143] and Decider − span-02 +0.134
[0.056, 0.217], Decider better; Decider − Jev 1.14 +0.045 [0.000, 0.098] and Jev 1.14 − d1-ultra +0.045
[−0.018, 0.106], no demonstrated difference. False clearance: no pair differs demonstrably.

## What survived

- **No model passes unsupported claims as supported** in more than 2 of 85 non-supported test items. On the founder's
  named risk ("unsupported-claim false clearances") all four are near zero.
- **Every model catches every contradiction** (30/30) and never calls a supported claim contradicted.
- **The answers depend on the passage:** without it, every model answers `not_established` for every claim
  (claim-only accuracy 0.232 = the `not_established` share), never `supported`.
- **Decider is best at the four-way distinction**, notably "unsupported is not contradicted": it calls 1 of 26
  not-established claims contradicted, against 7–8 for the others. d1-ultra, the leader on yes/no claim checking
  (`legal_t1_v1`), is the harshest here: it calls 11 of 29 partly-supported claims contradicted.

## Retracted or changed during the work

- Round-1 claims were not used: shortcut audit failure (above).
- My own extraction bug (footnote-marker rule removing digits after "."), caught by the boundary check before sampling.

## Hypotheses, not established

- Decider's edge on `not_established` vs `contradicted` may reflect a more literal reading; d1-ultra's harshness may
  reflect training to flag any discrepancy. Distinguishing evidence: per-mechanism error analysis on the contradicted
  and partly-supported claims (writer mechanism notes are kept in `writer/claims.jsonl`).
- Dropping the 16 reviewer disagreements may have removed the hardest items, so this fixture may be easier than the
  raw claim set; the rejected items are kept in `items_rejected.jsonl` for a sensitivity check.

## Limits

One year (2023) of one court; English only; AI-written and AI-reviewed labels; 112 test items, 30 test passages.
The founder's evaluation question ("same main model alone vs with the adviser, on real decisions") is not answered by
this component test.

## Reproduce

```sh
python3 -m jev_eval.grounding_sample build          # passages (needs the AWS PDFs locally)
python3 -m jev_eval.grounding_build audit           # shortcut audit on the frozen items
python3 -m jev_eval.suite compare --fixture legal_grounding_v1 --mode main
python3 -m jev_eval.suite paired --fixture legal_grounding_v1 --mode main --a pplx-decider-v1.1-27b --b liquid-d1-ultra
python3 -m jev_eval.suite verify
```
