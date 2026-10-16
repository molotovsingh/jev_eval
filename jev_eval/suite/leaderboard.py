"""Persistent leaderboard: data/suite/LEADERBOARD.md, rendered only from stored scorecards.

`python3 -m jev_eval.suite leaderboard` writes it; `score` refreshes it; `verify` fails if it is stale. Rankings are
per fixture and mode, never a composite across tasks. Order is by point estimate only; whether two rows really differ
is answered by `paired`, not by rank.
"""

from __future__ import annotations

import json
from pathlib import Path

from jev_eval.suite.scoring import SCORECARDS

PATH = SCORECARDS.parent / "LEADERBOARD.md"

# Frozen in data/DECIDER-ARM-CONTRACT.md before any Decider call: a gate candidate needs its agreement interval above the
# 0.65 majority baseline, or critical recall above Jev's best (2/7) with no loss of agreement. "No loss" is read as
# agreement >= Jev 1.13's agreement on the same mode (the arm the 2/7 came from was Jev 1.13 + requirement).
GATE_BASELINE = 0.65
JEV_BEST_RECALL = 2
GATE_REFERENCE_MODEL = "jev-1.13"


def gate_rule(agreement: float, ci95: list[float] | None, recall_hits: int, reference_agreement: float | None) -> str:
    if ci95 and ci95[0] > GATE_BASELINE:
        return "candidate (interval above 0.65)"
    if recall_hits > JEV_BEST_RECALL and reference_agreement is not None and agreement >= reference_agreement:
        return "candidate (recall > 2/7, no agreement loss)"
    return "no"


def _cards(fixture: str, mode: str) -> list[dict]:
    return [json.loads(p.read_text(encoding="utf-8")) for p in sorted((SCORECARDS / fixture).glob(f"*__{mode}.json"))]


def _ci(c):
    return f"[{c[0]:.2f}, {c[1]:.2f}]" if c else "—"


def _ops(c: dict) -> str:
    o = c["ops"]
    cost = "$0" if not o["cost_per_call_usd"] else f"${o['cost_per_call_usd']:.7f}"
    failed = f" · **{o['failed']} failed**" if o["failed"] else ""
    return f"{cost} | {o['p50_latency_s']:.2f}{failed}"


def _legal() -> list[str]:
    main = _cards("legal_t1_v1", "main")
    control = {c["model_id"]: c["metrics"]["headline_test"]["auc_unsupported"] for c in _cards("legal_t1_v1", "claim_only")}
    main.sort(key=lambda c: (-c["metrics"]["headline_test"]["auc_unsupported"], -c["metrics"]["headline_test"]["all_item_accuracy"]))
    out = ["## Legal claim-checking — `legal_t1_v1` / main (test half: 32 clean, 32 planted claims)", "",
           f"Baselines: majority accuracy {main[0]['baselines']['test_majority_accuracy']}, lexical AUC "
           f"{main[0]['baselines']['test_lexical_auc']}. Ranked by AUC, then accuracy. Claim-only control: the same claims "
           "without the passage; AUC ≤ 0.65 reads passage-driven, ≥ 0.90 claim-internal, otherwise mixed.", "",
           "| # | Model | Build | AUC [95%] | Accuracy | Caught /32 | False alarms | Modal caught | Claim-only AUC | $/call | p50 s |",
           "|---|---|---|---|---|---|---|---|---|---|---|"]
    for i, c in enumerate(main, 1):
        h = c["metrics"]["headline_test"]
        co = control.get(c["model_id"])
        reading = "—" if co is None else f"{co:.3f} ({'passage-driven' if co <= 0.65 else 'claim-internal' if co >= 0.90 else 'mixed'})"
        out.append(f"| {i} | {c['model_id']} | `{c['ops']['builds'][0] if c['ops']['builds'] else '—'}` | "
                   f"{h['auc_unsupported']:.4f} {_ci(h['auc_ci95'])} | {h['all_item_accuracy']:.4f} | {h['unsupported_caught']} | "
                   f"{h['supported_wrongly_flagged']} | {c['metrics']['planted_caught_by_subtype_all_splits'].get('modal')} | "
                   f"{reading} | {_ops(c)} |")
    return out


