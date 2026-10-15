# Hosted AI decision models — Intelligence × Cost Pareto analysis

**Primary benchmark:** JevBench (Benchmark Heaven), v1.6.1 scoring scale.
**Snapshot:** live API board, accessed **2026-10-13**.
**Source:** <https://benchmarkheaven.com/jev-models/api> (board bar rows + "Every API offering we have measured" table); exact axes cross-checked against the published v1.6.1 artifact in `fstandhartinger/model-market-comparison` for the rows that artifact covers.
**Cost unit:** USD per 1,000 decisions.
**Artifacts:** `pareto-intelligence-cost.png` (3 panels), `pareto-calibration.png`, `pareto-table.csv`, `pareto_data.json`, `openrouter-decisions-roster.json`, `build_pareto.py`, `make_chart.py`.
**Revision:** this version applies the corrections from the three-lens methodology review recorded in §9.

---

## TL;DR

- **JevBench is the benchmark used, alone.** Among the candidate benchmarks reviewed (JevBench, the Arize decision-model benchmark, the AIM System One Index, TypedBench, the Hugging Face Decision Index), it is the one whose published axis is a standalone chance-corrected competence measure separate from calibration and from the cost/speed composite.
- **The board is not one evaluation subset.** Three distinct subsets exist: **S∪P (1,500 items)**, **A4∪P (600, equated)** and **A5∪P (600, equated with a different, unexplained offset)**. They are **not merged**. There are three frontiers.
- **Strict frontier (tariff-priced rows only, per rule 4) on the full 1,500-item set: `d1` → `wity-1`.** `Mercury Decide` is an **estimate-priced extension** (no bookable tariff), shown but excluded from the strict frontier.
- **Estimate-inclusive full-set frontier: `d1` → `Mercury Decide` → `wity-1`.**
- **A4∪P frontier: `Instinct Dual 4B` → `Instinct` → `Autoloops` → `GPT-6 Luna (low)` → `GPT-6 Luna (medium)`.**
- **`OpenAI Decisions` is alone on the A5∪P subset** (56.9 @ $0.0517); it is not ordered against A4∪P.
- **Jev 1.13.0 is dominated on the full set** by `Mercury Decide` (and by `wity-1`). But under a **≤1.233 s latency ceiling** it is **on the strict full-set frontier** (`d1` → `Jev`), because `wity-1` (1.57 s) drops out.
- **Highest Intelligence anywhere: `GPT-6 Luna (medium)`, 96.9** — a general LLM used as a decision endpoint, **outside the Jev-class cost/latency envelope**.
- On the low-cost band the highest **tariff-priced** row below $0.02 is **`d1`** (62.1 @ $0.0173); the higher-Intelligence `Mercury Decide` (65.9 @ $0.0184) is below $0.02 too but is an **estimate**.

---

## 1. Methodology

### 1.1 Benchmark selection

Five benchmarks were examined. Per the rules, **they are not merged**; JevBench alone is used:

| Benchmark | Why not used alone |
|---|---|
| **JevBench** (chosen) | Only candidate with a standalone Intelligence axis; largest hosted-API coverage; frozen hashed method |
| Arize decision-model benchmark | Different task suite and scoring scale (RAGTruth + Phoenix + routing, knockout bracket) |
| AIM System One Index | A z-score composite, not an intelligence axis; cost from A100 rental for self-hosted |
| TypedBench (DFKI) | Few named hosted systems; no per-model cost table |
| Hugging Face Decision Index | Community aggregate, uncontrolled task mix |

The others are reported separately in §7.2 with URLs.

### 1.2 Benchmark contract (frozen)

