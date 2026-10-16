# Kev-4B (GGUF Q4_K_M, LM Studio, local) — run notes, 2026-10-15

Model entry `kev-4b-q4km-lmstudio` (weights sha256 `33ae6b18…`, pinned). Cost $0. Scorecards in
`data/suite/scorecards/*/kev-4b-q4km-lmstudio__*.json`. Every number is agreement with the fixture's labels.

| Fixture / mode | Result | Ops |
|---|---|---|
| legal_t1_v1 / main | AUC 0.923 [0.858, 0.982], accuracy 0.844, 0 false alarms | 390/390 ok, p50 1.07 s |
| legal_t1_v1 / claim_only | AUC 0.647 [0.553, 0.750] (borderline: passage dependence weaker than hosted models) | 130/130 ok |
| case_timeline_v1 / blind | gate 0.15 [0.00, 0.30], 0/7 criticals, credit exact 0.404 | 749/753 ok, p50 5.97 s |
| case_timeline_v1 / req | gate 0.15 [0.00, 0.30], 0/7 criticals, credit exact 0.486 | 747/753 ok, p50 6.17 s |

**Gate behaviour:** verdict "unresolved" on 85% of calls; mean verdict probabilities near uniform (critical 0.15,
noncritical 0.30, limitation 0.19–0.21, unresolved 0.34–0.35). Far below the always-noncritical baseline (0.65).

**Failures (10, recorded, not retried):** LM Studio 30 s engine timeout (7) and "context size has been exceeded" (3), all
on two long units (`leapfocus:source_fidelity_attribution:FILE-0001`, `FILE-0002`). Neither is a gate unit; both are
missing from credit scoring in the affected mode.

**Explanations not yet distinguished** (observed result above; candidates below):
1. The 4B model cannot do this five-question task.
2. Q4_K_M quantisation degrades it (bf16 untested).
3. LM Studio serving limits (context length loaded, 30 s timeout) — confirmed for the 10 failures; not shown to affect
   the other 1,496 answers.
Distinguishing evidence: the same run on bf16 weights via `kev.serve` (GPU), and an LM Studio run with a larger loaded
context. Kev's own card lists "fully automated decisions with legal … consequences" as out of scope.

## Update 2026-10-16: hosted fp8 comparison

`kev-4b-siliconflow-fp8` (same model, SiliconFlow, declared fp8) scores the same as this local Q4_K_M run on every metric
(no paired difference; see BATCH-2026-10-16-NOTES.md). Explanations 2 (Q4 quantisation) and 3 (LM Studio limits, beyond
the 10 recorded failures) are now unlikely at fp8; explanation 1 (the 4B model cannot do this task) is favoured.
bf16 is still untested.
