"""Chart: the BTC trend bot on Bold, Extra Bold and a 4% "Extreme" what-if against simply holding Bitcoin, same start money, same dates.

Plain English: replays the bot's 427 backtest trades in their real order through the same account simulation as
backtests/btc_risk_profiles.py (daily cap, weekly cap, pause, kill switch), with no overnight fee. No new settings.
2026 prices are not used.

Run:    python research/btc_profiles_vs_hold.py --data /folder/with/BTCUSDm_M1_csv --png out.png
Writes: the PNG and results/2026-12-24_BTC_profiles_vs_hold.json
"""
import argparse
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as md
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backtests"))
import btc_risk_profiles as P  # noqa: E402

START = 10_000
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
COLORS = {"Bold": "#257de0", "Extra Bold": "#f47230", "Holding Bitcoin": "#00b894", "Extreme": "#191919"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--png", required=True)
    a = ap.parse_args()
    saved = json.loads(P.OUT.read_text())
    m = P.L.load_m1("BTC", Path(a.data) / P.N.FILES["BTC"])
    keep = m.t < P.L.to_min(P.L.HOLDOUT)
    pt, pr, _, start, info = P.build_paths(m)
    n = len(info)
    entry, exit_ = np.array([x["entry"] for x in info]), np.array([x["exit"] for x in info])
    mod, gap = entry % P.DAY, np.r_[0, np.maximum(entry[1:] - exit_[:-1], 0)]
    size = 100 / np.array([x["stop_pct"] for x in info])
    when = lambda x: pd.to_datetime(np.asarray(x) * 60, unit="s")  # noqa: E731
    days = pd.date_range(when(m.t[0]).normalize(), when(m.t[keep][-1]).normalize())
    lines, out = {}, {}
    x4 = json.loads((ROOT / "results/2026-12-24_BTC_extreme_risk.json").read_text())      # a look, not an approved profile
    for p in ("Safe", "Bold", "Extra Bold", "Extreme"):
        c = x4 if p == "Extreme" else saved["chosen"][p]
        f = lambda k: P.account(np.arange(k), pt, pr, start, mod, gap, size, 10 ** 9, c["risk"] / 100,  # noqa: E731
                                c["day"] / 100, c["week"] / 100, c["kill"] / 100, 4, 3)
        eq = pd.Series([f(k)[0] * START for k in range(1, n + 1)], index=when(exit_))
        z, ref = f(n), x4["real_order"][str(x4["kill"])] if p == "Extreme" else saved["checks"][p]["real_order"]
        assert abs(z[0] * 1e4 - ref["end_10k"]) < .01 and abs(z[1] * 100 - ref["worst_drop_pct"]) < .01
        lines[p] = eq.groupby(eq.index.normalize()).last().reindex(days).ffill().fillna(START)
        out[p] = dict(worst_drop_pct=round(z[1] * 100, 1))
    px = pd.Series(m.c[keep], index=when(m.t[keep]))
    lines["Holding Bitcoin"] = px.groupby(px.index.normalize()).last().reindex(days).ffill() / m.o[0] * START
    hi = np.maximum.accumulate(m.h[keep])
    out["Holding Bitcoin"] = dict(worst_drop_pct=round(float((1 - m.l[keep] / hi).max() * 100), 1))
    for k, s in lines.items():
        y = pd.concat([pd.Series([float(START)], index=[days[0] - pd.Timedelta(days=1)]), s]).groupby(lambda d: max(d.year, 2018)).last()
        first = pd.concat([pd.Series([float(START)]), y[:-1]]).values
        out[k] |= dict(end=round(float(s.iloc[-1])), yearly_pct={int(b): round(float(v), 1) for b, v in zip(y.index, (y.values / first - 1) * 100)},
                       from_2021_end=round(float(s.iloc[-1] / s[:"2020-12-31"].iloc[-1] * START)))
    doc = dict(start_usd=START, first_day=str(days[0].date()), last_day=str(days[-1].date()), trades=n,
               note="Backtest, best of 18 settings, no overnight fee, 2026 not used. Bot lines step at closed trades; "
                    "worst drops include open trades.", lines=out)
    (ROOT / "results/2026-12-24_BTC_profiles_vs_hold.json").write_text(json.dumps(doc, indent=1) + "\n")
    print(json.dumps(doc, indent=1))

    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11})
    fig, ax = plt.subplots(figsize=(8, 7.6), dpi=200)
    fig.subplots_adjust(left=.1, right=.75, top=.85, bottom=.125)
    for k in ("Holding Bitcoin", "Extreme", "Extra Bold", "Bold"):
        s = lines[k]
        ax.plot(s.index, s, color=COLORS[k], lw=2 if k != "Holding Bitcoin" else 1.5, solid_joinstyle="round", label=k)
        ax.plot(s.index[-1], s.iloc[-1], "o", ms=8, color=COLORS[k], mec="white", mew=1.5, clip_on=False, zorder=5)
        ax.annotate(f"{k}\n\\${s.iloc[-1]:,.0f}\nworst drop {out[k]['worst_drop_pct']:.1f}%", (s.index[-1], s.iloc[-1]),
                    xytext=(11, {"Extreme": 48, "Extra Bold": 5, "Holding Bitcoin": -34}.get(k, 0)), textcoords="offset points", va="center", fontsize=10.5, color=INK, annotation_clip=False)
    ax.set_yscale("log")
    t = [2500, 5000, 10_000, 20_000, 40_000, 80_000, 160_000, 320_000]
    ax.set_yticks(t, [f"\\${x / 1000:g}k" for x in t])
    ax.minorticks_off()
    ax.set_ylim(2500, 380_000)
    ax.set_xlim(days[0], days[-1])
    ax.xaxis.set_major_locator(md.YearLocator())
    ax.xaxis.set_major_formatter(md.DateFormatter("%Y"))
    ax.grid(axis="y", color=GRID, lw=.8)
    ax.set_axisbelow(True)
    ax.tick_params(length=0, colors=INK2)
    for x in ax.spines.values():
        x.set_visible(False)
    fig.text(.03, .955, "\\$10,000 in the Bitcoin bot, or just holding Bitcoin", fontsize=15, weight="bold", color=INK)
    fig.text(.03, .915, "Backtest, February 2018 to December 2025. Each gridline is double the one below.", fontsize=10.5, color=INK2)
    fig.legend(*ax.get_legend_handles_labels(), loc="upper left", bbox_to_anchor=(.02, .9), ncol=4, columnspacing=1.4, handlelength=1.6, frameon=False, labelcolor=INK)
    fig.text(.03, .025, "Past trades, not a forecast: the bot's settings were the best of 18 tried on these same years.\n"
             "Risk per trade: Bold 1%, Extra Bold 2%, Extreme 4% (draft limits). No overnight fee. 2026 not included.", fontsize=9, color=INK2, linespacing=1.5)
    fig.savefig(a.png, facecolor="white")


if __name__ == "__main__":
    main()
