#!/usr/bin/env python3
"""
Pareto analysis of hosted AI decision models (System One / decision APIs).

Single primary benchmark: JevBench by Benchmark Heaven, v1.6.1 scoring scale.
Snapshot: live API board, accessed 2026-10-13.
Source: https://benchmarkheaven.com/jev-models/api  (bar rows + "Every API
offering we have measured" table). Seven rows are also present in the published
v1.6.1 artifact (fstandhartinger/model-market-comparison) and match it exactly;
the remaining rows are cross-checked against the board page snapshot only.

Intelligence axis  = JevBench "Intelligence": chance-corrected competence
                     computed per request type, then the equal mean over the
                     types present; tier-weighted within a type. NOT the
                     JevBench Composite (which blends I/C/Speed/Cost).
Cost axis          = JevBench "Score cost" in USD per 1,000 decisions.
Calibration        = JevBench "Calibration" (reported separately).
Latency            = JevBench median adjusted p50, seconds (separate).

Evaluation subsets (three, kept distinct):
  full  = S | P  = 1,200 sealed + 300 public = 1,500 decisions
  A4P   = A4 | P = 600 decisions, equated to the v1.6.1 scale
  A5P   = A5 | P = 600 decisions, equated to the v1.6.1 scale
The script refuses to merge any of the three, and refuses to merge the
estimate-priced rows into the strict frontier (rule 4).

Corrections applied after the methodology review (2026-10-13):
  - three subsets, not two; OpenAI Decisions (A5P) is not merged with A4P
  - strict frontier excludes estimate-priced rows; estimate-inclusive is a
    labelled sensitivity
  - "dominated_by" is the full set of dominators, not an arbitrary one
  - class flag reconciled with the cost cap
  - price_kind 'mixed' retained
"""
import json
import os

