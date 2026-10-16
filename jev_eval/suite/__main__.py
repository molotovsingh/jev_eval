"""CLI for the stable evaluation suite. See jev_eval/suite/__init__.py and README.md."""

from __future__ import annotations

import argparse
import json
import sys

from jev_eval.suite import adapters, fixtures, leaderboard, legacy, pareto, runner, scoring


def _runs():
    for fx_dir in sorted(runner.RUNS.glob("*")):
        for m_dir in sorted(fx_dir.glob("*")):
            for mode_dir in sorted(m_dir.glob("*")):
                if (mode_dir / "manifest.json").exists():
                    yield fx_dir.name, m_dir.name, mode_dir.name


def cmd_list(_):
    print("fixtures:")
    for f in fixtures.FIXTURES.values():
        print(f"  {f.id:18s} modes={sorted(f.modes)}  {'[confidential] ' if f.confidential else ''}{f.description[:90]}...")
    print("models:")
    for k, v in adapters.load_registry().items():
        print(f"  {k:24s} {v['adapter']:22s} {v['request_model']}  build={v.get('required_build')}")
    print("runs:")
    for fx, m, mode in _runs():
        print(f"  {fx:18s} {m:24s} {mode}")


def cmd_run(a):
    out = runner.run(a.fixture, a.model, a.mode, pilot=a.pilot, workers=a.workers, request_cap=a.request_cap, usd_cap=a.usd_cap)
    print(json.dumps(out, indent=1))
    if not a.no_score and not a.pilot:
        cmd_score(argparse.Namespace(fixture=a.fixture, model=a.model, mode=a.mode))


def cmd_score(a):
    for fx, m, mode in _runs():
        if fx == a.fixture and (a.model in (None, m)) and (a.mode in (None, mode)):
            if (runner.RUNS / fx / m / mode / "INCOMPLETE.md").exists():
                print(f"skip {fx}/{m}/{mode}: marked INCOMPLETE"); continue
            card = scoring.scorecard(fx, m, mode)
            p = scoring.scorecard_path(fx, m, mode)
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(scoring.dumps(card), encoding="utf-8")
            print(f"wrote {p.relative_to(runner.DATA.parent)}")
    cmd_leaderboard(None)


def cmd_leaderboard(_):
    print(f"wrote {leaderboard.write().relative_to(runner.DATA.parent)}")


def cmd_compare(a):
    cards = []
    for p in sorted((scoring.SCORECARDS / a.fixture).glob(f"*__{a.mode}.json")):
        cards.append(json.loads(p.read_text(encoding="utf-8")))
    if not cards:
        sys.exit(f"no scorecards for {a.fixture}/{a.mode}; run `score` first")
    if a.fixture == "legal_grounding_v1":
        cols = [("false clear", lambda c: c["metrics"]["headline_test"]["false_clearance_rate"]),
                ("FC 95%", lambda c: c["metrics"]["headline_test"]["false_clearance_rate_ci95"]),
                ("accuracy", lambda c: c["metrics"]["headline_test"]["accuracy"]),
                ("acc 95%", lambda c: c["metrics"]["headline_test"]["accuracy_ci95"]),
                ("macro F1", lambda c: c["metrics"]["headline_test"]["macro_f1"]),
                ("AUC sup", lambda c: c["metrics"]["headline_test"]["auc_supported_vs_rest"]),
                ("C->NE", lambda c: c["metrics"]["headline_test"]["contradicted_as_not_established"]),
                ("NE->C", lambda c: c["metrics"]["headline_test"]["not_established_as_contradicted"])]
    elif a.fixture == "legal_t1_v1":
        cols = [("AUC", lambda c: c["metrics"]["headline_test"]["auc_unsupported"]),
                ("AUC 95%", lambda c: c["metrics"]["headline_test"]["auc_ci95"]),
                ("accuracy", lambda c: c["metrics"]["headline_test"]["all_item_accuracy"]),
                ("caught", lambda c: c["metrics"]["headline_test"]["unsupported_caught"]),
                ("false alarms", lambda c: c["metrics"]["headline_test"]["supported_wrongly_flagged"]),
                ("modal caught", lambda c: c["metrics"]["planted_caught_by_subtype_all_splits"].get("modal"))]
    else:
        cols = [("gate", lambda c: c["metrics"]["headline"]["gate_agreement"]),
                ("gate 95%", lambda c: c["metrics"]["headline"]["gate_agreement_ci95"]),
                ("recall", lambda c: c["metrics"]["headline"]["critical_recall"]),
                ("false crit", lambda c: c["metrics"]["headline"]["false_criticals"]),
                ("credit exact", lambda c: c["metrics"]["headline"]["credit_exact"]),
                ("ECE", lambda c: c["metrics"]["headline"]["credit_ece"]),
                ("says critical", lambda c: c["metrics"]["headline"]["verdict_critical_share_of_calls"])]
    cols += [("$/call", lambda c: c["ops"]["cost_per_call_usd"]), ("tok/call", lambda c: c["ops"]["input_tokens_per_call"]),
             ("p50 s", lambda c: c["ops"]["p50_latency_s"]), ("failed", lambda c: c["ops"]["failed"])]
    print(f"{a.fixture} / {a.mode}   baselines: {cards[0]['baselines']}")
    print(f"{'model':24s}" + "".join(f"{n:>16s}" for n, _ in cols))
    for c in cards:
        print(f"{c['model_id']:24s}" + "".join(f"{str(f(c)):>16s}" for _, f in cols))


