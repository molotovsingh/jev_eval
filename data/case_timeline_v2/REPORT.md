# case_timeline_v2 labelling — report, 2026-10-16

**Decision: HOLD** (predeclared control (a) failed). The v2 labels are preserved but not used to rescore any model.
Contract: `CONTRACT.md` (frozen before dispatch; hashes in `CONTRACT-HASHES.txt`). Numbers: `consolidation.json`.

## What ran

Writer Claude Sonnet 5.5 and blind reviewer GPT-6.1 Sol each labelled all 251 units (5 packets each, 10 calls, 0
redispatches). Every output was valid: 251/251 tokens per labeller, no rule/verdict inconsistency. Session logs confirm
each labeller was shown every unit of its packet.

**Protocol deviation (recorded, not corrected):** the prompt said "do not create any other file". All five Sonnet runs
wrote a helper script under `/tmp` to emit `labels.jsonl` and deleted it afterwards; GPT runs used inline scripts or
the write tool. The scripts carried labels the model had already decided; no log shows a labeller reading any file
other than its `packet.jsonl`. The harness also wrote a `.pi/autoresearch/session-id` file into each packet directory.

## Numbers

| | Value | Control | Result |
|---|---|---|---|
| Original 7 criticals reproduced by consensus | **4** | ≥ 5 | **fail** |
| Original 13 non-criticals called critical | 1 | ≤ 2 | pass |
| Writer–reviewer kappa, critical vs not (n=251) | 0.763 | ≥ 0.60 | pass |
| Four-way verdict agreement | 0.984 | — | — |
| Consensus / contested | 247 / 4 | — | — |
| Consensus criticals | **5**, all `relationship_qualifier_preservation`, all CT-K1 | — | — |

Per family, consensus criticals: relationship_qualifier 5/97; factual_coverage 0/115 (1 contested);
temporal_accuracy 0/30; source_fidelity_attribution 0/9.

Disagreements with the original 20 labels (matter-free; reasons in the gitignored outputs):

| Unit | Original | Sonnet | GPT |
|---|---|---|---|
| rq:E08 | critical | noncritical | critical CT-K1 |
| rq:M12 | critical | noncritical | critical CT-K2 |
| rq:IO2-K06 | critical | noncritical | noncritical |
| rq:E05 | noncritical | critical CT-K1 | critical CT-K1 |

## What this does not establish

- It does not give v2 gate labels: the hold stands, and no model is rescored.
- Agreement between two AI families is not correctness, and neither is agreement with the original single reviewer.

## What it still shows (provisional)

- **The plan's premise failed.** Two independent AI families, agreeing on 98% of units, find no critical outside
  relationship_qualifier among the 154 units of the other three families, and only one more critical overall. Labelling
  the existing 251 units cannot supply criticals from other families or rules: in this material, criticals are
  essentially one kind (communication recipients dropped, CT-K1).
- **Why control (a) failed:** the labellers split, rather than jointly rejecting the original. GPT agrees with the
  original on 6 of 7 criticals and Sonnet on 4: Sonnet reads dropped copied recipients as a "bounded omission". Only
  IO2-K06 is rejected by both.
- **E05 looks inconsistent in the original labels:** it drops copied recipients like E02/E03 (original: critical), but
  was labelled noncritical; both labellers call it critical.

## Explanations not yet distinguished

1. The real records contain few criticals outside one kind (the timeline generator is mostly faithful).
2. The AI labellers are more lenient than the original reviewer (Sonnet's leniency is direct evidence for some units).
3. The original reviewer used context not present in the unit state.

Distinguishing evidence: units with known planted errors of each rule (K2, K3) in other families. If the labellers
catch planted errors, (1) is favoured; if they miss them, (2).

## Smallest next step (proposal only, not started)

To test the gate candidates on broader criticals, build `case_timeline_v3`: copies of faithful units with one
planted CT-K2 or CT-K3 error each, across the other families, built and shortcut-audited like the legal T1 fixture.
That needs its own frozen contract and owner approval.
