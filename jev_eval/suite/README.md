# Stable evaluation suite

Frozen fixtures × registered models → manifest-locked runs → versioned scorecards. Any model, remote or local, is scored
by the same code against the same frozen items, so results stay comparable across models and over time.

```sh
python3 -m jev_eval.suite list                                   # fixtures, models, runs
python3 -m jev_eval.suite run --fixture legal_t1_v1 --model MODEL --mode main --pilot   # 3 items first
python3 -m jev_eval.suite run --fixture legal_t1_v1 --model MODEL --mode main            # full, then scores
python3 -m jev_eval.suite compare --fixture legal_t1_v1 --mode main
python3 -m jev_eval.suite paired  --fixture legal_t1_v1 --mode main --a MODEL_A --b MODEL_B   # is A really better?
python3 -m jev_eval.suite leaderboard   # rewrite data/suite/LEADERBOARD.md (score does this too)
python3 -m jev_eval.suite pareto        # chart-ready cost x quality data + SVG charts
python3 -m jev_eval.suite verify                                 # fixtures, manifests, every scorecard byte-for-byte
python3 -m unittest tests.test_suite                             # suite contracts (~1 min)
```


## Cost x quality charts (`pareto.py`)

`pareto` reads the stored scorecards and writes, under `data/suite/`: `pareto.csv` and `pareto.json` (one row per
fixture/mode/metric/model: quality, its 95% interval, measured USD per call and per 1,000 calls, p50 latency, failures,
and two frontier flags) and one `pareto-<fixture>.svg` scatter per metric. A point is on the **frontier** when no other
point of the same fixture is at most as expensive and at least as good, one of the two strictly; `on_frontier_under_1s`
repeats that within the 1.0 s p50 latency ceiling, shown as a hollow marker. Lower-is-better metrics (false clearance)
invert the quality comparison. The SVGs are dependency-free; the PNGs in this repo were made with `qlmanage -t`.

## Choosing a model to add (owner rule, 2026-10-16)

Adopted after Solar Decide was run on listing metadata alone and finished last on legal while taking ~15 s per gate
call. Before a model is registered:

1. **Research it and write down why.** Read its model card (size, base model, purpose, limits such as input
   truncation); search for independent evidence (benchmarks, leaderboards, user reports) on both Exa and TinyFish, and
   say so when there is none; check its rank in OpenRouter's weekly usage. Record a one-line reason in the batch notes
   before the run.
2. **Test in stages, cheapest first.**
   - Pilot (`--pilot`, 9 calls): check schema, build, cost and latency. A gate-sized input over ~5 s per call is a
     warning to stop.
   - Legal: `legal_t1_v1` main + claim_only (~2 minutes).
   - Gate: `case_timeline_v1` blind + req **only if** the legal test-half AUC is within 0.03 of the current leader's.
3. Watch for throttling. The pilot uses 3 workers and does not reveal rate limits; if a provider returns HTTP 429
   in a full run (span-02: 91 of 753 at 8 workers), run its remaining modes with fewer workers. Failures are never
   retried, so throttling becomes missing data.
4. A model that stops at a stage keeps its finished runs; a stopped partial run gets an `INCOMPLETE.md` note and is
   not scored.

## Fixtures (`fixtures.py`)

| Fixture | Task | Modes | Size | Labels |
|---|---|---|---|---|
| `legal_t1_v1` | Does a claim follow from a court-opinion passage? (`noul`) | `main` (passage + claim, 3 repeats), `claim_only` (control, 1 repeat) | 130 items / 65 pairs; headline = 64-item test half | AI-written, blind AI-reviewed (0.973 agreement) |
| `case_timeline_v1` | pi-lab case-timeline critical gate (3 rule `noul`, verdict `choice`, credit `score`) | `blind`, `req` (3 repeats each) | 251 units; gate 20 units / 7 criticals | one unblinded reviewer, "not independent gold"; units confidential |