| Field | Value |
|---|---|
| Benchmark | JevBench, protocol `jevbench::v1.6`, revision **v1.6.1** (published 2026-10-06; addenda to 2026-10-08; live reruns to 2026-10-12) |
| Subset **full** | **S ∪ P = 1,200 sealed + 300 public = 1,500 decisions** |
| Subset **A4P** | **A4 ∪ P = 600 decisions** (equated) |
| Subset **A5P** | **A5 ∪ P = 600 decisions** (equated, different item draw) |
| Task mix (items) | Choice 750 / Noul 375 / Score 375 |
| Task mix (metric weights) | Choice 1/3, Noul 1/3, Score 1/3 |
| Tier weights | easy 10%, standard 20%, judge 30%, hard 40% |
| Sealed share of Intelligence | 50% |
| **Intelligence axis** | JevBench **Intelligence**: chance-corrected competence computed **per request type**, then the **equal mean over the types present**; tier-weighted within a type (0 = chance, 100 = perfect). Not the Composite. |
| Calibration axis | ECE + fidelity (Choice), Brier/ECE (Noul), NRPS/interval coverage (Score); 0–100; **reported separately** |
| Cost axis | `100 − 30·log10($/1,000 decisions / $0.001)` |
| Composite / Capability | reported only as context columns; **never used as the y-axis** |

### 1.3 Cost convention

One **decision** = one whole question (state + rubric + options). JevBench reports **effective cost per 1,000 decisions** from that run's **measured token consumption × tariff**.

- **`tariff`** rows: bookable list price × measured tokens → included in the **strict frontier**.
- **`estimate`** rows: priced from a base-model market reference or a proxy because no bookable tariff passed the 30-day rule → **excluded from the strict frontier**, shown as a labelled extension.
- **`mixed`** rows (one, Fastino GLiNER-2.5-Decide): treated as estimate for the strict-frontier test.

**Cost-basis caveat:** `SPX-CD Flash` and `SPX-CD Pro` are priced by the board on the **A4∪P 600-item basis (591/600)**, not the 1,500-item basis, although the board lists them under the full set. Both are dominated, so the frontier is unaffected.

### 1.4 Equating disclosure (corrected)

The A4∪P and A5∪P values are **taken as published**. Reconstruction from the published per-type cells shows, for every A4∪P row checked, **published = raw + 2.5734 = raw + `G_med`** — *not* the −2.21/+2.34 pair, which the same artifact labels *"Historical v1.6.0 equating offsets, kept for the record."* The A5∪P offset does not fit +2.5734 (OpenAI Decisions implies roughly **+5.8**). The applied equating is therefore **unverified**, and **A4∪P and A5∪P are kept as two separate subsets and are not merged**. A uniform additive shift preserves ordering, so frontier membership is unaffected.

### 1.5 Class definition and latency cap

The **Jev-class envelope** is the benchmark's published cap, fixed to the **v1.5.7 Jev reference** (p50 0.62 s, $0.0323/1k): **cost ≤ $0.0646/1k** and **median latency ≤ 1.233 s**. Jev's own v1.6 p50 is 0.24 s, so the cap is not "2× the Jev v1.6 row". Latency is a **separate column** and does **not** remove a model from the cost-intelligence Pareto unless a latency ceiling is explicitly applied; violating rows are marked.

### 1.6 Frontier rule (recomputed)

**Strict frontier:** no other included, same-subset **tariff-priced** row is strictly cheaper with equal-or-higher Intelligence. **Estimate-inclusive frontier:** same rule including estimate rows. Both are computed in `build_pareto.py`; the benchmark's own composite rank is ignored. `Dominated by` lists **all** dominators, cheapest first.

---

## 2. Candidate table

### 2.1 Full S∪P set (1,500 decisions) — strict frontier: `d1` → `wity-1`

