# Decision-model batch — run notes, 2026-10-15

Four models, each 2,026 suite requests (legal main + claim_only, case-timeline blind + req), **0 failed**.
Every number is agreement with the fixtures' labels, not correctness. Builds pinned in `jev_eval/suite/models.json`.

| Model (build) | Legal AUC / acc | Claim-only AUC | Gate req: agreement / recall / false crit | Credit exact | Cost |
|---|---|---|---|---|---|
| Jev 1.14 (`typesafe/jev-1.14-20261014`) | **0.995 / 0.922** | 0.549 | 0.40 / 3/7 / 8 | 0.699 | $0.108 |
| Mercury Decide free (`inception/mercury-decide-20260930`) | 0.973 / **0.938** | 0.477 | **0.05** / 0/7 / 1 | 0.730 | $0 |
| Drex v1.5 (`nace-ai/drex-v1.5-20261009`, via DeepInfra) | 0.952 / 0.859 | 0.548 | 0.60 / **3/7** / 0 | 0.713 | $0.076 |
| LiquidAI d1 (`liquid/d1-20260930`) | 0.984 / 0.891 | **0.687** | 0.55 / 0/7 / 1 | 0.800 | $0.107 |

Reference points: Decider V1.1 legal 0.993/0.906, gate req 0.75, credit 0.845; Jev 1.13 legal 0.992/0.891, gate req 0.50.

Paired comparisons (suite `paired`, model minus Decider unless stated):
- Jev 1.14 vs Jev 1.13: legal AUC +0.003 [−0.003, 0.014] and gate agreement −0.10 [−0.30, 0.10] — no demonstrated
  difference; credit exact +0.053 [0.017, 0.090] favours 1.14. Jev 1.14 vs Decider on legal: no demonstrated difference.
- Decider remains better than Jev 1.14, Mercury and LiquidAI on gate agreement and credit exact (intervals exclude 0).
- Drex vs Decider: gate agreement −0.15 [−0.35, 0.05] (no demonstrated difference), credit −0.132 [−0.195, −0.064]
  (Decider better). Drex caught 3/7 criticals with 0 false criticals, the best recall/precision balance after Luna's
  5/7 with 10 false criticals.
- LiquidAI claim-only AUC 0.687 is above the 0.65 "passage-driven" line, so its legal result reads **mixed**:
  some signal is available from the claim alone. All other models in this batch read passage-driven.

Gate rule (agreement interval clears 0.65, or recall above Jev's best with no agreement loss): **none of the four qualifies**.

Observed only, mechanism untested: Mercury is near-best on single-question legal claims and near-worst on the
five-question gate; provider-reported token counts differ widely for identical states (Mercury 724/call, Drex 1,201,
LiquidAI 3,547, Decider 3,848 on gate req), so truncation or counting differences cannot be ruled out from usage alone.
Distinguishing evidence: a state-length ablation, or the providers' documented context handling.

---

## Correction 2026-10-15 (same day): Drex v1.5 meets the gate rule

The line above, "none of the four qualifies", is **wrong**. It was written without applying the rule's second clause.
Drex v1.5 with requirement text catches **3/7** criticals (above Jev's 2/7) at gate agreement **0.60**, no lower than
Jev 1.13's 0.50 on the same mode: a gate **candidate** under the frozen rule, the first model to meet it. The other three
remain no (Jev 1.14: 3/7 but agreement 0.40 < 0.50; Mercury and LiquidAI: 0/7). The rule is now applied in code by
`jev_eval/suite/leaderboard.py::gate_rule` and shown in `data/suite/LEADERBOARD.md`.

What the candidacy does and does not rest on:
- Margin is one unit. All three catches are `relationship_qualifier_preservation` E01–E03; every model's catches so far
  come from that one family.
- Paired Drex − Jev 1.13 (req): gate agreement +0.10 [−0.20, 0.40], no demonstrated difference; credit exact
  +0.068 [0.008, 0.129], Drex better. "No loss of agreement" holds as a point estimate, which is how the rule is written.
- Drex is still below the always-noncritical baseline on agreement (0.60 vs 0.65) and below always-full on credit
  (0.713 vs 0.920). Candidate is not qualified; more labelled criticals, from more than one family, would test it.
