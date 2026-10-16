# Frozen contract: Perplexity Decider V1.1 27B on the case-timeline gate (2026-10-15)

## Owner authorisation (verbatim)

2026-10-15, owner: **"i have zero privacy concern for research"** — given in reply to the explicit question whether
case-timeline matter text (matters leapfocus and vegavid) may be sent to Perplexity via OpenRouter. Recorded as the
owner's research-use authorisation for this provider. It is the owner's decision; this file does not assess client
confidentiality obligations. It also bears on the open gap recorded in `data/REPORT.md` and
`SCALEDOWN-ARM-CONTRACT.md` Amendment 2, which the owner resolves, not this file.

## Design (inherits `SCALEDOWN-ARM-CONTRACT.md` unchanged except the model)

| Item | Value |
|---|---|
| Arms | `E_decider` — blind state (as `A_blind`); `F_decider_req` — state + requirement text (as `B_req`) |
| Model requested | `perplexity/pplx-decider-v1.1-27b`; required returned build `perplexity/pplx-decider-v1.1-27b-20261006` |
| Units / repeats | all 251 frozen units × 3 repeats = 753 calls per arm, 1,506 total |
| Questions, labels | unchanged (`jev_client.build_questions`, frozen CT-K1–3, verdict, credit; frozen labels) |
| Retry policy | inherited from the harness, as for arms C and D; attempts recorded per receipt |
| Caps | $1.00 measured; stop and report on any schema failure or build mismatch |
| Staging | 9-call pilot (`--limit 3`) on `E_decider` first |

## Predeclared analysis

Same as arms C/D: `analyze.py` (repeat-level, as before) and `reanalyze_unit.py` (unit-level, bootstrap over units),
with Decider beside A_blind, B_req, C and D. Baselines: always-noncritical (gate, 0.65) and always-full-credit
(credit, 0.92). Gate verdict on the 20 labelled units (7 criticals). Paired unit-level differences: A_blind minus
E_decider, B_req minus F_decider_req, E_decider minus F_decider_req.

**Go / no-go reading, fixed now:** Decider is a candidate for the gate only if its gate agreement interval excludes
the 0.65 majority baseline from above, **or** its critical recall exceeds Jev's best (2/7) with no loss of agreement.
Otherwise it is a claim-checker, not a gate. Every number is agreement with one unblinded reviewer's labels
("not independent gold").

---

## Results (2026-10-15)

1,506 calls, 0 retries, 0 failures, build `perplexity/pplx-decider-v1.1-27b-20261006` on every response.
Cost $0.11346 ($0.0000737 / $0.0000770 per call blind / +requirement), p50 0.87 s. Earlier arms' numbers unchanged
after re-analysis. Unit-level numbers from `analysis_unit_level.json`; gate confusion from `analysis.json`.

| | A_blind (Jev) | B_req (Jev) | E_decider | F_decider_req |
|---|---|---|---|---|
| Gate agreement (n=20, 95% unit bootstrap) | 0.45 (0.25–0.65) | 0.50 (0.30–0.70) | 0.60 (0.40–0.80) | **0.75 (0.55–0.90)** |
| Critical recall | 1/7 | 2/7 | 0/7 | 2/7 |
| False criticals on labelled units | 4 | 5 | 0 | **0** |
| Verdict "critical", share of all calls | 0.210 | 0.175 | **0.000** | 0.008 |
| Any rule fires (> 0.5), share of calls | 0.878 | 0.807 | 0.127 | 0.044 |
| Credit exact (n=251) | 0.637 | 0.645 | 0.801 | **0.845** |
| Credit ECE (lower better) | 0.026 | 0.081 † | 0.034 | **0.008** |
| Coherence | 0.332 | 0.368 | 0.873 | 0.964 |
| Input tokens / call (measured) | 1,519 | 1,556 | 3,686 | 3,848 |
| Cost / call | $0.0000638 | $0.0000654 | $0.0000737 | $0.0000770 |

Baselines: gate majority 0.65; always-full-credit 0.92.

† Corrected 2026-10-15 from 0.078: the unit-level ECE binned a mean of exactly 0.8 computed as 0.7999999999999999
one bin low (2 units). Found when the stable suite reproduced every other published number exactly. The old output is
kept as `data/analysis_unit_level.v1-float-binning-bug.json`; no other metric in any arm changed. The conclusion is
unchanged (Decider F's ECE is still the lowest).

**Predeclared go / no-go: NO-GO as a gate.** Neither condition holds: the best arm's agreement interval (0.55–0.90)
includes the 0.65 baseline, and its recall (2/7) equals Jev's best rather than exceeding it.

Observed vs explanation, kept separate:
- *Observed:* Decider is the first arm whose gate point estimate is above the majority baseline, with zero false
  criticals and the best credit agreement and calibration of any arm.
- *Explanation:* it behaves almost like the constant "noncritical / full credit" answer: blind it never says critical;
  with the requirement it says critical on 0.8% of calls. Its high coherence is the same rarely-fires artifact seen in
  ScaleDown, stronger. Credit exact (0.845) is still below the constant (0.92).
- *What would distinguish "precise but conservative" from "near-constant with lucky hits":* more labelled criticals.
  With 7, two hits cannot separate them; the repo has recorded this limit since the original study.
- *Cost:* half Jev's token price, but 2.4× the billed input tokens on this multi-question request, so 16% dearer per
  call. On the short single-question legal fixture it was 3.3× cheaper. Cost depends on request shape.

---

## Note 2026-10-15: the same ruling applied to OpenAI

The owner's ruling above ("i have zero privacy concern for research") was stated generally. It is applied to sending
case-timeline matter text to **OpenAI** (model `gpt-6-luna-decisions`, via OpenRouter), at the owner's request to test
that model. Recorded here so every recipient of the matter text is on file: TypeSafe, ScaleDown, Perplexity, OpenAI.

## Note 2026-10-15: further recipients under the same ruling

At the owner's instruction to test the next four decision models, case-timeline matter text is also sent to:
TypeSafe (Jev 1.14), **Inception** (Mercury Decide, free tier), **DeepInfra** (hosting Nace.AI Drex v1.5) and **Liquid AI** (d1).

## Note 2026-10-16: further recipients under the same ruling

At the owner's instruction ("yes" to running Drex v2.0, hosted Kev-4B and d1-ultra), case-timeline matter text is also sent
to **SiliconFlow** (hosting Kev-4B, pinned by provider routing) and again to DeepInfra (Drex v2.0) and Liquid AI (d1-ultra).

## Note 2026-10-16: further recipients under the same ruling

At the owner's instruction ("yes" to running the remaining decision models), case-timeline matter text is also sent to
**Upstage** (Solar Decide, Solar Decide Flash), **Respan** (span-02) and **Together** (tev1-4b-experimental).

## Note 2026-10-16: labelling recipients under the same ruling

For `case_timeline_v2` labelling (owner: "yes"), matter text goes to **Anthropic** (Claude Sonnet 5.5, new recipient) and
OpenAI (GPT-6.1 Sol). See `data/case_timeline_v2/CONTRACT.md`.