| Model | Provider | Status | Intel | Calib | Cost /1k | Kind | List price | Latency | Class | Date | Source |
|---|---|---:|---:|---:|---:|---|---|---:|---|---|---|
| **d1** | Liquid AI | **Strict frontier** | 62.1 | 86.8 | **$0.0173** | tariff | $0.04/1M in | 0.27 s | in | 10-06 | liquid.ai |
| Mercury Decide | Inception | Estimate extension | **65.9** | 81.3 | $0.0184 | est. | free-only (mercury-2.5 $0.04/$0.15/1M) | 0.33 s | in | 10-07 | openrouter.ai |
| Microsoft-Decision-1 | Microsoft Foundry | Dom. by d1 (+Mercury) | 57.2 | 84.4 | $0.0193 | tariff | $0.042/1M in | 0.46 s | in | 10-06 | commandline.microsoft.com |
| **wity-1 (auto)** | Wity | **Strict frontier** | **70.3** | 87.9 | **$0.0236** | tariff | $0.042/1M in | **1.57 s** | out (latency) | 10-06 | wity.alphanimble.com |
| Sage 1.3.0 | Levanto Labs | Dom. by Mercury (+wity-1) | 65.6 | 91.6 | $0.0247 | est. | $0.05/1M in, $10/1M out | 0.15 s | in | 10-05 | levanto.ai |
| Jev 1.13.0 | TypeSafe AI | Dom. by Mercury (+wity-1, Sage) | 63.6 | 90.6 | $0.0323 | tariff | $0.042/1M in | 0.24 s | in (ref) | 10-05 | docs.typesafe.ai |
| SPX-CD Flash | SurdAI | Dom. by d1 (+4 more) | 58.4 | 90.2 | $0.0395 ¹ | est. | $0.04/1M in (max of conflicting) | 0.98 s | in | 10-06 | surd.ai |
| attest-31B-v1.0 | attest | Dom. by Mercury (+wity-1, Sage) | 65.2 | 73.8 | $0.0434 | est. | $0.048/1M in (<30 d) | 0.11 s | in | 10-12 | attest.engineering |
| Fastino GLiNER-2.5-Decide | Fastino | Dom. by d1 (+7 more) | 7.0 | 62.1 | $0.0640 | mixed | $0.15/1M in (sources conflict) | 0.44 s | in | 10-05 | fastino.ai |
| SPX-CD Pro | SurdAI | Dom. by Mercury (+3 more) | 64.9 | 92.4 | $0.0790 ¹ | est. | $0.08/1M in (max of conflicting) | 1.13 s | out (cost) | 10-06 | surd.ai |

¹ cost basis is A4∪P (600 items), not 1,500.

### 2.2 Equated A4∪P set (600 decisions) — frontier: `Instinct Dual 4B → Instinct → Autoloops → GPT-6 Luna low → medium`

| Model | Provider | Status | Intel | Calib | Cost /1k | Kind | Latency | Class | Date |
|---|---|---:|---:|---:|---:|---|---|---:|---|---|
| **Instinct Dual 4B** | ZooWork | **Frontier** | 28.3 | 86.1 | **$0.0068** | tariff | 0.23 s | in | 10-06 |
| JevAct | einptein | Dom. by Instinct Dual | 10.1 | 47.4 | $0.0112 | est. | 0.80 s | in | 10-06 |
| system-one-open | mithalouni | Dom. by Instinct Dual | 27.9 | 75.9 | $0.0114 | est. | 1.02 s | in | 10-06 |
| **Instinct** | ZooWork | **Frontier** | 47.8 | 93.2 | **$0.0154** | tariff | 0.29 s | in | 10-06 |
| Vansa-3.4 | Vansa | Dom. by Instinct | 40.9 | 86.5 | $0.0186 | tariff | 0.15 s | in | 10-06 |
| decision-machine-1 | milliseconds.ai | Dom. by Instinct Dual (+3) | 13.1 | 79.2 | $0.0245 | tariff | 0.17 s | in | 10-06 |
| **Autoloops Gemma 4 31B IT** | Autoloops | **Frontier** | 58.1 | 87.3 | **$0.0965** | tariff | 0.58 s | out (cost) | 10-06 |
| **GPT-6 Luna (low)** | OpenAI | **Frontier** | 96.6 | 99.0 | **$0.1081** | tariff | 1.85 s | out (class) | 10-06 |
| **GPT-6 Luna (medium)** | OpenAI | **Frontier** | **96.9** | **100.0** | **$0.1130** | tariff | 1.82 s | out (class) | 10-06 |
| Fastino GLiDE | Fastino | Dom. by GPT-6 Luna | 66.1 | 88.0 | $0.1374 | tariff | 0.74 s | out (cost) | 10-06 |
| openjev-sglang | ekzhang | Dom. by Instinct (+5) | 38.8 | 78.6 | $0.1398 | est. | 1.26 s | out (class) | 10-06 |
| SimpleJev Qwen3.6-35B | featherless | Dom. by Autoloops (+3) | 56.3 | 80.3 | $0.1451 | est. | 1.25 s | out (class) | 10-06 |
| GPT-5.6 Luna | OpenAI | Dom. by GPT-6 Luna (+1) | 94.1 | 94.9 | $0.2127 | tariff | 1.59 s | out (class) | 10-06 |
| Gemini 3.1 Flash-Lite | Google | Dom. by GPT-6 Luna (+3) | 58.6 | 60.9 | $0.2295 | tariff | 0.96 s | out (class) | 10-06 |
| DeepSeek V4.1 Flash | DeepSeek | Dom. by GPT-6 Luna (+1) | 94.7 | 100.0 | $0.4801 | tariff | 2.04 s | out (class) | 10-06 |
| SimpleJev Qwen3.8-27B | featherless | Dom. by Autoloops (+7) | 52.9 | 90.3 | $0.6868 | est. | 1.21 s | out (class) | 10-06 |
| Qwen3.8 27B (Chutes) | Qwen / Chutes | Dom. by GPT-6 Luna (+1) | 96.4 | 100.0 | $2.1784 | est. | 7.09 s | out (class) | 10-06 |

