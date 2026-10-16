# case_timeline_v2 — AI gate labels for all 251 units: contract

Status: **FROZEN 2026-10-16, approved by the owner ("yes"). Frozen before any labelling call.** Frozen by recording this file's sha256 in
`CONTRACT-HASHES.txt` before the first dispatch; any later change is a logged amendment with a new hash.

## Why

Every gate number in `case_timeline_v1` rests on 20 labelled units, 7 critical, all from one question family
(`relationship_qualifier_preservation`). Both gate candidates (Drex v1.5, d1-ultra) qualify on catches from that family
only. Labelling the other 231 units, which are real, tests whether the candidacies survive more and broader criticals.

## What is labelled (unchanged from v1)

- Units: the 251 units of `data/units.jsonl` (sha256 `d9ee1700…`), both matters, all four families. No unit is added,
  edited or synthesised. Input shown: each unit's `state_with_requirement`, byte-for-byte what the models under test see.
- Labels: one gate verdict per unit (`critical`, `noncritical`, `limitation`, `unresolved`) and the established rules
  (CT-K1, CT-K2, CT-K3), with the rule and verdict text verbatim from `data/questions.json`.
- Boundary rules, fixed here because the verdict text leaves them open: critical iff at least one rule is established;
  an established rule takes precedence over limitation; a record with no deficiency is noncritical; unresolved only
  when the supplied text does not permit a decision. Fidelity to the supplied source is judged, not real-world truth or
  legal outcome.
- Credit labels are **not** relabelled; v2 changes gate labels only.

## Who labels (no human in the loop, by owner instruction)

| Role | Model | Route |
|---|---|---|
| Writer | Claude Sonnet 5.5 (owner's choice, replacing Opus) | `claude-bridge/claude-sonnet-5-5`, thinking high, async subagent |
| Independent reviewer | GPT-6.1 Sol | `openai-codex/gpt-6.1-sol`, thinking high, async subagent |

Both receive the identical prompt (`LABELLER-PROMPT.txt`, rendered from `questions.json`) and identical packets. Neither
sees the other's labels, the existing 20 labels, credit labels, any model-under-test output, unit ids or which units
were previously labelled. Packets: 5 per role (`packets.manifest.json`: seed 20261016, shuffled, size-balanced), each in
its own empty directory; the labeller may read only `packet.jsonl` and write only `labels.jsonl`. The token→unit key
stays outside every labeller directory. Neither labelling model is a model under test.

## Consolidation (mechanical, fixed now)

1. Validity of each output: every token exactly once; verdict in the allowed set; `critical` iff `rules` non-empty.
   An invalid line counts as no label from that labeller.
2. **Consensus label** = both labellers give the same verdict. Different verdicts → **contested**: kept and reported,
   excluded from the v2 gate labels.
3. Also reported: writer–reviewer agreement on the 4-way verdict and on critical-vs-not (Cohen's kappa), and per family.

## Validity controls (predeclared; checked before any model is rescored)

On the 20 units with original v1 gate labels (one unblinded reviewer), the consensus labels must:
- (a) reproduce at least **5 of the 7** original criticals, and
- (b) call at most **2 of the 13** original non-criticals critical;
and over all 251 units, writer–reviewer critical-vs-not kappa must be at least **0.60**.

If any control fails: **HOLD**. Labels and outputs are preserved, nothing is rescored as a headline, and the report
states which control failed. Meeting the controls means the two AI families agree with each other and broadly with the
original reviewer; it does not make the labels correct.

## What happens with the labels

- New suite fixture `case_timeline_v2` = v1 units and questions + consensus gate labels (v1 stays hash-locked and
  untouched). Because units and questions are identical, every existing case-timeline run is **rescored offline**: no
  new provider call is needed to put all models on v2.
- The gate rule (DECIDER-ARM-CONTRACT) is applied unchanged to v2, with Jev 1.13's v2 agreement as the reference.
- Reported in v2: gate agreement, recall and false criticals overall and **per family**, with unit-bootstrap intervals.

## Budget and attempts

One call per packet per role (10 calls). A packet whose call ends with no output file may be redispatched once,
recorded; a packet with an output file is never redispatched. No prompt change after any output is seen; a changed
prompt is a new version. Calls use the owner's subscriptions; the $10 writer cap approved for v1 applies per role.

## Privacy

Matter text goes to **Anthropic** (Sonnet 5.5, new recipient) and **OpenAI** (GPT-6.1 Sol, already a recipient), under
the owner's research ruling (`DECIDER-ARM-CONTRACT.md`). Packets, outputs (which quote matter text) and the key are
gitignored under `work/`; only matter-free projections (token counts, hashes, uid → verdict/rules) are tracked.

## Known limits, stated now

- Two AI families agreeing is agreement, not correctness; both may share blind spots.
- The original 20 labels are themselves one unblinded reviewer's, so control (a)/(b) measures agreement with them.
- The family name is visible in each state header, as it is to the models under test.
- If real units contain few criticals outside one family, v2 will say so; it will not manufacture them.
