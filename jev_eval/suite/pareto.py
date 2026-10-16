"""Pareto exports from the stored scorecards: chart-ready CSV + JSON, and a dependency-free SVG scatter per metric.

    python3 -m jev_eval.suite pareto

Quality is the fixture's headline test-half metric; cost is measured USD per call. A point is on the frontier when no
other point of the same fixture is at most as expensive AND at least as good, with one of the two strict. Lower-is-better
metrics (false clearance) invert the comparison. Latency is reported alongside, and a latency-capped frontier is
computed for a 1.0 s ceiling, since operational usefulness is not only cost x quality.

Outputs (data/suite/): pareto.csv, pareto.json, pareto-<fixture>.svg
"""

from __future__ import annotations

import json
from pathlib import Path

from jev_eval.suite.scoring import SCORECARDS

OUT = SCORECARDS.parent
LATENCY_CEILING = 1.0

# fixture -> mode -> list of (metric label, key path, lower_is_better)
METRICS = {
    "legal_t1_v1": {"main": [("AUC (unsupported)", "auc_unsupported", False, "auc_ci95")]},
    "legal_grounding_v1": {"main": [("4-way accuracy", "accuracy", False, "accuracy_ci95"),
                                    ("False clearance (lower better)", "false_clearance_rate", True, "false_clearance_rate_ci95")]},
    "case_timeline_v1": {"req": [("Gate agreement", "gate_agreement", False, "gate_agreement_ci95"),
                                 ("Credit exact", "credit_exact", False, "credit_exact_ci95")]},
}


def cards() -> list[dict]:
    out = []
    for p in sorted(SCORECARDS.glob("*/*.json")):
        c = json.loads(p.read_text(encoding="utf-8"))
        h = c["metrics"].get("headline_test") or c["metrics"].get("headline")
        out.append({"fixture": c["fixture"], "mode": c["mode"], "model": c["model_id"], "headline": h,
                    "cost": c["ops"]["cost_per_call_usd"], "latency": c["ops"]["p50_latency_s"], "failed": c["ops"]["failed"]})
    return out


def frontier(points: list[tuple[float, float]], lower_is_better: bool) -> set[int]:
    """Indices on the staircase: no other point is at most as expensive and at least as good, one strictly."""
    def better_q(a, b):
        return a >= b if not lower_is_better else a <= b
    on = set()
    for i, (ci, qi) in enumerate(points):
        if not any(j != i and cj <= ci and better_q(qj, qi) and (cj < ci or qj != qi)
                   for j, (cj, qj) in enumerate(points)):
            on.add(i)
    return on


def build() -> dict:
    rows, charts = [], {}
    for fx, modes in METRICS.items():
        for mode, metrics in modes.items():
            cs = [c for c in cards() if c["fixture"] == fx and c["mode"] == mode]
            for label, key, lower, cikey in metrics:
                have = [c for c in cs if c["headline"].get(key) is not None]
                pts = [(c["cost"], c["headline"][key]) for c in have]
                on = frontier(pts, lower)
                keep = [i for i, c in enumerate(have) if c["latency"] is not None and c["latency"] <= LATENCY_CEILING]
                on_fast = set(keep[i] for i in frontier([pts[i] for i in keep], lower))
                for i, c in enumerate(have):
                    rows.append({"fixture": fx, "mode": mode, "metric": label, "model": c["model"],
                                 "quality": c["headline"][key], "quality_ci95": c["headline"].get(cikey),
                                 "cost_per_call_usd": c["cost"], "p50_latency_s": c["latency"], "failed": c["failed"],
                                 "on_frontier": i in on, "on_frontier_under_1s": i in on_fast, "lower_is_better": lower})
                charts[f"{fx}/{mode}/{label}"] = {
                    "lower_is_better": lower, "latency_ceiling_s": LATENCY_CEILING,
                    "points": [{"model": c["model"], "cost": pts[i][0], "quality": pts[i][1],
                                "latency": c["latency"], "on": i in on} for i, c in enumerate(have)]}
    (OUT / "pareto.csv").write_text(
        "fixture,mode,metric,model,quality,ci_low,ci_high,cost_per_call_usd,cost_per_1000_usd,p50_latency_s,failed,on_frontier,on_frontier_under_1s,lower_is_better\n" +
        "".join(",".join(str(x) for x in [r["fixture"], r["mode"], r["metric"], r["model"], r["quality"],
                                          (r["quality_ci95"] or [None, None])[0], (r["quality_ci95"] or [None, None])[1],
                                          r["cost_per_call_usd"], None if r["cost_per_call_usd"] is None else round(r["cost_per_call_usd"] * 1000, 6),
                                          r["p50_latency_s"], r["failed"], r["on_frontier"], r["on_frontier_under_1s"], r["lower_is_better"]]) + "\n"
                  for r in rows), encoding="utf-8")
    (OUT / "pareto.json").write_text(json.dumps({"source": "data/suite/scorecards", "latency_ceiling_s": LATENCY_CEILING,
                                                 "rows": rows, "charts": charts}, indent=1) + "\n", encoding="utf-8")
    for name, ch in charts.items():
        fn = name.replace("/", "_").replace(" ", "_").replace("(", "").replace(")", "")
        (OUT / f"pareto-{fn}.svg").write_text(svg(name, ch), encoding="utf-8")
    return {"rows": len(rows), "charts": sorted(charts), "svg_files": sorted(p.name for p in OUT.glob("pareto-*.svg"))}