### 2.3 Equated A5∪P set (600 decisions) — single offering, not merged with §2.2

| Model | Provider | Status | Intel | Calib | Cost /1k | Kind | Latency | Class | Date |
|---|---|---:|---:|---:|---:|---|---|---:|---|---|
| **OpenAI Decisions (gpt-6-luna)** | OpenAI | **Frontier (subset of 1)** | 56.9 | 90.1 | **$0.0517** | tariff | 0.30 s | in | 10-06 |

### 2.4 Listed, not ranked (excluded)

| Model | Reason |
|---|---|
| Microsoft-Decision-1 A2 re-run | preliminary · not ranked (I 59.2 @ $0.0182, 0.34 s) |
| BB-Qwen3.5-4B-LoRA | **no published cost** → no x-coordinate |
| wity-1 always / off | configuration variants of one endpoint |
| classifier.dev (fast tier) | wrapper that **serves Jev** — double-counts |
| Drex v1.5 | carried v1.5 score; source states a v1.5→v1.6 conversion is not validated |

---

## 3. Charts

![Intelligence vs cost across three non-comparable subsets](pareto-intelligence-cost.png)

- **Panel A** — full S∪P (10 offerings). Solid green = strict tariff frontier `d1 → wity-1`; dashed = estimate extension through `Mercury Decide`.
- **Panel B** — A4∪P (17 offerings), its own frontier.
- **Panel C** — A5∪P (1 offering), shown alone.
- Triangles mark estimate-priced rows; circles mark tariff rows. Log x-axis, direct labels on every point.

![Calibration vs Intelligence, separate axis](pareto-calibration.png)

Calibration is **not** folded into Intelligence; this second chart carries it (rule 6).

---

## 4. Frontier tables, ordered by increasing cost

### 4.1 Strict frontier (tariff-priced)

| Subset | # | Model | Provider | Intel | Calib | Cost /1k | Latency | Class |
|---|---|---:|---|---|---:|---:|---:|---:|---|
| full | 1 | d1 | Liquid AI | 62.1 | 86.8 | $0.0173 | 0.27 s | in |
| full | 2 | wity-1 (auto) | Wity | 70.3 | 87.9 | $0.0236 | **1.57 s** | **out (latency)** |
| A4P | 1 | Instinct Dual 4B | ZooWork | 28.3 | 86.1 | $0.0068 | 0.23 s | in |
| A4P | 2 | Instinct | ZooWork | 47.8 | 93.2 | $0.0154 | 0.29 s | in |
| A4P | 3 | Autoloops Gemma 4 31B IT | Autoloops | 58.1 | 87.3 | $0.0965 | 0.58 s | out (cost) |
| A4P | 4 | GPT-6 Luna (low) | OpenAI | 96.6 | 99.0 | $0.1081 | 1.85 s | out (class) |
| A4P | 5 | GPT-6 Luna (medium) | OpenAI | 96.9 | 100.0 | $0.1130 | 1.82 s | out (class) |
| A5P | 1 | OpenAI Decisions | OpenAI | 56.9 | 90.1 | $0.0517 | 0.30 s | in |