def cmd_paired(a):
    print(json.dumps(scoring.paired(a.fixture, a.mode, a.a, a.b), indent=1))


def cmd_pareto(_):
    print(json.dumps(pareto.build(), indent=1))


def cmd_verify(_):
    """Every fixture hash, every run manifest, and every stored scorecard recomputed byte-for-byte."""
    problems = 0
    for f in fixtures.FIXTURES.values():
        try:
            f.verify(); print(f"ok   fixture {f.id}")
        except fixtures.FixtureIntegrityError as e:
            problems += 1; print(f"FAIL fixture {e}")
    for fx, m, mode in _runs():
        if (runner.RUNS / fx / m / mode / "INCOMPLETE.md").exists():
            print(f"skip run {fx}/{m}/{mode}: marked INCOMPLETE (not scored)"); continue
        p = scoring.scorecard_path(fx, m, mode)
        try:
            fresh = scoring.dumps(scoring.scorecard(fx, m, mode))
        except Exception as e:
            problems += 1; print(f"FAIL run {fx}/{m}/{mode}: {e}"); continue
        if not p.exists():
            problems += 1; print(f"FAIL {fx}/{m}/{mode}: no stored scorecard"); continue
        same = p.read_text(encoding="utf-8") == fresh
        problems += not same
        print(f"{'ok  ' if same else 'FAIL'} scorecard {fx}/{m}/{mode}")
    current = leaderboard.is_current()
    problems += not current
    print(f"{'ok  ' if current else 'FAIL'} leaderboard {leaderboard.PATH.name}" + ("" if current else " is stale: run `leaderboard`"))
    print("verify:", "PASS" if problems == 0 else f"FAIL ({problems})")
    sys.exit(1 if problems else 0)


def cmd_import(a):
    for line in legacy.import_all(overwrite=a.overwrite):
        print(line)


def main():
    ap = argparse.ArgumentParser(prog="python3 -m jev_eval.suite")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list").set_defaults(fn=cmd_list)
    r = sub.add_parser("run"); r.set_defaults(fn=cmd_run)
    r.add_argument("--fixture", required=True); r.add_argument("--model", required=True); r.add_argument("--mode", required=True)
    r.add_argument("--pilot", action="store_true"); r.add_argument("--workers", type=int, default=4)
    r.add_argument("--request-cap", type=int); r.add_argument("--usd-cap", type=float, default=1.00)
    r.add_argument("--no-score", action="store_true")
    s = sub.add_parser("score"); s.set_defaults(fn=cmd_score)
    s.add_argument("--fixture", required=True); s.add_argument("--model"); s.add_argument("--mode")
    c = sub.add_parser("compare"); c.set_defaults(fn=cmd_compare)
    c.add_argument("--fixture", required=True); c.add_argument("--mode", required=True)
    pr = sub.add_parser("paired"); pr.set_defaults(fn=cmd_paired)
    pr.add_argument("--fixture", required=True); pr.add_argument("--mode", required=True)
    pr.add_argument("--a", required=True); pr.add_argument("--b", required=True)
    sub.add_parser("leaderboard").set_defaults(fn=cmd_leaderboard)
    sub.add_parser("pareto").set_defaults(fn=cmd_pareto)
    sub.add_parser("verify").set_defaults(fn=cmd_verify)
    i = sub.add_parser("import-legacy"); i.set_defaults(fn=cmd_import); i.add_argument("--overwrite", action="store_true")
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