# ---------------------------------------------------------------------------
# Dataset. One dict per hosted API offering on the live JevBench API board.
# subset: "full" = S|P 1,500 items; "A4P"/"A5P" = equated 600-item subsets.
# kind:   "tariff" (bookable list price x measured tokens)
#         "estimate" (base-model / proxy price x measured tokens)
#         "mixed" (part tariff, part estimate)
# ---------------------------------------------------------------------------
ROWS = [
    # ---- full 1,500-item set ------------------------------------------------
    dict(key="d1", model="d1", provider="Liquid AI", subset="full", cls="jev",
         intel=62.1, calib=86.8, cost=0.0173, latency=0.27, composite=73.0, capability=74.4,
         kind="tariff", list_price="USD 0.04 / 1M input, no output",
         date="2026-10-06", url="https://www.liquid.ai/blog/d1-decision-model",
         note="Full public API tariff; no output tokens."),
    dict(key="mercury-decide", model="Mercury Decide", provider="Inception (via OpenRouter)",
         subset="full", cls="jev", intel=65.9, calib=81.3, cost=0.0184, latency=0.33,
         composite=72.4, capability=73.6, kind="estimate",
         list_price="none bookable; priced from inception/mercury-2.5 USD 0.04/1M in, USD 0.15/1M out",
         date="2026-10-07", url="https://openrouter.ai/inception/mercury-decide:free",
         note="Served free-only; usage.cost was 0 on all 1,500 calls. Cost is a labelled estimate from the same operator's cheapest published tariff. 23 over-long items refused (context limit) and counted as failures."),
    dict(key="microsoft-decision-1", model="Microsoft-Decision-1", provider="Microsoft (Azure Foundry)",
         subset="full", cls="jev", intel=57.2, calib=84.4, cost=0.0193, latency=0.46,
         composite=69.1, capability=70.8, kind="tariff",
         list_price="USD 0.042 / 1M input, output free",
         date="2026-10-06", url="https://commandline.microsoft.com/microsoft-decision-1-model-foundry/",
         note="21 context-limit failures kept in the denominator."),
    dict(key="wity-1", model="wity-1 (reasoning auto)", provider="Wity", subset="full", cls="outside-latency",
         intel=70.3, calib=87.9, cost=0.0236, latency=1.57, composite=70.8, capability=79.1,
         kind="tariff", list_price="USD 0.042 / 1M input, output free",
         date="2026-10-06", url="https://wity.alphanimble.com/",
         note="Inside the cost cap; median latency 2.6x the fixed Jev v1.5 reference, so outside the Jev-class latency cap."),
    dict(key="sage-1.3.0", model="Sage 1.3.0", provider="Levanto Labs", subset="full", cls="jev",
         intel=65.6, calib=91.6, cost=0.0247, latency=0.15, composite=74.0, capability=78.6,
         kind="estimate", list_price="USD 0.05 / 1M input, USD 10 / 1M output (top tier)",
         date="2026-10-05", url="https://levanto.ai",
         note="List tariff is real; the benchmark records the scored cost as an estimate."),
    dict(key="jev-1.13.0", model="Jev 1.13.0", provider="TypeSafe AI", subset="full", cls="jev",
         intel=63.6, calib=90.6, cost=0.0323, latency=0.24, composite=71.5, capability=77.1,
         kind="tariff", list_price="USD 0.042 / 1M input, output free",
         date="2026-10-05", url="https://docs.typesafe.ai",
         note="Reference system for JevBench's Jev-class cost/latency caps (fixed to the v1.5 measurement; Jev's v1.6 p50 is 0.24 s)."),
    dict(key="spx-cd-flash", model="SPX-CD Flash", provider="SurdAI", subset="full", cls="jev",
         intel=58.4, calib=90.2, cost=0.0395, latency=0.98, composite=66.7, capability=74.3,
         kind="estimate", list_price="USD 0.04 / 1M input (conservative high; provider's own billed figure is half)",
         date="2026-10-06", url="https://surd.ai",
          note="Public-beta overage tariff; three dated vendor readings conflict, benchmark uses the per-model maximum. Provider's own billed figure is exactly half this row. COST BASIS CAVEAT: the live tooltip prices this row on the A4|P 600-item basis (591/600), not the 1,500-item basis."),
    dict(key="attest-31b-v1.0", model="attest-31B-v1.0", provider="attest", subset="full", cls="jev",
         intel=65.2, calib=73.8, cost=0.0434, latency=0.11, composite=68.0, capability=69.5,
         kind="estimate", list_price="USD 0.048 / 1M input, output free (effective 2026-10-11, <30 days)",
         date="2026-10-12", url="https://attest.engineering/model",
         note="Customer list price younger than the 30-day rule, so priced from the google/gemma-4-31b-base-model reference instead. Subset is full (1,500) per the board status table; the cached v1.6.1 artifact does not re-publish this row's per-item coverage, so the subset is board-asserted rather than independently corroborated."),
    dict(key="fastino-gliner-2-5-decide", model="Fastino GLiNER-2.5-Decide", provider="Fastino",
         subset="full", cls="jev", intel=7.0, calib=62.1, cost=0.0640, latency=0.44,
         composite=0.3, capability=34.6, kind="mixed",
         list_price="USD 0.15 / 1M input (conservative high; vendor sources conflict 0.03 vs 0.15)",
         date="2026-10-05", url="https://fastino.ai/",
         note="340M English classifier, not built for multi-step reasoning; 23 very long items exceed its context. Cost is 'mixed' per the board (part tariff, part estimate)."),
    dict(key="spx-cd-pro", model="SPX-CD Pro", provider="SurdAI", subset="full", cls="outside-cost",
         intel=64.9, calib=92.4, cost=0.0790, latency=1.13, composite=47.7, capability=78.6,
         kind="estimate", list_price="USD 0.08 / 1M input (conservative high; provider's own billed figure is half)",
         date="2026-10-06", url="https://surd.ai",
         note="Cost 2.4x the fixed Jev v1.5 reference, outside the Jev-class cost cap. COST BASIS CAVEAT: the live tooltip prices this row on the A4|P 600-item basis (591/600), not the 1,500-item basis."),

    # ---- equated A4|P subset (600 items) ------------------------------------
    dict(key="instinct-dual-4b", model="Instinct Dual 4B", provider="ZooWork", subset="A4P", cls="jev",
         intel=28.3, calib=86.1, cost=0.0068, latency=0.23, composite=18.0, capability=57.2,
         kind="tariff", list_price="USD 0.01 / 1M input, output free",
         date="2026-10-06", url="https://github.com/fstandhartinger/jevbench/issues/123",
         note="Cheapest API on the board."),
    dict(key="jevact", model="JevAct", provider="einptein (author-hosted demo)", subset="A4P", cls="jev",
         intel=10.1, calib=47.4, cost=0.0112, latency=0.80, composite=1.1, capability=28.8,
         kind="estimate", list_price="base-model reference (no bookable tariff)",
         date="2026-10-06", url="https://github.com/fstandhartinger/jevbench/issues/66",
         note="jev1-2b-v2."),
    dict(key="system-one-open", model="system-one-open", provider="mithalouni (author-hosted demo)",
         subset="A4P", cls="jev", intel=27.9, calib=75.9, cost=0.0114, latency=1.02,
         composite=16.4, capability=51.9, kind="estimate",
         list_price="v1.5 measured-input proxy; no exact base-model floor",
         date="2026-10-06", url="https://github.com/mithalouni/system-one-open",
         note="Gemma 4 E2B LoRA on an L4."),
    dict(key="instinct", model="Instinct", provider="ZooWork", subset="A4P", cls="jev",
         intel=47.8, calib=93.2, cost=0.0154, latency=0.29, composite=62.2, capability=70.5,
         kind="tariff", list_price="USD 0.03 / 1M input, output free",
         date="2026-10-06", url="https://github.com/fstandhartinger/jevbench/issues/69",
         note="Qwen3.8-27B; operator-reported base, weights not verifiable."),
    dict(key="vansa-3.4", model="Vansa-3.4", provider="Vansa", subset="A4P", cls="jev",
         intel=40.9, calib=86.5, cost=0.0186, latency=0.15, composite=42.6, capability=63.7,
         kind="tariff", list_price="USD 0.034 / 1M input, output free",
         date="2026-10-06", url="https://vansa.org",
         note="Base Qwen3.5-4B self-reported."),
    dict(key="decision-machine-1", model="decision-machine-1", provider="milliseconds.ai", subset="A4P", cls="jev",
         intel=13.1, calib=79.2, cost=0.0245, latency=0.17, composite=2.4, capability=46.1,
         kind="tariff", list_price="USD 0.04 / 1M input, output free",
         date="2026-10-06", url="https://www.milliseconds.ai",
         note=""),
    dict(key="kushal-gemma4-31b-it-autoloops", model="Autoloops - Gemma 4 31B IT", provider="Autoloops",
         subset="A4P", cls="outside-cost", intel=58.1, calib=87.3, cost=0.0965, latency=0.58,
         composite=40.2, capability=72.7, kind="tariff",
         list_price="USD 0.20 / 1M input, USD 0.45 / 1M output",
         date="2026-10-06", url="https://www.autoloops.ai",
         note="Cost 3.0x the fixed Jev v1.5 reference; outside the class cost cap."),
    dict(key="gpt-6-luna-low", model="GPT-6 Luna (low reasoning)", provider="OpenAI", subset="A4P",
         cls="outside-class", intel=96.6, calib=99.0, cost=0.1081, latency=1.85,
         composite=40.5, capability=97.8, kind="tariff",
         list_price="USD 0.10 / 1M input, USD 0.50 / 1M output",
         date="2026-10-06", url="https://developers.openai.com/api/docs/models/gpt-6-luna",
         note="General-purpose reasoning LLM used as a decision endpoint. Cost 3.3x and latency 3.0x the fixed Jev v1.5 reference; outside the class envelope."),
    dict(key="gpt-6-luna", model="GPT-6 Luna (medium reasoning)", provider="OpenAI", subset="A4P",
         cls="outside-class", intel=96.9, calib=100.0, cost=0.1130, latency=1.82,
         composite=39.2, capability=98.4, kind="tariff",
         list_price="USD 0.10 / 1M input, USD 0.50 / 1M output",
         date="2026-10-06", url="https://developers.openai.com/api/docs/models/gpt-6-luna",
         note="Cost 3.5x and latency 3.0x the fixed Jev v1.5 reference; outside the class envelope."),
    dict(key="fastino-glide", model="Fastino GLiDE", provider="Fastino", subset="A4P",
         cls="outside-cost", intel=66.1, calib=88.0, cost=0.1374, latency=0.74,
         composite=30.6, capability=77.0, kind="tariff",
         list_price="USD 0.15 / 1M input, output free",
         date="2026-10-06", url="https://fastino.ai/",
         note="Cost 4.3x the fixed Jev v1.5 reference; outside the class cost cap."),
    dict(key="openjev-sglang", model="openjev-sglang Qwen3.6-35B-A3B", provider="ekzhang (author-hosted demo)",
         subset="A4P", cls="outside-class", intel=38.8, calib=78.6, cost=0.1398, latency=1.26,
         composite=15.4, capability=58.7, kind="estimate",
         list_price="base-model market reference (operator tariff excluded by 30-day rule)",
         date="2026-10-06", url="https://github.com/ekzhang/openjev-sglang",
         note="Cost 4.3x and latency 2.1x the fixed Jev v1.5 reference; outside the class envelope."),
    dict(key="simplejev-qwen3.6-35b-a3b", model="SimpleJev Qwen3.6-35B-A3B", provider="featherless-ai (author-hosted demo)",
         subset="A4P", cls="outside-class", intel=56.3, calib=80.3, cost=0.1451, latency=1.25,
         composite=27.6, capability=68.3, kind="estimate",
         list_price="base-model market reference (operator tariff excluded by 30-day rule)",
         date="2026-10-06", url="https://github.com/featherless-ai/simple-jev",
         note="Cost 4.5x and latency 2.03x the fixed Jev v1.5 reference; outside the class envelope."),
    dict(key="gpt-5.6-luna", model="GPT-5.6 Luna (low reasoning)", provider="OpenAI", subset="A4P",
         cls="outside-class", intel=94.1, calib=94.9, cost=0.2127, latency=1.59,
         composite=21.4, capability=94.5, kind="tariff",
         list_price="USD 0.20 / 1M input, USD 1.20 / 1M output",
         date="2026-10-06", url="https://developers.openai.com/api/docs/models/gpt-5.6-luna",
         note="General-purpose reasoning LLM; cost 6.6x and latency 2.6x the fixed Jev v1.5 reference."),
    dict(key="gemini-3.1-flash-lite", model="Gemini 3.1 Flash-Lite", provider="Google", subset="A4P",
         cls="outside-class", intel=58.6, calib=60.9, cost=0.2295, latency=0.96,
         composite=16.9, capability=59.8, kind="tariff",
         list_price="USD 0.25 / 1M input, USD 1.50 / 1M output",
         date="2026-10-06", url="https://ai.google.dev/gemini-api/docs/models/gemini-3.1-flash-lite",
         note="General-purpose LLM; cost 7.1x the fixed Jev v1.5 reference."),
    dict(key="deepseek-flash", model="DeepSeek V4.1 Flash (thinking)", provider="DeepSeek", subset="A4P",
         cls="outside-class", intel=94.7, calib=100.0, cost=0.4801, latency=2.04,
         composite=7.1, capability=97.4, kind="tariff",
         list_price="USD 0.15 / 1M input, USD 0.60 / 1M output",
         date="2026-10-06", url="https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash",
         note="Cost 14.9x and latency 3.3x the fixed Jev v1.5 reference."),
    dict(key="simplejev-qwen3.8-27b", model="SimpleJev Qwen3.8-27B", provider="featherless-ai (author-hosted demo)",
         subset="A4P", cls="outside-class", intel=52.9, calib=90.3, cost=0.6868, latency=1.21,
         composite=3.2, capability=71.6, kind="estimate",
         list_price="base-model market reference (operator tariff excluded by 30-day rule)",
         date="2026-10-06", url="https://github.com/featherless-ai/simple-jev",
         note="Cost 21.3x the fixed Jev v1.5 reference."),
    dict(key="qwen3.8-27b", model="Qwen3.8 27B (Chutes TEE)", provider="Qwen / Chutes", subset="A4P",
         cls="outside-class", intel=96.4, calib=100.0, cost=2.1784, latency=7.09,
         composite=0.0, capability=98.2, kind="estimate",
         list_price="base-model market reference (operator tariff excluded by 30-day rule)",
         date="2026-10-06", url="https://huggingface.co/Qwen/Qwen3.8-27B",
         note="Cost 67.4x and latency 11.5x the fixed Jev v1.5 reference. Highest Intelligence on the A4P subset; lowest composite because of the cost gate."),

    # ---- equated A5|P subset (600 items) ------------------------------------
    dict(key="openai-decisions", model="OpenAI Decisions (gpt-6-luna)", provider="OpenAI",
         subset="A5P", cls="jev", intel=56.9, calib=90.1, cost=0.0517, latency=0.30,
         composite=62.5, capability=73.5, kind="tariff",
         list_price="USD 0.10 / 1M input, no output/cache charges",
         date="2026-10-06", url="https://developers.openai.com/api/docs/guides/decisions",
         note="Public beta. Takes one block of text plus questions, not Jev's named-field format. Measured on the A5|P equated subset, a different item draw from A4|P; not merged with it."),
]

