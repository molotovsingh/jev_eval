# jev_eval

Does TypeSafe's **Jev** (a System One / structured-decision model) reproduce pi-lab's `case-timeline` critical gate, and are its probabilities calibrated enough to automate the accept/review decision?

**Answer: no to the first, yes-with-caveats to the second.** Full write-up: [`data/REPORT.md`](data/REPORT.md).

| | Result |
|---|---|
| H1 — reproduce the gate | **Fails.** Verdict agreement 0.45–0.50 vs a 0.65 always-`noncritical` baseline; critical recall 1/7 and 2/7. Credit reproduction 0.637–0.645 vs a 0.92 always-full-credit baseline. |
| H2 — probabilities discriminate errors | **Passes on credit.** AUC 0.64 (blind) / 0.82 (+requirement), ECE 0.043 / 0.073, monotone reliability. Fails as a usable gate: catching all 7 criticals leaves 18 of 20 units needing human review. |

1,506 calls · $0.0973 · 78 s · `typesafe/jev-1.13-20260917` (pinned).

## The finding worth acting on

On 5 of the 7 recorded critical units, Jev's **rule-level** probability for the correct rule exceeded 0.5 while its **verdict** answer said `noncritical`. Its verdict agrees with its own rule answers on only 33% of calls. The verdict question is not a function of the rule questions — read the `noul`s and compose the verdict in your code.

## Testing more models: the stable suite

New models — OpenRouter Decisions models or local models — are run through `jev_eval/suite`: hash-locked fixtures,
one model registry (`jev_eval/suite/models.json`), manifest-locked runs, and versioned scorecards that `verify`
recomputes byte-for-byte. See [`jev_eval/suite/README.md`](jev_eval/suite/README.md).

```sh
python3 -m jev_eval.suite list
python3 -m jev_eval.suite run --fixture legal_t1_v1 --model MODEL --mode main --pilot
python3 -m jev_eval.suite compare --fixture legal_t1_v1 --mode main
python3 -m jev_eval.suite verify && python3 -m unittest tests.test_suite
```

## Layout

```
jev_eval/frozen.py      hash-verified loaders for pi-lab case-timeline evidence (read-only)
jev_eval/extract.py     units -> data/units.jsonl (state) + data/labels*.jsonl (labels)
jev_eval/jev_client.py  OpenRouter Decisions client + Jev question construction
jev_eval/run.py         arms x repeats, resumable, one receipt per call
jev_eval/analyze.py     H1 / H2 / H3  -> data/analysis.json
jev_eval/supplement.py  composed verdict, ignorance baselines -> data/supplement.json
data/receipts/<arm>/    per-call receipt: request sha256, state sha256, full response
```

## Reproduce

```sh
python3 -m jev_eval.extract      # rebuild state + labels from local frozen evidence
python3 -m jev_eval.run          # 1,506 calls, ~80 s, ~$0.10 (appends and resumes)
python3 -m jev_eval.analyze
python3 -m jev_eval.supplement
```

`extract` needs read access to `~/pi-lab` and `~/.local/share/pi-lab/experiments/`. Requires `OPENROUTER_API_KEY` (read from `~/matter-workbench/.env`). The OpenRouter Decisions endpoint is `POST https://openrouter.ai/api/alpha/decisions` — the path published in their docs (`/api/v1/api/alpha/decisions`) 404s.

## Conventions

- **pi-lab is read-only.** All 170 manifest-pinned inputs are re-verified by sha256 before use; nothing is written back.
- **Labels are structurally separated from state**, so reviewer rationales cannot leak into a prompt. `units.jsonl` is the only file the runner reads.
- **Raw matter text stays out of git** (`data/units.jsonl`, `data/labels.jsonl` — see `.gitignore`). Every committed number is reproducible from `data/results.jsonl` + `data/labels.anon.jsonl`.
- **The model is pinned** and every receipt records the dated build the provider reported.

## Limits

Ground truth is one unblinded reviewer, recorded as `"not independent gold"` — every H1 number measures agreement, not accuracy. The gate has only **7 unique critical units**, so H1a is underpowered by construction and cannot be deepened without new labelled criticals.
