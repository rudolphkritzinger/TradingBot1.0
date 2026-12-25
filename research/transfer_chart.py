"""Chart for the transfer test: profit factor of the bot's exact rules per group, old years against recent years.

Usage: python research/transfer_chart.py --out /mnt/project-files/charts/bot_on_other_markets.png
"""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm

R = Path(__file__).resolve().parents[1] / "results"
ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True)
a = ap.parse_args()
disc, chk = (json.loads((R / f"2026-12-25_Transfer_v1_{x}.json").read_text()) for x in ("discovery", "check"))
rows = [(g, r.get("early", {}).get("pf"), r.get("late", r["exact"]).get("pf"), chk[g]["exact"]["pf"], r["exact"]["markets"]) for g, r in disc.items() if "known" not in g]
rows.sort(key=lambda r: -r[3])
up, total = sum(r[3] > 1 for r in rows), len(rows)
btc = json.loads((R / "2026-12-25_Transfer_v1_bitcoin.json").read_text())
rows.insert(0, ("Bitcoin, for comparison", *(btc[k]["pf"] for k in ("early", "late", "check")), 1))
INK, MUTED, SURF = "#0b0b0b", "#52514e", "#fcfcfb"
cm, norm = LinearSegmentedColormap.from_list("d", ["#e34948", "#f0efec", "#2a78d6"]), TwoSlopeNorm(1, 0.6, 1.4)
plt.rcParams["font.family"] = "DejaVu Sans"
fig, ax = plt.subplots(figsize=(9.4, 0.42 * len(rows) + 2.5), dpi=200, facecolor=SURF)
ax.set_facecolor(SURF)
for y, (g, *pf, n) in enumerate(rows):
    y += .35 * (y > 0)
    ax.text(-0.08, y, f"{g.replace('Stocks: ', 'Stocks, ')} ({n})", ha="right", va="center", fontsize=10, color=INK)
    for x, p in enumerate(pf):
        if p is None:
            ax.text(x + .5, y, "too young", ha="center", va="center", fontsize=8.5, color=MUTED)
            continue
        ax.add_patch(plt.Rectangle((x + .02, y - .46), .96, .92, color=cm(norm(p)), lw=0))
        ax.text(x + .5, y, f"{p:.2f}", ha="center", va="center", fontsize=10, color="white" if abs(p - 1) > .28 else INK)
for x, (h, s) in enumerate((("Older years", "2005-14, stocks 2016-19"), ("Middle years", "2015-22, stocks 2020-22"), ("Latest years", "2023-25, opened last"))):
    ax.text(x + .5, -1.25, h, ha="center", fontsize=11, weight="bold", color=INK)
    ax.text(x + .5, -.72, s, ha="center", fontsize=8.5, color=MUTED)
ax.set_xlim(-1.75, 3.02)
ax.set_ylim(len(rows) + .1, -3.1)
ax.axis("off")
ax.text(-1.75, -2.55, f"Bitcoin bot's exact rules on other markets: {up} of {total} groups made money in 2023-25", fontsize=13, weight="bold", color=INK)
ax.text(-1.75, -1.95, "Money won for every 1 lost, after costs. Above 1.00 (blue) made money, below (red) lost. Number of markets in brackets. Bitcoin starts in 2018.", fontsize=9, color=MUTED)
fig.savefig(a.out, bbox_inches="tight", facecolor=SURF)