# Dispatched / answered / failed, kept as separate provenance facts (AGENTS 10).
# None = not captured in the cached artifacts. These are model-response facts and
# are independent of price.
PROVENANCE = {
    "sage-1.3.0":            dict(dispatched=1500, answered=1500, failed=0),
    "mercury-decide":        dict(dispatched=1500, answered=1477, failed=23),
    "jev-1.13.0":            dict(dispatched=1500, answered=1477, failed=23),
    "wity-1":                dict(dispatched=1500, answered=1500, failed=0),
    # spx-cd-flash / spx-cd-pro: cost is on the A4|P 600-item basis, so dispatched/
    # answered on the 1,500-item basis cannot be asserted; left as not captured.
    "fastino-gliner-2-5-decide": dict(dispatched=1500, answered=1469, failed=31),
    "microsoft-decision-1":  dict(dispatched=1500, answered=1479, failed=21),
    "openai-decisions":      dict(dispatched=600, answered=592, failed=8),
    "instinct":              dict(dispatched=600, answered=591, failed=9),
    "vansa-3.4":             dict(dispatched=600, answered=591, failed=9),
    "decision-machine-1":    dict(dispatched=600, answered=591, failed=9),
    "instinct-dual-4b":      dict(dispatched=600, answered=591, failed=9),
    "kushal-gemma4-31b-it-autoloops": dict(dispatched=600, answered=591, failed=9),
    "gpt-6-luna-low":        dict(dispatched=600, answered=591, failed=9),
    "gpt-6-luna":            dict(dispatched=600, answered=591, failed=9),
    "fastino-glide":         dict(dispatched=600, answered=591, failed=9),
    "gemini-3.1-flash-lite": dict(dispatched=600, answered=591, failed=9),
    "deepseek-flash":        dict(dispatched=600, answered=591, failed=9),
}

