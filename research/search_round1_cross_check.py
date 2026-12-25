"""Second opinion on search round 1: the average move after each signal, worked out a different way, on the practice years only.

Plain English: part one has no stops, no costs and no limit on open trades. For every signal it takes the plain price change over the holding time and compares it with
the average change over the same length at all times. It also shows the profit factor of each version without costs,
and what the hard stop does to the two bounce ideas. Only an explanation of the 26 versions: nothing here is picked or traded.

Run: python research/search_round1_cross_check.py --data /tmp/s1      (prices: backtests/search_data.py)
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backtests"))
import search_round1 as S  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--data", type=Path, required=True)
folder = ap.parse_args().data / "practice"
out = {}


def frame(f):
    z = np.load(f)
    return pd.DataFrame({k: z[k] for k in "ohlc"}, index=pd.to_datetime(z["t"], unit="s"))


def after(kind, windows, holds, limit, start):
    """Average % change after a fall of `limit` times normal, against the average at all times."""
    for w in windows:
        for k in limit:
            for n in holds:
                hit, base, late = [], [], []
                for name in S.group(folder, kind):
                    d = frame(folder / f"{name}.npz")
                    lp = np.log(d.c)
                    sd = lp.diff(w).rolling(720).std().shift(w) if kind == "Coins" else lp.diff().rolling(60).std().shift(w) * w ** .5
                    move = d.o.shift(-1 - n) / d.o.shift(-1) - 1
                    s = (lp.diff(w) / sd < -k) & (d.index >= start)
                    hit.append(move[s]); base.append(move[d.index >= start])  # noqa: E702
                x, b = pd.concat(hit).dropna(), pd.concat(base).dropna()
                days = x.groupby(x.index.normalize()).mean()                    # signals on one day are one event
                out[f"{kind}, fall over {w}, {k} times normal, next {n}"] = dict(signals=len(x), days=len(days), avg_pct=round(100 * x.mean(), 2), avg_pct_per_day=round(100 * days.mean(), 2),
                                                                               median_pct=round(100 * x.median(), 2), usual_pct=round(100 * b.mean(), 3))


after("Coins", (4, 24), (12, 48), (3,), "2018-01-01")
after("Stocks", (3,), (3, 5), (2, 3), "2016-01-01")
free = {}
for a in S.GRID:
    for i in range(len(S.GRID[a])):
        t, g, c, *_ = S.make(a, S.GRID[a][i], folder, S.START[a], S.CUT).run()
        half = (S.START[a] + S.CUT) // 2
        free[f"{a}: {S.label(a, i)}"] = dict(no_cost=round(S.pf(g), 2), half_cost=round(S.pf(g - c / 2), 2), no_cost_later_half=round(S.pf(g[t >= half]), 2))

# Why coins lose although the average coin bounces: the same signals with and without the stop, and with and without the limit of 2 open trades.
stops = {}
for a in "FG":
    for i in range(len(S.GRID[a])):
        x = S.make(a, S.GRID[a][i], folder, S.START[a], S.CUT)
        te = x.T[x.off[x.mk] + x.dec[x.doff[x.mk] + x.k]]
        row = {}
        for word, stop in (("with stop", x.stopx), ("no stop", 1e6)):
            g, tx, sd = S.trades(x.mk, x.k, x.side, x.off, x.doff, x.O, x.Hi, x.Lo, x.T, x.dec, x.atr, x.xl, x.xs, x.hold, stop, x.end)
            keep = S.pick(np.lexsort((x.mk, -x.strength, te)), te, tx, x.mk, sd)
            row[f"every signal, {word}"] = round(100 * g[sd > 0].mean(), 2)
            row[f"at most 2 open, {word}"] = round(100 * g[keep].mean(), 2)
            if word == "with stop":
                row["stopped_pct"] = round(100 * float((g[keep] <= -sd[keep] + 1e-9).mean()))
        stops[f"{a}: {S.label(a, i)}"] = row
doc = dict(after_a_fall=out, profit_factor_without_costs=free, average_move_pct_without_costs=stops)
(ROOT / "results/2026-12-25_Search_Round1_cross_check.json").write_text(json.dumps(doc, indent=1) + "\n")
print(json.dumps(doc, indent=0))