def _grounding() -> list[str]:
    cards = _cards("legal_grounding_v1", "main")
    if not cards:
        return []
    control = {c["model_id"]: c["metrics"]["headline_test"]["accuracy"] for c in _cards("legal_grounding_v1", "claim_only")}
    cards.sort(key=lambda c: (-c["metrics"]["headline_test"]["accuracy"], c["metrics"]["headline_test"]["false_clearance_rate"]))
    b = cards[0]["baselines"]
    out = ["## Four-way grounding — `legal_grounding_v1` / main (test half: 112 items, Supreme Court of India passages)", "",
           f"Labels: supported / partly_supported / not_established / contradicted. Baselines: majority accuracy "
           f"{b['test_majority_accuracy']}, surface-feature classifier {b['surface_classifier_test_accuracy']}, always-'supported' "
           "false clearance 1.0. Ranked by 4-way accuracy. **False clearance** = non-supported claims passed as supported "
           "(lower is better); check `paired` before reading a difference into it. NE→C = not-established claims called "
           "contradicted (\"unsupported is not automatically contradicted\"). Claim-only accuracy near the majority "
           "baseline means the answers depend on the passage.", "",
           "| # | Model | False clearance [95%] | Accuracy [95%] | Macro F1 | NE→C | C→NE | Claim-only acc | $/call | p50 s |",
           "|---|---|---|---|---|---|---|---|---|---|"]
    for i, c in enumerate(cards, 1):
        h = c["metrics"]["headline_test"]
        co = control.get(c["model_id"])
        out.append(f"| {i} | {c['model_id']} | {h['false_clearance_rate']:.3f} {_ci(h['false_clearance_rate_ci95'])} | "
                   f"{h['accuracy']:.3f} {_ci(h['accuracy_ci95'])} | {h['macro_f1']:.3f} | {h['not_established_as_contradicted']} | "
                   f"{h['contradicted_as_not_established']} | {'—' if co is None else f'{co:.3f}'} | {_ops(c)} |")
    return out


def _gate(mode: str) -> list[str]:
    cards = _cards("case_timeline_v1", mode)
    ref = next((c["metrics"]["headline"]["gate_agreement"] for c in cards if c["model_id"] == GATE_REFERENCE_MODEL), None)
    hits = lambda c: int(c["metrics"]["headline"]["critical_recall"].split("/")[0])
    cards.sort(key=lambda c: (-c["metrics"]["headline"]["gate_agreement"], -hits(c), c["metrics"]["headline"]["false_criticals"]))
    b = cards[0]["baselines"]
    label = {"blind": "blind (no requirement text)", "req": "with requirement text"}[mode]
    out = [f"## Case-timeline gate — `case_timeline_v1` / {label}", "",
           f"20 labelled gate units (7 critical); 251 credit units. Baselines: always-noncritical gate agreement "
           f"{b['gate_majority_always_noncritical']}, always-full credit exact {b['credit_always_full']}. Ranked by gate "
           "agreement, then criticals caught, then fewest false criticals.", "",
           "| # | Model | Gate agreement [95%] | Criticals caught | False criticals | Says critical | Credit exact | ECE | Gate rule | $/call | p50 s |",
           "|---|---|---|---|---|---|---|---|---|---|---|"]
    for i, c in enumerate(cards, 1):
        h = c["metrics"]["headline"]
        rule = gate_rule(h["gate_agreement"], h["gate_agreement_ci95"], hits(c), ref)
        out.append(f"| {i} | {c['model_id']} | {h['gate_agreement']:.2f} {_ci(h['gate_agreement_ci95'])} | {h['critical_recall']} | "
                   f"{h['false_criticals']} | {h['verdict_critical_share_of_calls']:.1%} | {h['credit_exact']:.3f} | "
                   f"{h['credit_ece']:.3f} | {'**' + rule + '**' if rule != 'no' else 'no'} | {_ops(c)} |")
    return out


def render() -> str:
    lines = ["# Leaderboard", "",
             "Generated by `python3 -m jev_eval.suite leaderboard` from `data/suite/scorecards/`; do not edit by hand. "
             "`verify` fails if this file is stale.", "",
             "**Every number is agreement with the fixture's frozen labels, not correctness.** The legal labels were written "
             "and reviewed by AI models; the gate labels come from one unblinded reviewer. Rank follows point estimates: "
             "with 32 legal test pairs and 7 labelled criticals, neighbouring rows usually do not differ — check with "
             "`python3 -m jev_eval.suite paired --fixture F --mode M --a A --b B`.", "",
             "Gate rule (frozen in `data/DECIDER-ARM-CONTRACT.md`): a model is a gate *candidate* if its agreement interval "
             f"lies above {GATE_BASELINE}, or it catches more than {JEV_BEST_RECALL}/7 criticals with agreement no lower than "
             f"{GATE_REFERENCE_MODEL} on the same mode. Candidate is not qualified for production.", ""]
    lines += _legal() + [""] + (_grounding() + [""] if _grounding() else []) + _gate("req") + [""] + _gate("blind") + [""]
    return "\n".join(lines)


def write() -> Path:
    PATH.write_text(render(), encoding="utf-8")
    return PATH


def is_current() -> bool:
    return PATH.exists() and PATH.read_text(encoding="utf-8") == render()
