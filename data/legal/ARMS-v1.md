# Frozen before dispatch: claim-only control and same-class model arms (2026-10-14)

Owner authorisation 2026-10-14: "i will allow more testing no approval needed". This file fixes the arms, caps and
interpretation rules **before any call**. Fixture, question text and scoring are unchanged from LEGAL-CONTRACT-v2
(`items_final.jsonl`, sha256 `736366b33277a5ff796e8c38195a7ac30487bd6543e0bd53cce170d29e9051b7`).

## Arms

| Arm | Model requested | Required returned build | State | Items × repeats | Requests |
|---|---|---|---|---|---|
| `jev_claim_only` | `typesafe/jev-1.13` | `typesafe/jev-1.13-20260917` | claim only (see below) | 130 × 1 | 130 |
| `scaledown_main` | `scaledown/classify-1` | `scaledown/classify-1-20260928` | passage + claim (as main run) | 130 × 3 | 390 |
| `scaledown_claim_only` | `scaledown/classify-1` | `scaledown/classify-1-20260928` | claim only | 130 × 1 | 130 |

- **Claim-only state:** the main template with the passage replaced by a fixed placeholder:
  `SOURCE PASSAGE:\n[not provided]\n\nCLAIM:\n{claim}`. Question text unchanged (verbatim from contract §3.3).
  One repeat, because the main Jev run had flip rate 0.000.
- **ScaleDown main** runs a 9-request pilot first (3 seeded items × 3) and stops on schema failure or build mismatch.
- One attempt per request (`max_retries=1`), failures counted and receipted, dispatch stops on a build mismatch.
- **Caps (all three arms together): 700 requests, $1.00 measured.** Separate ledgers per arm.

## Questions and predeclared readings

**Q1. Does Jev's main result depend on the passage?** Statistic: claim-only AUC (unsupported score) on the **test** half,
plus the share of test pairs whose clean item scores above its planted twin ("pair ordering"), with vs without the passage.
- Claim-only AUC **≥ 0.90** → the main result is **not** evidence of source-fidelity checking; the score is mostly claim-internal.
- Claim-only AUC **≤ 0.65** → the passage drives the result; the main result stands as fidelity checking on this fixture.
- Between → mixed; report both and do not claim either reading.

**Q2. How does ScaleDown classify-1 compare with Jev on the same items?** Same metrics as the main run (test half): AUC,
all-item accuracy at 0.5, caught / false alarms, flip rate, measured cost, p50 latency; paired bootstrap Jev minus ScaleDown
over source groups (10,000, seed 20261014). An interval containing 0 is "no demonstrated difference under this analysis".
Q1's rule is applied to ScaleDown's own claim-only arm in the same way.

Every reading stays "agreement with AI-constructed, AI-reviewed labels".