- Every file a fixture reads is **sha256-locked**; a changed file refuses to load (`FixtureIntegrityError`).
- **Never edit a fixture.** A fix is a new version (`legal_t1_v2`) next to the old one; old runs stay scoreable.
- Known defects are listed in the fixture and scored as-is (`legal_t1_v1`: two "could not not" planted items).

## Models (`models.json`)

Add a model by adding one entry:

```json
"my-model": {"adapter": "openrouter_decisions", "request_model": "vendor/model", "required_build": null, "notes": "..."}
```

- `openrouter_decisions`: OpenRouter Decisions API (needs `OPENROUTER_API_KEY`, read as in `jev_client.api_key`).
- `local_decisions_http`: any local server speaking the Decisions contract; set `"endpoint"`.
- `required_build: null` pins the run to the first build the model reports; any later change stops the run. Set it to
  the exact build string once known.

## Local models

Serve the model behind the reference shim, then register it:

```sh
python3 -m jev_eval.suite.local_server --backend mypkg.mymodule:decide --model-name "local/my-model@<weights-sha>" --port 8765
```

**LM Studio / llama.cpp decision models** need no shim: `llama-server` and LM Studio serve `POST /v1/systemone` with the
same request and response shape (llama.cpp PR 29818: laya, julia-1, lev, openjev, kev). Register the endpoint and pin
the GGUF file, because the returned model string does not identify the weights:

```json
"kev-4b-q4km-lmstudio": {"adapter": "local_decisions_http", "endpoint": "http://127.0.0.1:1234/v1/systemone",
  "request_model": "kev-4b", "required_build": "kev-4b",
  "weights_file": "~/.lmstudio/models/ggml-org/Kev-4B-GGUF/Kev-4B-Q4_K_M.gguf", "weights_sha256": "33ae6b18…"}
```

The runner refuses to start if the weights file's sha256 differs. A quantised file is a different model from its bf16
source: register each quantisation under its own id. Local inference is not bit-identical across repeats (Kev differs
in the 5th decimal), so decisions, not raw probabilities, are what stay stable.

For a Python model, `decide(state: str, questions: dict) -> {name: typed answer}`; the contract is in `local_server.py`. Put a weights hash
in `--model-name` so runs pin to the exact weights. `--backend constant` is a built-in reference that answers 0.5 /
uniform: useful as a smoke test and as a trivial-model baseline. A local model has no cost; latency is wall-clock and
depends on the hardware, so compare latency only across runs on the same machine.

## Runs (`runner.py`) — guarantees

`data/suite/runs/<fixture>/<model>/<mode>/` holds `manifest.json`, `ledger.jsonl`, `results.jsonl`, `receipts/`.
- **One attempt per request**; a failure is recorded (row + receipt + ledger) and never retried or replaced.
- **Caps**: request cap (default = the run's job count; failed requests count) and a measured USD cap (default $1).
- **Stops** on a schema failure (answers not matching the frozen questions) or a build change.
- **Resume-locked**: resuming with a different fixture, question set, mode or model spec is refused; use a new run.
- Confidential fixtures omit the state text from receipts.

## Scorecards (`scoring.py`) — guarantees

`data/suite/scorecards/<fixture>/<model>__<mode>.json`, deterministic (seeded bootstraps, sorted keys, fixed rounding).
- Metric definitions are the predeclared ones from the study contracts, documented at the top of `scoring.py`.
- `SCORECARD_VERSION` increments whenever any definition changes; old scorecards are kept, not overwritten.
- `verify` recomputes every scorecard and fails on any byte difference.
- Every number is **agreement with the fixture's labels**, not accuracy.

## What a new model needs before results mean anything

1. Run `--pilot` first (3 items), check schema and build in the output.
2. Run the `claim_only` control on `legal_t1_v1`: a high AUC without the passage means the model is not checking the
   source.
3. Compare against the baselines in the scorecard, not just against other models.
