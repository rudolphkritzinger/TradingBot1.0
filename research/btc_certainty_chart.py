"""Chart for results/2026-12-25_BTC_Certainty_Dial.md, drawn from the saved numbers.

Usage: python research/btc_certainty_chart.py --png out.png
"""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

D = json.loads((Path(__file__).resolve().parents[1] / "results/2026-12-25_BTC_Certainty_Ladder.json").read_text())
BLUE, ORANGE, INK, INK2, GRID = "#2a78d6", "#eb6834", "#0b0b0b", "#52514e", "#e1e0d9"


def pick(certain, top, wild):
    x = next(x for x in D["middle"] if (x["certain"], x["certain_risk"], x["wild_risk"], x["limit"]) == (certain, top, wild, "3x shrink"))
    return x["weak"], x["worthless"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--png", required=True)
    flat, all5 = D["middle_flat"]["3x shrink"]["weak"], D["flat"]["off"]["5.0"]["weak"]
    rows = [("2.5% on every trade", flat, None), ("2.5%, but 0.5% in wild markets", *pick("calmest third", 2.5, .5)),
            ("3% calm, 2.5% normal, 0.5% wild", *pick("calmest third", 3.0, .5)),
            ("5% in the very calmest, 2.5% normal,\n0.5% wild", *pick("calmest tenth", 5.0, .5)), ("5% on every trade", all5, None)]
    fig, axes = plt.subplots(1, 2, figsize=(11, 5.6), dpi=200, sharey=True)
    y = np.arange(len(rows))[::-1]
    for ax, key, title, top in ((axes[0], "growth", "Growth per year, middle run", 34), (axes[1], "half_pct", "Runs that lose half the account at some point", 104)):
        for yy, (_, a, b) in zip(y, rows):
            ax.barh(yy + (.19 if b else 0), a[key], .32, color=BLUE, label="If calm markets really are better (as in the tests)" if yy == 3 else None)
            ax.text(a[key] + top * .012, yy + (.19 if b else 0), f"{a[key]:.0f}%", va="center", fontsize=10, color=INK, zorder=5,
                    bbox=dict(facecolor="white", edgecolor="none", pad=.8))
            if b:
                ax.barh(yy - .19, b[key], .32, color=ORANGE, label="If calm turns out to mean nothing" if yy == 3 else None)
                ax.text(b[key] + top * .012, yy - .19, f"{b[key]:.0f}%", va="center", fontsize=10, color=INK, zorder=5,
                    bbox=dict(facecolor="white", edgecolor="none", pad=.8))
        ax.set_title(title, loc="left", fontsize=11, color=INK, pad=8)
        ax.set_xlim(0, top)
        ax.xaxis.set_major_formatter(lambda v, _: f"{v:.0f}%")
        ax.grid(axis="x", color=GRID, lw=.8)
        ax.set_axisbelow(True)
        ax.tick_params(length=0, colors=INK2, labelsize=9)
        for s in ("top", "right", "bottom"):
            ax.spines[s].set_visible(False)
        ax.spines["left"].set_color("#c3c2b7")
    axes[1].axvline(25, color=INK2, lw=1.2, ls="--")
    axes[1].text(27, 3.5, "safety line: 25%", fontsize=9, color=INK2, va="center")
    axes[0].set_yticks(y, [r[0] for r in rows], fontsize=10, color=INK)
    fig.text(.015, .95, "5% is only safe if calm markets really are better", fontsize=15, weight="bold", color=INK)
    fig.legend(*axes[0].get_legend_handles_labels(), loc="upper left", bbox_to_anchor=(.008, .935), ncol=2, frameon=False, fontsize=10, labelcolor=INK)
    fig.text(.015, .02, "Simulated: 10,000 random three-year runs from 427 backtest trades (2018-2025), with a weak edge like 2026. No daily limit or kill switch. Trades shrink to fit\n"
             "3x the account, except in the bottom row, which has no size limit.", fontsize=8.5, color=INK2)
    fig.subplots_adjust(left=.265, right=.975, top=.8, bottom=.14, wspace=.08)
    fig.savefig(ap.parse_args().png, facecolor="white")


if __name__ == "__main__":
    main()