**Estimate-inclusive full-set addition:** `Mercury Decide` (65.9, $0.0184, 0.33 s) between `d1` and `wity-1`.

### 4.2 Latency-constrained frontiers (≤ 1.233 s)

| Subset | Frontier |
|---|---|
| full (strict) | `d1` (62.1) → **`Jev 1.13.0` (63.6, $0.0323, 0.24 s)** — `wity-1` drops out |
| full (estimate-incl.) | `d1` → `Mercury Decide` (65.9) |
| A4P (strict) | `Instinct Dual 4B` → `Instinct` → `Autoloops` → **`Fastino GLiDE` (66.1, $0.1374, 0.74 s)** — GPT-6 Luna drops out |
| A5P | `OpenAI Decisions` (unchanged) |

Under a tighter **≤ 0.5 s** ceiling: full strict = `d1` → `Jev`; A4P strict = `Instinct Dual 4B` → `Instinct`.

### 4.3 Recompute verification

- No strict-frontier row is dominated by any other included, same-subset tariff row (the frontier is the non-dominated set, re-verified by the printed dominance map in `build_pareto.py`).
- `Dominated by` in `pareto-table.csv` / §2 matches the recomputed map exactly (all dominators listed, cheapest first).
- `wity-1` dominates `Sage`, `Jev`, `attest` and `SPX-CD Pro`; `Mercury Decide` also dominates all four. Full dominator lists (cheapest first) are in the CSV.

---

## 5. Best pick by budget

**Not one list across subsets.** Cross-subset picks are labelled.

| Question | Pick | Subset | Intel | Cost /1k | Why |
|---|---|---|---:|---:|---|
| Lowest-cost usable | **Instinct Dual 4B** | A4P | 28.3 | $0.0068 | Cheapest API; low Intelligence, nearest the usable floor |
| Best value ≤ $0.02 (strict, tariff) | **d1** | full | 62.1 | $0.0173 | Highest-Intelligence **tariff-priced** row below two cents |
| Best value ≤ $0.02 (including estimates) | **Mercury Decide** | full | **65.9** | $0.0184 | 3.8 points above d1, but **estimate-priced** |
| Best value $0.02–$0.08 (strict) | **wity-1** | full | **70.3** | $0.0236 | Highest full-set Intelligence — **breaks the 1.233 s cap**. If latency matters: **Jev 1.13.0** (63.6 @ $0.0323, 0.24 s) |
| Highest Intelligence | **GPT-6 Luna (medium)** | A4P | **96.9** | $0.1130 | **Outside class** (3.5× cost, 3.0× latency); a general LLM, not Jev-class |
| Highest Intelligence, full set | **wity-1** | full | 70.3 | $0.0236 | No full-set offering exceeds 70.3 |
| Best under ≤1.233 s (strict) | **Jev 1.13.0** | full | 63.6 | $0.0323 | `wity-1` drops; A5P best is OpenAI Decisions (56.9 @ $0.0517) |
| Best under ≤0.5 s (strict) | **d1** (full) / **Instinct** (A4P) | — | 62.1 / 47.8 | $0.0173 / $0.0154 | Autoloops (0.58 s) and GLiDE (0.74 s) drop |

---

## 6. What would change the ranking