# JevBench class caps, fixed to the v1.5 Jev reference (p50 0.62 s; $0.0323/1k):
# cost cap 2x = $0.0646, latency cap 2x = 1.233 s. Jev's v1.6 p50 is 0.24 s.
COST_CAP = 0.0646
LATENCY_CAP = 1.233

SUBSETS = ["full", "A4P", "A5P"]


def pareto(rows, use_estimates=True):
    """Return (frontier_ordered_keys, dominators_map) minimizing cost / maximizing intel.

    Dominators_map lists ALL rows that dominate a given row (strictly cheaper and
    equal-or-higher intelligence), cheapest first.
    """
    pool = [r for r in rows if use_estimates or r["kind"] != "estimate"]
    frontier, dom = [], {}
    for r in rows:  # status computed over the pool for every original row
        if r not in pool:
            dom[r["key"]] = None  # excluded from the strict frontier by rule 4
            continue
        doms = [o for o in pool if o is not r
                and o["cost"] <= r["cost"] and o["intel"] >= r["intel"]
                and (o["cost"] < r["cost"] or o["intel"] > r["intel"])]
        doms.sort(key=lambda o: (o["cost"], -o["intel"]))
        if doms:
            dom[r["key"]] = [o["key"] for o in doms]
        else:
            frontier.append(r["key"])
    frontier = sorted(set(frontier), key=lambda k: next(r["cost"] for r in rows if r["key"] == k))
    return frontier, dom


