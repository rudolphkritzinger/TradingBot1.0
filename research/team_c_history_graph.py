"""Graph: team C, the Bitcoin bot, the ETH bot and simply holding what they trade, over the last 10 years.

Plain English: replays the locked rules on prices that were already opened and draws them. Not a test: nothing is picked or tuned.
Each line starts where its own prices start. 2026 runs to 23 November, the same days as the one check of the four teams.
The two bots alone are drawn at the size that gives them team C's worst drop since July 2020, so that the three can be compared.

Usage:  python research/team_c_history_graph.py --out /tmp/g26
        (prices: paper_race_run.py --out /tmp/g26 --until 2026-11 --warm-up-2026 --fetch)
"""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker
import numpy as np
import pandas as pd

import paper_race_run as P                                            # also puts backtests/ on the path
import team_round13 as R

ROOT = Path(__file__).resolve().parents[1]
FROM, SHARED, END = "2016-11-23", "2020-07-01", "2026-11-23"
ap = argparse.ArgumentParser()
ap.add_argument("--out", type=Path, required=True)
out = ap.parse_args().out
R.helper = lambda a, stop, times=1: pd.Series(dtype=float)          # team C has no helper


def daily(name):
    z = np.load(out / "sealed" / f"{name}.npz")
    return pd.Series(z["c"], pd.to_datetime(z["t"], unit="s").normalize()).groupby(level=0).last()


def worst(r):
    v = (1 + r).cumprod()
    return float(100 * (1 - v / v.cummax().clip(lower=1)).max())


def bot(name):
    z = np.load(out / name)
    return pd.Series(z["v"], pd.to_datetime(z["d"], unit="D")).groupby(level=0).last().pct_change().dropna()[:END]


P.LOCK["runners"] = {"team C": P.LOCK["runners"]["team C"]}
team = P.results(P.book(out, SHARED, "2026-11"))["team C"][:END]
old = json.loads((ROOT / "results/2026-12-26_Four_teams_2026.json").read_text())["teams"]["team C"]
y26 = team["2026"]
assert abs(100 * ((1 + y26).prod() - 1) - old["locked_size_total_pct"]) < .5, 100 * ((1 + y26).prod() - 1)      # the same 2026 as the opened check
drop = worst(team)
r, size = {"Team C": team}, {}
for n, f in (("Bitcoin bot", "bot_1.npz"), ("ETH bot", "bot_ETH_1.npz")):
    x, lo, hi = bot(f), 0.0, 20.0
    for _ in range(40):
        k = (lo + hi) / 2
        lo, hi = (k, hi) if worst(k * x[SHARED:]) < drop else (lo, k)
    r[n], size[n] = lo * x, round(.25 * lo, 2)
for n, s in (("Hold Bitcoin", "BTC"), ("Hold ETH", "ETH"), ("Hold Nasdaq (QQQ)", "QQQ"), ("Hold S&P 500 (SPY)", "SPY")):
    r[n] = daily(s)[FROM:END].pct_change().dropna()


def facts(x):
    v = (1 + x).cumprod()
    n = (x.index[-1] - x.index[0]).days + 1
    return dict(start=str(x.index[0].date()), end=str(x.index[-1].date()), thousand_became=round(1000 * float(v.iloc[-1])), growth_pct_a_year=round(100 * (float(v.iloc[-1]) ** (365.25 / n) - 1), 1), worst_drop_pct=round(worst(x), 1))


res = dict(sizes_risk_pct_a_trade=size, demo_size_from_own_start={n: facts(bot(f)) for n, f in (("Bitcoin bot", "bot_1.npz"), ("ETH bot", "bot_ETH_1.npz"))},
           shared_start={n: facts(x[SHARED:]) for n, x in r.items()}, own_start={n: facts(x) for n, x in r.items()})
print(json.dumps(res, indent=1))
(ROOT / "results/2026-12-26_TeamC_history_graph.json").write_text(json.dumps(res, indent=1) + "\n")

INK, SOFT, GRID = "#191919", "#666666", "#e8e8e8"
LOOK = {"Team C": ("#257de0", 3.0, "-"), "Bitcoin bot": ("#f47230", 2, "-"), "ETH bot": ("#6a4ce2", 2, "-"),
        "Hold Bitcoin": ("#f47230", 1.5, (0, (4, 2))), "Hold ETH": ("#6a4ce2", 1.5, (0, (4, 2))), "Hold Nasdaq (QQQ)": ("#008a17", 1.5, (0, (4, 2))), "Hold S&P 500 (SPY)": ("#8a8a8a", 1.5, (0, (4, 2)))}
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 12, "text.color": INK, "axes.labelcolor": SOFT, "xtick.color": SOFT, "ytick.color": SOFT})
money = lambda v: f"${v:,.0f}"  # noqa: E731