- **Missing models.** `Perplexity Decider v1.1 27B` (Intelligence 75.72) and `Cloudflare Clef 27B` (59.08) exist only on JevBench's **self-hosted open-weights board** (GPU-rental basis), not the hosted-API board; **not comparable** on the cost axis. AWS Strands Decider 2B, PostHog Jeeves 9B, Kev and Laya appear only in Arize's benchmark. No Anthropic/Meta/Mistral decision endpoint is on the board; Google's only plotted entry is a general LLM.
- **Subset membership.** Moving a model between S∪P, A4∪P and A5∪P changes both axes. `OpenAI Decisions` sits on A5∪P with an unexplained offset; treat its 56.9 as scale-uncertain.
- **Benchmark version.** The artifact marks the v1.5.x subsets retired and does not validate a v1.5→v1.6 conversion, so carried v1.5 rows (Drex) stay excluded.
- **Token length.** 23 items (~77k–81k input tokens) are refused by 32k-context systems. *Observed:* Mercury returned HTTP 422 on all 23 and they are counted as failures. *Plausible explanation:* context limit, not judgment. *What would distinguish:* whether those items score at chance for systems that truncate and answer (e.g. decider-4b v2) versus refuse. Cost and Intelligence also use **different denominators** for these items — cost is on the "common basis" excluding items outside the Jev reference input range, while Intelligence counts refusals — which the frontier does not correct for.
- **Calibration.** Not on the y-axis. On a thresholding objective, `Instinct` (C 93.2) and `SPX-CD Pro` (C 92.4) lead, while `Mercury` (81.3) and `attest` (73.8) trail; that reorders the choices.
- **Latency.** A ≤1.233 s ceiling moves `Jev 1.13.0` onto the strict full-set frontier and swaps `GPT-6 Luna` for `Fastino GLiDE` on A4∪P.
- **Enterprise / volume pricing.** Only public list prices held ≥30 days are scored. `SPX-CD`'s own billed figure is **half** the scored cost; `Mercury` is free-only and priced from a proxy; `attest` was repriced off a base model. Real contracts could reorder the mid band.
- **Estimate vs tariff.** The strict full-set frontier is `d1 → wity-1`; including estimates adds `Mercury Decide`.

---

## 7. Excluded and non-comparable

### 7.1 Same benchmark, different measurement mode (self-hosted / open weights)
JevBench's open-weights board uses a GPU-rental cost basis, not an API tariff: **Perplexity Decider v1.1 27B** (I 75.72, est. $0.217/1k), **Cloudflare Clef** (59.08, est. $0.249/1k), **Kev 27B** (64.16, est. $0.529/1k). Not merged.

### 7.2 Different benchmarks (not merged; URLs)
| Benchmark | Date | URL |
|---|---|---|
| Arize decision-model benchmark | 2026-10-07 | https://arize.com/blog/decision-model-benchmark/ |
| AIM System One Index | 2026-10-01 | https://aimultiple.com/system-one |
| TypedBench (DFKI) | 2026-10-08 | https://newx.sg/paper/detail/32102908-c3c8-11f1-b84c-00163e10baa7 |
| Hugging Face Decision Index | rolling | https://huggingface.co/ |

Note: Arize's Clef row states **$0.223/1k** on Workers AI; the JevBench open board states **$0.249/1k** on its GPU basis. Different cost bases — not reconciled.

### 7.3 Incompatible metric / unavailable cost
BB-Qwen3.5-4B-LoRA (no cost); classifier.dev (Jev wrapper); Drex v1.5 (stale scale). Vendor self-reported claims (Microsoft's 36-benchmark accuracy, TypeSafe's 193×/445× headline) are excluded.

### 7.4 Live availability via OpenRouter (probed 2026-10-13)
OpenRouter's decisions namespace (`POST /api/alpha/decisions`) is a **separate registry** from its LLM catalog: the standard `/api/v1/models` list and `?fmt=decisions` do not expose it, and standard chat slugs (e.g. `openai/gpt-6-luna`, `typesafe/jev-router`) are rejected. A bounded slug probe confirmed **15 callable decision slugs / 13 distinct models**: `typesafe/jev-1.13`, `inception/mercury-decide` (+`:free`), `liquid/d1`, `openai/gpt-6-luna-decisions`, `cloudflare/clef`, `cloudflare/clef-flash`, `cloudflare/clef-omni`, `microsoft/microsoft-decision-1`, `perplexity/pplx-decider-v1.1-27b`, `nace-ai/drex-v2.0`, `nace-ai/drex-v1.5`, `upstage/solar-decide-flash`, `upstage/solar-decide`. Full list, returned build ids, providers and observed probe costs: `openrouter-decisions-roster.json`. **Probe costs are for a 66–384-token state and are not comparable to JevBench per-decision costs.** Most JevBench API-board rows (Wity, Sage, attest, SPX-CD, Instinct, Vansa, Fastino, Autoloops, the SimpleJev/openjev demos, and the general-LLM rows) are **not** on this gateway; they sit behind their own endpoints.