def build():
    by_key = {r["key"]: r for r in ROWS}
    out = {
        "benchmark": "JevBench (Benchmark Heaven)",
        "benchmark_revision": "v1.6.1 scoring scale (published 2026-10-06)",
        "board_revision": "live API board (revision not present in the published artifact; accessed 2026-10-13)",
        "accessed": "2026-10-13",
        "source_url": "https://benchmarkheaven.com/jev-models/api",
        "item_set_full": "S | P = 1,200 sealed + 300 public = 1,500 decisions",
        "item_set_A4P": "A4 | P = 600 decisions, equated to the v1.6.1 scale",
        "item_set_A5P": "A5 | P = 600 decisions, equated to the v1.6.1 scale",
        "subsets_not_merged": "full / A4P / A5P are distinct evaluation subsets and are not merged",
        "task_mix_items": "Choice 750 / Noul 375 / Score 375 of 1,500",
        "task_mix_metric_weights": "Choice 1/3, Noul 1/3, Score 1/3",
        "tier_weights": "easy 10%, standard 20%, judge 30%, hard 40%",
        "sealed_share_of_intelligence": 0.5,
        "intelligence_axis": ("JevBench Intelligence: chance-corrected competence per request "
                              "type, then the equal mean over the types present; tier-weighted "
                              "within a type. Not the Composite."),
        "cost_unit": "USD per 1,000 decisions",
        "class_caps": {"cost_usd_per_1000": COST_CAP, "median_latency_s": LATENCY_CAP,
                       "reference": "Jev 1.13.0 as measured in v1.5 (p50 0.62 s, $0.0323/1k), x2"},
        "equating_disclosure": (
            "A4|P values are taken as published by the board. Reconstruction from the per-type "
            "cells in the published v1.6.1 artifact shows published = raw + 2.5734 = raw + G_med "
            "for every A4|P row checked, NOT the -2.21/+2.34 pair, which the artifact labels "
            "'Historical v1.6.0 equating offsets, kept for the record'. The A5|P offset does not "
            "fit +2.5734 (OpenAI Decisions implies about +5.79), so A4|P and A5|P are treated as "
            "two distinct subsets and are not merged. The applied equating is UNVERIFIED; "
            "frontier membership is unaffected by a uniform additive shift."),
        "frontiers": {},
        "dominators": {},
        "rows": [],
    }
    for s in SUBSETS:
        subset = [r for r in ROWS if r["subset"] == s]
        f_all, d_all = pareto(subset, use_estimates=True)
        f_str, d_str = pareto(subset, use_estimates=False)
        out["frontiers"][s] = {
            "estimate_inclusive": f_all,
            "strict_tariff_only": f_str,
            "n_rows": len(subset),
        }
        out["dominators"][s] = {"estimate_inclusive": d_all, "strict_tariff_only": d_str}
    for r in ROWS:
        row = dict(r)
        row.update(PROVENANCE.get(r["key"], dict(dispatched=None, answered=None, failed=None)))
        row["inside_cost_cap"] = r["cost"] <= COST_CAP
        row["inside_latency_cap"] = r["latency"] <= LATENCY_CAP
        out["rows"].append(row)
    return out


def main():
    d = build()
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "pareto_data.json"), "w") as f:
        json.dump(d, f, indent=1)
    for s in SUBSETS:
        print(f"--- {s}: {d['frontiers'][s]['n_rows']} rows ---")
        print("  strict (tariff only):", d["frontiers"][s]["strict_tariff_only"])
        print("  estimate-inclusive  :", d["frontiers"][s]["estimate_inclusive"])
    return d


if __name__ == "__main__":
    main()
