#!/usr/bin/env python3
"""Render the JevBench Intelligence-Cost Pareto charts.

Three evaluation subsets are kept distinct and are NOT merged:
  (A) full  S|P  1,500 decisions
  (B) A4|P      600 decisions (equated)
  (C) A5|P      600 decisions (equated, different offset) - one offering

Frontier definition: no other included, same-subset row is strictly cheaper with
equal-or-higher Intelligence. Strict frontier = tariff-priced rows only (rule 4);
estimate-priced rows are shown but not treated as strict frontier members.
"""
import csv
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

HERE = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(os.path.join(HERE, "pareto_data.json")))
rows = d["rows"]
by_key = {r["key"]: r for r in rows}


def panel(ax, subset, title, note, wide=True):
    pts = [r for r in rows if r["subset"] == subset]
    strict = [by_key[k] for k in d["frontiers"][subset]["strict_tariff_only"]]
    est_incl = [by_key[k] for k in d["frontiers"][subset]["estimate_inclusive"]]
    strict = sorted(strict, key=lambda r: r["cost"])
    est_only = [r for r in est_incl if r["kind"] == "estimate"]
    est_only = sorted(est_only, key=lambda r: r["cost"])

    xs = [r["cost"] for r in pts]
    xmin, xmax = min(xs), max(xs)
    ax.set_xscale("log")
    ax.set_xlim(xmin / 1.6, xmax * 1.9)
    ax.set_ylim(-4, 104)

    for r in pts:
        on_strict = r["key"] in d["frontiers"][subset]["strict_tariff_only"]
        color = "#1b7f3b" if on_strict else "#bdbdbd"
        marker = "^" if r["kind"] == "estimate" else "o"
        size = 110 if on_strict else 48
        z = 5 if on_strict else 3
        ax.scatter(r["cost"], r["intel"], s=size, c=color, marker=marker,
                   edgecolors="white", linewidths=0.9, zorder=z)

    if len(strict) > 1:
        ax.plot([r["cost"] for r in strict], [r["intel"] for r in strict],
                color="#1b7f3b", lw=1.7, zorder=4, alpha=0.9)
    if est_only:  # estimate-inclusive extension, dashed
        ext = sorted(strict + est_only, key=lambda r: r["cost"])
        ax.plot([r["cost"] for r in ext], [r["intel"] for r in ext],
                color="#1b7f3b", lw=1.1, ls=(0, (4, 3)), zorder=4, alpha=0.7)

    # direct labels, alternating offsets to reduce collisions
    for i, r in enumerate(sorted(pts, key=lambda r: r["intel"])):
        dy = 3.0 if i % 2 == 0 else -3.8
        ax.annotate(r["model"], xy=(r["cost"], r["intel"]),
                    xytext=(r["cost"] * 1.09, r["intel"] + dy),
                    fontsize=6.6, ha="left", va="center", color="#222222", zorder=6)

    ax.set_xlabel("Cost per 1,000 decisions (USD, log scale)", fontsize=8.5)
    ax.set_ylabel("JevBench Intelligence (0-100)", fontsize=8.5)
    ax.set_title(title, fontsize=9.5, loc="left", fontweight="bold")
    ax.grid(True, which="both", color="#e8e8e8", lw=0.6, zorder=0)
    ax.tick_params(labelsize=7.5)
    ax.text(0.0, -0.22, note, transform=ax.transAxes, fontsize=6.5,
            color="#555555", va="top")


fig = plt.figure(figsize=(17.5, 7.6))
gs = fig.add_gridspec(1, 3, width_ratios=[4.0, 4.0, 1.7], wspace=0.34)

axA = fig.add_subplot(gs[0, 0])
panel(axA, "full",
      "(A) Full S|P set - 1,500 decisions",
      "Strict frontier (green, solid): d1 -> wity-1.  Mercury Decide (triangle) is an\n"
      "estimate-priced extension (dashed). 10 ranked offerings. Not merged with (B) or (C).")

