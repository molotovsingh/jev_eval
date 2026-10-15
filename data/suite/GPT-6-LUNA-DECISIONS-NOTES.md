# GPT-6 Luna Decisions (OpenAI, via OpenRouter) — run notes, 2026-10-15

Model `gpt-6-luna-decisions`, build `openai/gpt-6-luna-decisions-20261006` on every response. 2,026 requests, 7 failed
(all HTTP 502 "OpenAI refused to answer question …": 4 legal claim-only, 3 case-timeline blind; recorded, not retried).
Measured cost $0.278. Probabilities are returned rounded to 2 decimals. Every number is agreement with the fixture's labels.

| Fixture / mode | Result |
|---|---|
| legal_t1_v1 / main | AUC 0.969 [0.932, 0.993], accuracy 0.859, 0 false alarms, modal 0/7 |
| legal_t1_v1 / claim_only | AUC 0.527: the passage drives the result (≤ 0.65 rule) |
| case_timeline_v1 / blind | gate 0.30, recall 4/7, 7 false criticals, says critical on 61% of calls, credit exact 0.212, ECE 0.454 |
| case_timeline_v1 / req | gate 0.35, recall **5/7** (best of any model), 10 false criticals, says critical on 49%, credit 0.414, ECE 0.307 |

Paired vs Decider V1.1 (suite `paired`): legal AUC −0.024 [−0.058, −0.002], Decider better; gate/req agreement −0.40
[−0.75, −0.05] and credit exact −0.43 [−0.50, −0.36], Decider better.

Gate rule from DECIDER-ARM-CONTRACT.md (candidate if agreement interval clears 0.65, or recall > 2/7 with no loss of
agreement): **not met**. Recall is higher (5/7) but agreement falls from 0.50 to 0.35.
Observed: Luna is the mirror image of Decider; it over-flags where Decider almost never flags.
Not established: whether its recall survives more criticals (7 labelled units; one hit is 14 points of recall).