def svg(title: str, ch: dict, w: int = 760, h: int = 460) -> str:
    """Plain SVG scatter with the frontier staircase; log-scaled cost axis, linear quality axis."""
    pts = ch["points"]
    pad_l, pad_r, pad_t, pad_b = 70, 210, 46, 52
    xs = [p["cost"] for p in pts]; ys = [p["quality"] for p in pts]
    lo = min(x for x in xs if x > 0) if any(x > 0 for x in xs) else 1e-7
    import math
    lx = lambda v: math.log10(max(v, lo / 3))
    x0, x1 = lx(min(xs)), lx(max(xs))
    x0, x1 = min(x0, x1 - 0.6), max(x1, x0 + 0.6)
    y0, y1 = min(ys) - 0.05, max(ys) + 0.05
    if ch["lower_is_better"]:
        y0, y1 = min(ys) - 0.02, max(ys) + 0.02
    px = lambda v: pad_l + (lx(v) - x0) / (x1 - x0) * (w - pad_l - pad_r)
    py = lambda v: h - pad_b - (v - y0) / (y1 - y0) * (h - pad_t - pad_b)
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" font-family="Helvetica,Arial" font-size="12">',
         f'<rect width="{w}" height="{h}" fill="white"/>',
         f'<text x="{pad_l}" y="24" font-size="15" font-weight="bold">{title}</text>',
         f'<text x="{pad_l}" y="40" font-size="11" fill="#555">x: measured USD per call (log scale) · y: {title.split("/")[-1]}'
         + ("  (lower is better)" if ch["lower_is_better"] else "") + f' · p50 latency ceiling {ch["latency_ceiling_s"]} s (hollow = over)</text>',
         f'<line x1="{pad_l}" y1="{h-pad_b}" x2="{w-pad_r}" y2="{h-pad_b}" stroke="#999"/>',
         f'<line x1="{pad_l}" y1="{pad_t}" x2="{pad_l}" y2="{h-pad_b}" stroke="#999"/>']
    for i in range(5):
        v = y0 + (y1 - y0) * i / 4
        s += [f'<line x1="{pad_l}" y1="{py(v):.1f}" x2="{w-pad_r}" y2="{py(v):.1f}" stroke="#eee"/>',
              f'<text x="{pad_l-6}" y="{py(v)+4:.1f}" text-anchor="end" fill="#666">{v:.3f}</text>']
    for p in pts:
        c = "#0a7d32" if p["on"] else "#1f5fbf"
        slow = p["latency"] is not None and p["latency"] > ch["latency_ceiling_s"]
        s.append(f'<circle cx="{px(p["cost"]):.1f}" cy="{py(p["quality"]):.1f}" r="5.5" fill="{"white" if slow else c}" '
                 f'stroke="{c}" stroke-width="2"/>')
    # frontier staircase over the points that are on it, drawn cheap->expensive
    on = sorted([p for p in pts if p.get("on")], key=lambda p: p["cost"])
    if len(on) > 1:
        d = f'M {px(on[0]["cost"]):.1f} {py(on[0]["quality"]):.1f}'
        for a, b in zip(on, on[1:]):
            d += f' L {px(b["cost"]):.1f} {py(a["quality"]):.1f} L {px(b["cost"]):.1f} {py(b["quality"]):.1f}'
        s.append(f'<path d="{d}" fill="none" stroke="#0a7d32" stroke-width="2" stroke-dasharray="5 3"/>')
    for p in sorted(pts, key=lambda p: p["quality"]):
        s.append(f'<text x="{w-pad_r+8}" y="{py(p["quality"])+4:.1f}" fill="#333">{p["model"]}'
                 + (' <tspan fill="#0a7d32">◀ frontier</tspan>' if p.get("on") else "") + '</text>')
    s.append("</svg>")
    return "\n".join(s)


if __name__ == "__main__":
    print(json.dumps(build(), indent=1))
