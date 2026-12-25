"""Extra looks at search round 31, on the search years only: each January on its own, the same trade in other months, all funds in the same weeks, and a plain recalculation.

Usage:  python research/closed_round31_details.py /tmp/cef
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backtests"))
sys.argv.insert(1, "--refined")
import closed_round31 as R  # noqa: E402
import futures_round14 as G  # noqa: E402

S = R.Boxes(Path(sys.argv[-1]), G.OLD)
x = S.line("taxloss", 20)[0]
season = x.groupby(x.index.year + (x.index.month > 6)).sum()
print("each season, % per dollar:", (100 * season).round(2).to_dict(), "average", round(100 * season.iloc[1:].mean(), 2))
w = S.wanted("taxloss", 20).fillna(0)
print("most money at work per season:", w.sum(axis=1).groupby(w.index.year + (w.index.month > 6)).max().round(2).to_dict())
on = w.sum(axis=1) > 0
everything = S.wanted("all", 0).mul(w.sum(axis=1), axis=0)                 # the same money and days, in all funds
real = S.wanted
S.wanted = lambda p, n: everything
print("all funds, same money and days: gain for the risk", round(G.pay(S.line("x", 0)[0]), 2))
# the same rule, moved to every other time of the year: the worst funds of the past 12 months, held for six weeks
r = {}
for m in range(1, 13):
    past = np.log1p(S.f.fillna(0)).rolling(240).sum()
    start = pd.Series(S.days.month == m, S.days) & (pd.Series(S.days.day, S.days) >= 12)
    first = start & ~start.shift().fillna(False).astype(bool)
    q = S.lowest(past, .2, 0).where(first)
    for d in np.flatnonzero(first):
        if d + 30 < len(q):
            q.iloc[d + 30] = 0.0
    S.wanted = lambda p, n, q=q: q.ffill()
    r[m] = round(G.pay(S.line("x", 0)[0]), 2)
print("started around the 12th of each month, held for 30 trading days:", r)
S.wanted = real
# plain: one purchase a year, simple averages, no hedge renewal, no costs
c = pd.read_pickle(Path(sys.argv[-1]) / "old_close.pkl").sort_index()[:"2016"]
c, m = c[c.SPY.notna()], pd.read_pickle(Path(sys.argv[-1]) / "old_money.pkl").sort_index()
f = [k for k in c if k not in R.HEDGE + ["IEF", "BIL", "BTX"]]
out = {}
for y in range(2006, 2016):
    a, b, z, e = c[:f"{y - 1}-12-31"].index[-1] if y > 2005 else None, c[:f"{y}-12-14"].index[-1], c[:f"{y}-12-15"].index[-1], c[:f"{y + 1}-01-29"].index[-1]
    ok = [k for k in f if c[k][:b].notna().sum() >= 200 and m[k][:b].tail(60).median() >= R.LEAST]
    lost = (c[ok].loc[b] / c[ok].loc[a] - 1).dropna()
    worst = lost.nsmallest(int(len(lost) / 5)).index
    worst = [k for k in worst if lost[k] < 0]
    go = c[ok].ffill().loc[e] / c[ok].loc[z] - 1
    out[y] = round(100 * float(go[worst].mean() - go.mean()), 2) if worst else None
print("plain: losers minus all funds, mid December to late January, %:", out)
