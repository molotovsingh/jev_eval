# rule-recipient-check v1 — report, 2026-10-16

Contract frozen before implementation and before measurement: `data/rules/RECIPIENT-RULE-CONTRACT.md`
(hash in `CONTRACT-HASHES.txt`; one logged amendment, below, for a scale bug). Deterministic, offline, no provider call,
no cost. Scored by the same scorer, on the same units, as every model in `data/suite/LEADERBOARD.md`.

## What it is

A ~60-line rule: take the `To:`/`Cc:` recipients from the unit's source material, check whether the generated record
mentions them, and flag the unit critical when any recipient is missing. It answers CT-K1 only; it asserts no CT-K2 or
CT-K3 defect, and it does not judge credit.

## Result (251 units, 20 with labels; 3 repeats; identical in both modes)

| | Rule | Best model |
|---|---|---|
| Gate agreement | **0.80** [0.60, 0.95] | Decider 0.75 [0.55, 0.90] |
| Criticals caught | **4 of 7** | d1-ultra 4/7 (blind), Drex 3/7 (with requirement) |
| False criticals | 1 of 13 | Decider 0 / d1-ultra 0 |
| Credit exact | 0.924 | Decider 0.845 |
| Cost | **$0**, 0.6 ms/call | $0.000013–$0.000195 |

Paired, with requirement text: rule − Jev 1.13 gate **+0.30 [0.10, 0.50]** (demonstrated); rule − Decider +0.05
[−0.10, 0.20] and rule − Drex +0.20 [−0.05, 0.45] (**not** demonstrated — one unit of recall, or one unit of agreement,
is inside the noise at n=20).

## What it fires on

Five units: E02, E03, E04, E08 (all recorded critical) and **E05 (recorded noncritical)**.

- E02/E03 fire on a dropped name (`KAVITHA K`) *and* a dropped address.
- **E05 fires on two Cc'd addresses that the generated record never represents** — no name for those people appears in
  the source header, so nothing else could clear them. Both v2 labellers independently called E05 critical for dropping
  copied recipients, and it is the same inconsistency already recorded in `data/case_timeline_v2/REPORT.md`.
- So the single "false critical" is plausibly a defect in the original label rather than in the rule. Not established
  either way, and not adjusted here.
- Checked separately: no flagged unit is decided *only* by an email that appears in another form in the generated text,
  so the rule's strict address matching caused no realised false positive on these 251 units.

## Limits (the honest part)

- **In-sample.** The rule was written after reading descriptions of the labelled failures. Its agreement with those 20
  labels is not held-out evidence. What it does show: a mechanical check reproduces this class of critical, costs
  nothing, and can be scored on the same units as the models.
- **Ceiling of 4/7 by construction.** The parser finds recipient headers on only 13 of 251 units, and 3 of the 7
  criticals are not among them: E01 states its recipients in prose ("Dear X and Y"), and IO2-K06 and M12 have a shape
  this version does not parse. Their misses are parsing coverage, not judgement.
- **One rule family only.** It is not a gate; it answers one of the three rules.
- **Credit is not judged.** 0.924 is essentially the "always full credit" floor (0.9203) plus its five flags; read it
  as the absence of credit scoring, not as credit skill.
- **Email matching is strict** (the address itself must appear). That is the contract's choice; on units where the
  header gives only addresses, a paraphrase that names the person without the address would be flagged. No such case
  occurs in these 251 units, but it is the most likely source of false positives on new material.
- **No false-negative estimate.** With 7 criticals, a rule that fires rarely will look precise; the false-negative rate
  on unseen criticals of this family is unknown.

## Amendment (logged, before re-measurement)

The contract first specified credit on a 0–1 scale; the fixture's credit answer is the 0–2 legend index (models return
integers 0–2). Corrected to 2.0 full / 1.0 partial. This changed only the credit number (0.056 → 0.924); gate numbers
were identical before and after, and both runs were re-made from scratch.

## What follows

1. **A rule, not a model, is the strongest thing we have measured on this gate** — on the one error class the material
   actually contains. For anything production-facing, extend and test it on new matters before relying on it.
2. **Extending coverage** (prose recipients such as E01, and the other two shapes) is the obvious next step, and it is
   now **in-sample by construction**: it must be a new rule version measured on new matters, or reported as fitted to
   these 20 labels.
3. **Do not compare the rule with the models on credit**; compare on the critical class only.
4. Models remain necessary for the parts this rule cannot see (CT-K2 meaning/status, CT-K3 temporal, and every task
   outside this fixture).

## Reproduce

```sh
python3 -m jev_eval.suite.local_server --backend jev_eval.suite.rule_recipients:decide \
    --model-name rule-recipient-check-v1 --port 8766 &
python3 -m jev_eval.suite run --fixture case_timeline_v1 --model rule-recipient-check --mode req
python3 -m jev_eval.suite paired --fixture case_timeline_v1 --mode req \
    --a rule-recipient-check --b pplx-decider-v1.1-27b
```