axB = fig.add_subplot(gs[0, 1])
panel(axB, "A4P",
      "(B) Equated A4|P set - 600 decisions",
      "Strict frontier: Instinct Dual 4B -> Instinct -> Autoloops -> GPT-6 Luna low -> medium.\n"
      "17 offerings. A separate subset from (A) and (C); do not merge.")

axC = fig.add_subplot(gs[0, 2])
panel(axC, "A5P",
      "(C) Equated A5|P set\n- 600 decisions",
      "OpenAI Decisions measured on a different item draw (A5|P) with an unexplained\n"
      "offset (~+5.8 vs +2.57 on A4|P). Shown alone; not ordered against (B).")

leg = [Line2D([0], [0], marker="o", color="w", markerfacecolor="#1b7f3b",
              markersize=9, label="Strict frontier (tariff-priced)"),
       Line2D([0], [0], marker="^", color="w", markerfacecolor="#1b7f3b",
              markersize=9, label="Estimate-priced (excluded from strict frontier)"),
       Line2D([0], [0], marker="o", color="w", markerfacecolor="#bdbdbd",
              markersize=6, label="Dominated")]
fig.legend(handles=leg, loc="lower center", ncol=3, frameon=False, fontsize=8.3)
fig.suptitle("Hosted decision models: Intelligence vs cost per 1,000 decisions "
             "(JevBench v1.6.1, accessed 2026-10-13; three non-comparable subsets)",
             fontsize=11.5, fontweight="bold")
fig.tight_layout(rect=[0, 0.05, 1, 0.95])
out = os.path.join(HERE, "pareto-intelligence-cost.png")
fig.savefig(out, dpi=200, facecolor="white")
print("wrote", out)

# --- secondary calibration chart (rule 6) -----------------------------------
fig2, ax = plt.subplots(figsize=(9.5, 6.6))
for r in rows:
    on_strict = r["key"] in d["frontiers"][r["subset"]]["strict_tariff_only"]
    color = "#1b7f3b" if on_strict else "#bdbdbd"
    ax.scatter(r["calib"], r["intel"], s=95 if on_strict else 45, c=color,
               marker="^" if r["kind"] == "estimate" else "o",
               edgecolors="white", linewidths=0.9, zorder=5 if on_strict else 3)
    ax.annotate(r["model"], xy=(r["calib"], r["intel"]),
                xytext=(r["calib"] + 1.1, r["intel"] + 1.5),
                fontsize=6.4, color="#222222", zorder=6)
ax.set_xlabel("JevBench Calibration (0-100, higher better)", fontsize=9)
ax.set_ylabel("JevBench Intelligence (0-100)", fontsize=9)
ax.set_title("Calibration vs Intelligence (separate axis; all three subsets)",
             fontsize=10, loc="left", fontweight="bold")
ax.grid(True, color="#e8e8e8", lw=0.6)
ax.tick_params(labelsize=8)
fig2.tight_layout()
out2 = os.path.join(HERE, "pareto-calibration.png")
fig2.savefig(out2, dpi=200, facecolor="white")
print("wrote", out2)

# --- table CSV, from the recomputed data ------------------------------------
with open(os.path.join(HERE, "pareto-table.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["subset", "model", "provider", "intelligence", "calibration",
                "cost_per_1000_usd", "latency_s", "composite", "price_kind",
                "strict_frontier", "dominated_by", "class", "date", "source_url",
                "dispatched", "answered", "failed"])
    for r in rows:
        s = r["subset"]
        strict = r["key"] in d["frontiers"][s]["strict_tariff_only"]
        doms = d["dominators"][s]["estimate_inclusive"].get(r["key"])
        w.writerow([s, r["model"], r["provider"], r["intel"], r["calib"], r["cost"],
                    r["latency"], r["composite"], r["kind"], strict,
                    ";".join(doms) if doms else "", r["cls"], r["date"], r["url"],
                    r["dispatched"], r["answered"], r["failed"]])
print("wrote pareto-table.csv")