def panel(ax, start, title, sub, key):
    ends = {}
    for n, x in r.items():
        x = x[start:]
        v = 1000 * (1 + x).cumprod()
        v = pd.concat([pd.Series([1000.0], [x.index[0] - pd.Timedelta(days=1)]), v])
        c, w, s = LOOK[n]
        q = v if s == "-" else pd.concat([v.iloc[::7], v.iloc[-1:]])       # holding is drawn weekly, to keep the dashes readable; the drops are daily
        ax.plot(q.index, q, color=c, lw=w, ls=s, zorder=5 if n == "Team C" else 3)
        ends[n] = v.iloc[-1]
    ax.set_yscale("log")
    ax.yaxis.set_major_locator(matplotlib.ticker.LogLocator(subs=(1, 2, 5)))
    ax.yaxis.set_major_formatter(lambda v, _: money(v))
    ax.yaxis.set_minor_formatter(lambda v, _: "")
    ax.grid(axis="y", color=GRID)
    ax.set_axisbelow(True)
    for q in ("top", "right", "left"):
        ax.spines[q].set_visible(False)
    ax.spines["bottom"].set_color("#bbbbbb")
    ax.tick_params(length=0)
    ax.axvspan(pd.Timestamp("2026-01-01"), pd.Timestamp(END), color="#f3f3f3", zorder=0)
    ax.set_title(title, loc="left", fontsize=15, fontweight="bold", pad=30)
    ax.text(0, 1.025, sub, transform=ax.transAxes, color=SOFT, fontsize=11.5)
    # names at the line ends, pushed apart
    lo, hi = np.log(ax.get_ylim())
    pos = {n: (np.log(e) - lo) / (hi - lo) for n, e in ends.items()}
    order, gap = sorted(pos, key=pos.get), .082
    y = [pos[n] for n in order]
    for _ in range(300):
        for i in range(len(y) - 1):
            if y[i + 1] - y[i] < gap:
                m = (gap - (y[i + 1] - y[i])) / 2
                y[i], y[i + 1] = y[i] - m, y[i + 1] + m
        y = [min(max(q, .02), .98) for q in y]
    for n, q in zip(order, y):
        c, w, s = LOOK[n]
        f = res[key][n]
        ax.plot([1.0, 1.02], [pos[n], q], transform=ax.transAxes, color=c, lw=1, clip_on=False)
        ax.plot([1.025, 1.055], [q, q], transform=ax.transAxes, color=c, lw=w, ls=s, clip_on=False)
        ax.text(1.065, q + .016, f"{n}  {money(f['thousand_became'])}", transform=ax.transAxes, va="center", fontsize=12, fontweight="bold" if n == "Team C" else "normal")
        ax.text(1.065, q - .021, f"worst drop {f['worst_drop_pct']:.0f}%", transform=ax.transAxes, va="center", fontsize=10, color=SOFT)


fig, (a1, a2) = plt.subplots(2, 1, figsize=(13, 15))
fig.subplots_adjust(left=.075, right=.755, top=.875, bottom=.105, hspace=.32)
fig.text(.075, .965, "What $1,000 would have become: team C, the two bots and simply holding", fontsize=18, fontweight="bold")
fig.text(.075, .943, f"Solid lines are bots, dashed lines are simply holding. Backtest on old prices, not real trades.", fontsize=12.5, color=SOFT)
panel(a1, SHARED, "Fair race: everything starts in July 2020", "Team C can't go back further, because its funding-fee players have no older prices here", "shared_start")
panel(a2, FROM, "The last 10 years: each line starts at $1,000 where its own prices begin", "Compare the shapes here, not the end amounts: the coins start Aug 2017, the bots Mar 2018, team C Jul 2020", "own_start")
a2.set_xlim(pd.Timestamp(FROM), pd.Timestamp(END))
a1.set_xlim(pd.Timestamp(SHARED), pd.Timestamp(END))
fig.text(.075, .012, f"The scale is squeezed: each step up is 2 to 2.5 times the money. Grey area = 2026, to 23 November. \n"
         f"The bots alone are sized to team C's worst drop since July 2020: {size['Bitcoin bot']}% risk a trade for Bitcoin, {size['ETH bot']}% for ETH (the demo uses 0.25%).\n"
         f"Trading costs are in; the daily, weekly and 12% kill-switch brakes are not. Fund dividends are in.\n"
         "Team C's players were chosen with 2020 to 2025 in view, so those years flatter it.", fontsize=10.5, color=SOFT, linespacing=1.5)
fig.savefig(ROOT / "results/2026-12-26_TeamC_history_graph.png", dpi=150, facecolor="white")