---

## 8. Quality checks

| Check | Result |
|---|---|
| No strict-frontier model dominated by another included model | ✅ by construction and by the recomputed map |
| Same Intelligence metric everywhere | ✅ JevBench Intelligence; no composites on the y-axis |
| Same cost unit everywhere | ⚠️ nominally USD/1k, but SPX-CD Flash/Pro use the 600-item A4∪P basis (footnoted) |
| Composite never presented as Intelligence | ✅ composite/capability shown only as context |
| Token prices not silently converted | ✅ estimates marked (triangles) and excluded from strict frontier |
| Three subsets not merged | ✅ three frontiers, three panels, cross-subset picks labelled |
| Exclusions stated with reason | ✅ §2.4, §7 |
| Per-row vintage + source URL | ✅ in `pareto-table.csv` (URL column); §2 gives host + date |
| Estimate vs tariff kept separate | ✅ `Kind` column, marker shape, strict vs estimate-inclusive frontier |

**Known limits.** (1) Live board is revised often; this is a 2026-10-13 snapshot and the board revision string could not be corroborated from the published artifact (`published_at` 2026-10-06). (2) Intelligence/calibration quoted to published 1-dp. (3) Latency is corroborated for only 7 rows from the published artifact; the rest come from the board page. (4) `attest-31B-v1.0`'s full-set membership is board-asserted, not re-published in the artifact. (5) Full/A4/A5 cannot be ordered against one another; the A4↔A5 equating is unexplained. (6) Counting long-context refusals against a model is the benchmark's policy but a real confound.

---

## 9. Methodology review record (2026-10-13)

Three independent, fresh-context, read-only reviewers audited this deliverable against the task's rules and repo `AGENTS.md`: **fidelity**, **provenance**, **discipline**. Their verified findings and the corrections applied:

| # | Finding (lens) | Correction applied |
|---|---|---|
| 1 | Chart x-limits swapped → panel B silently dropped points (fidelity, critical) | `make_chart.py` rewritten; limits derived per panel from data; three panels now |
| 2 | Estimates inside the "strict" frontier (fidelity/discipline, high) | Strict frontier is tariff-only; Mercury labelled estimate extension |
| 3 | A4∪P merged with A5∪P (fidelity/discipline, high) | Split into three subsets; separate frontiers and panels |
| 4 | Equating offset cited wrongly (−2.21 vs actual `G_med` +2.5734); A5 unexplained (provenance, high) | §1.4 rewritten; equating marked unverified; A5 kept separate |
| 5 | Wrong "highest Intelligence below $0.02" pick (provenance, high) | §5 corrected: tariff-only pick `d1`; `Mercury` noted as estimate |
| 6 | Report vs recomputed dominators disagreed (both, medium) | `Dominated by` now lists all dominators from `build_pareto.py` |
| 7 | `class` field disagreed with report (provenance, medium) | GLiNER and OpenAI Decisions set to in-class; caps recomputed |
| 8 | Latency cap written "2× Jev" but derived from v1.5 (both, medium) | §1.5 names the fixed v1.5.7 reference |
| 9 | Intelligence-axis definition incomplete (both, low) | §1.2 gives the per-type / equal-mean / tier-weighted definition |
| 10 | `price_kind` taxonomy dropped `mixed` (discipline, low) | §1.3 adds `mixed` |
| 11 | No secondary calibration chart (discipline, low) | `pareto-calibration.png` added |
| 12 | Provenance fields not separate (discipline, medium) | CSV gains dispatched/answered/failed; kept independent of price |
| 13 | Mechanism vs discriminating evidence (discipline, low) | §6 token-length paragraph restructured |
| 14 | Unverifiable corroboration claim (provenance, low) | §1.1/§8 softened; per-row corroboration limits stated |

**Not a defect, left as declared limits:** the A4/A5 equating remains unverified (taken as published); 22 of 28 latency values rest on the board page rather than the published artifact; `attest-31B` subset is board-asserted.
