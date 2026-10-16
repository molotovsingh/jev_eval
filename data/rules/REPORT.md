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
- **Correction 2026-10-16, after owner adjudication:** the sentence below previously called E05 "plausibly a defect in the
  original label rather than in the rule". **That is withdrawn.** The owner, reading the unit with the full header in
  front of them, adjudicated E05 a **limitation** — envelope and subject detail lost, content intact — which agrees with
  the original reviewer and disagrees with both v2 AI labellers. E05 is therefore a **genuine false positive of the rule**,
  on the same line the owner drew for E01 (critical) versus E05 (limitation): a misleading partial reading is critical,
  lost envelope detail is not.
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
- **Ceiling of 4/7 by construction.** **Corrected 2026-10-16 after review:** the parser finds `To:`/`Cc:` in the source
  material it reads on **9 of the 251 units** (an earlier version of this report said 13; that counted the whole state,
  and 4 further units carry a header only inside the generated record's own quotation, which the contract correctly
  ignores). Of the 3 criticals it misses:
  - **E01 is reachable**: its source addresses the recipients in prose ("Dear Surbhi and Kavita"), so a salutation
    extension would flag it — the ceiling of a v2 is **5/7**, not 7/7.
  - **IO2-K06 and M12 are not recipient defects at all**: their source text carries no recipients in any form (IO2-K06 is
    a payer clause; M12 is a "subject for discussion" characterisation, recorded under CT-K2). No recipient rule can
    reach them, and describing those two misses as "parsing coverage" was wrong; only E01's miss is coverage.
- **The rule fires on no unlabelled unit** (5 fires, all on labelled units), so the existing unlabelled material offers
  no held-out positives for a v2 to be tested against.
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

## Owner adjudication (2026-10-16)

The owner (a lawyer) adjudicated E01, E05, E08, M12 and IO2-K06 (`data/adjudication/ADJUDICATION-01.md`). On the owner's
key the rule scores **0.85 agreement, 3/4 criticals, 2 false positives (E05, E08)**: the owner treats lost envelope or
copied recipients with intact content as a *limitation*, not a critical, and the rule flags any missing To/Cc recipient.
The "beats every model" reading above holds on the original key only; on the owner's key Decider is ahead (0.90, 0 false).

## Next step (advice, 2026-10-16)

`NEXT-STEP-PROPOSAL.md` (Claude Sonnet 5.5, after inspecting the corpus with privacy lifted) recommends **not** building
synthetic validation material: it would test shapes we already know and its planted defects are the rule's own definition.
Its proposed order is (1) adjudicate the 5 disputed units (E05, E08, M12, IO2-K06, E01) by a second human reader — cheap,
resolves whether E05 is a rule false positive or a label error; (2) correct this report; (3) parser unit tests from real
shapes; (4) decide whether a v2 (salutation and @-mention recipients) is worth building at all — gain on current material
is +1 critical, in-sample; (5) test once on **new real matters with lawyer-confirmed labels**. Proposed bar, not a result:
>= 20 confirmed CT-K1 criticals over >= 2 new matters and >= 60 noncritical units carrying a recipient header, recall
>= 0.60 with a Wilson lower bound reported, <= 2 false flags. Items 1 and 5 need the owner: the reference labels are
already one unblinded reviewer's, and the owner's own lawyer reading is the cheapest available second reader.

## What follows

1. **A rule, not a model, is the strongest thing we have measured on this gate** — on the one error class the material
   actually contains. For anything production-facing, extend and test it on new matters before relying on it.
2. **Extending coverage** (prose recipients such as E01, and the other two shapes) is the obvious next step, and it is
   now **in-sample by construction**: it must be a new rule version measured on new matters, or reported as fitted to
   these 20 labels.
3. **Do not compare the rule with the models on credit**; compare on the critical class only.
4. Models remain necessary for the parts this rule cannot see (CT-K2 meaning/status, CT-K3 temporal, and every task
   outside this fixture).

## Verification of the implementation

`tests/test_suite.py::RecipientRule` (7 tests, offline, no provider call) covers the recipient parse, the mention test,
the short-identifier rule, lookalike lines (`Bill To:`, `Dear Client,`, `Hi,`, instruction text), the salutation and
@-mention shapes this version deliberately does not parse, and the credit scale. Mutation check: seven deliberate bugs
were planted in the rule one at a time (email matching loosened, email branch bypassed, mention test always true, To/Cc
parsing disabled, flagging without any generated statement, credit on the wrong scale, short identifiers flagged) and all
seven are caught by those tests. Note the limit of the check: a mutant that drops the `^` anchor from the To/Cc pattern
changes no behaviour, because the code matches with `.match()` — an invalid mutant, not a coverage gap.

## Reproduce

```sh
python3 -m jev_eval.suite.local_server --backend jev_eval.suite.rule_recipients:decide \
    --model-name rule-recipient-check-v1 --port 8766 &
python3 -m jev_eval.suite run --fixture case_timeline_v1 --model rule-recipient-check --mode req
python3 -m jev_eval.suite paired --fixture case_timeline_v1 --mode req \
    --a rule-recipient-check --b pplx-decider-v1.1-27b
```
