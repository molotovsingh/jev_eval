# Frozen before dispatch: Perplexity Decider V1.1 27B arms (2026-10-15)

Owner request 2026-10-15: test `perplexity/pplx-decider-v1.1-27b` on OpenRouter with this fixture; further testing
pre-authorised by the owner on 2026-10-14. Fixture, question text and scoring unchanged
(`items_final.jsonl`, sha256 `736366b33277a5ff796e8c38195a7ac30487bd6543e0bd53cce170d29e9051b7`).

Pre-dispatch probe (1 synthetic request, not on the fixture): OpenRouter Decisions endpoint, HTTP 200, returned build
`perplexity/pplx-decider-v1.1-27b-20261006`, provider Perplexity, `noul` schema, $0.00000222. Listed price $0.02/M input,
$0 output. The vendor's model card claims it beats Jev by 3.5 points on the vendor's own "Decision Index"; that is a
vendor claim, not tested here.

| Arm | Model requested | Required returned build | State | Items × repeats | Requests |
|---|---|---|---|---|---|
| `decider_main` | `perplexity/pplx-decider-v1.1-27b` | `perplexity/pplx-decider-v1.1-27b-20261006` | passage + claim | 130 × 3 | 390 |
| `decider_claim_only` | same | same | claim only (`[not provided]` placeholder, as ARMS-v1) | 130 × 1 | 130 |

- `decider_main` runs a 9-request pilot first and stops on schema failure or build mismatch.
- One attempt per request; failures counted and receipted; dispatch stops on a build mismatch.
- **Caps (both arms together): 520 requests, $1.00 measured.**

Readings (test half), as in ARMS-v1:
- **Q1 (passage dependence):** claim-only AUC ≥ 0.90 → not evidence of fidelity checking; ≤ 0.65 → passage drives the
  result; between → mixed. Report the claim-only score spread (floor check), as done for Jev and ScaleDown.
- **Q2 (comparison), paired bootstrap over source groups, 10,000, seed 20261014:** primary **Jev minus Decider**
  (tests the vendor's "beats Jev" direction on this fixture); secondary **ScaleDown minus Decider**. Metrics: AUC and
  all-item accuracy at 0.5. Interval containing 0 → "no demonstrated difference under this analysis".
- Also reported: caught / false alarms, planted caught by subtype, flip rate, measured cost per call, p50 latency.

Every reading stays "agreement with AI-constructed, AI-reviewed labels".
