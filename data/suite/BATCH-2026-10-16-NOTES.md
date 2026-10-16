# Decision-model batch 2 — run notes, 2026-10-16

Three models, 2,026 suite requests each, every request pinned to one host with OpenRouter provider routing
(`provider_routing` in `models.json`; every successful row was served by the pinned host). Every number is agreement
with the fixtures' labels, not correctness. Full table: `data/suite/LEADERBOARD.md`.

| Model (build, host) | Legal AUC / acc / modal | Gate req: agreement / caught / false crit | Credit exact | Failed | Cost |
|---|---|---|---|---|---|
| d1-ultra (`liquid/d1-ultra-20261015`, Liquid) | **1.000** / **0.984** / **4/7** | 0.60 / **4/7** / 3 → **candidate** | **0.850** | 0 | $0.224 |
| Drex v2.0 (`nace-ai/drex-v2.0-20261009`, DeepInfra) | 0.978 / 0.859 / 0/7 | 0.45 / 0/7 / 1 | 0.551 | **100** | $0.107 |
| Kev-4B hosted (`jaredpalmer/kev-4b-20260924`, SiliconFlow fp8) | 0.928 / 0.844 / 0/7 | 0.10 / 0/7 / 0 | 0.494 | 0 | $0.080 |

**d1-ultra.** Legal test AUC 1.000 [1.00, 1.00], 31/32 planted caught, 0 false alarms; dev half 0.994 with 1 false alarm,
so the test result is at the fixture's ceiling rather than an outlier. Claim-only AUC 0.513: passage-driven. First model
to catch most modal swaps (4/7; previous best 2/7). Paired vs d1: legal accuracy +0.094 [0.031, 0.172] and gate-req
credit exact +0.051 [0.009, 0.090], d1-ultra better; gate agreement +0.05 [−0.25, 0.35], no demonstrated difference.
Gate: a candidate under the frozen rule (4/7 > 2/7; agreement 0.60 ≥ Jev 1.13's 0.50), the second after Drex v1.5.
Catches are `relationship_qualifier_preservation` E01, E02, E03, E08 (one family, like every model's); false criticals
on factual_coverage M05, M13 and temporal_accuracy ACCEPTANCE-SCHEDULE. Without requirement text it falls to 0.20
agreement and says critical on 40% of calls: its gate behaviour depends on the requirement text.
Ceiling note: with one model at 1.000, `legal_t1_v1` can no longer separate the top models on AUC; a harder fixture
version is needed for that, not edits to this one.

**Drex v2.0.** All 100 failures are DeepInfra `429 Model busy, retry later` (capacity), recorded and not retried:
13 legal main (2 items left under 2 repeats, unscored), 3 claim-only, 40 gate blind (1 gate unit on 1 repeat), 44 gate req.
Paired vs v1.5: legal no demonstrated difference; gate-req credit exact −0.162 [−0.223, −0.097], v1.5 better; gate
agreement −0.15 [−0.45, 0.15], no demonstrated difference. The successor did not carry v1.5's gate candidacy.
Not distinguished: whether the 429-shaped missing data biases v2.0's numbers. A rerun at lower concurrency under a new
model id would test that.

**Kev-4B hosted fp8 vs local Q4_K_M.** No demonstrated difference anywhere: legal AUC +0.005 [−0.013, 0.023], gate
agreement −0.05 [−0.15, 0.00], credit +0.012 [−0.004, 0.032]. This answers the open question in KEV-4B-LOCAL-NOTES.md
at fp8: neither Q4 quantisation nor LM Studio serving explains the gate collapse. bf16 remains untested, but the
evidence now points to the 4B model itself.
