"""Extra looks for round 51, part B: the Nasdaq fund with the Bitcoin bot beside it, against the bot alone, year by year, and a plain recalculation.

Usage:  python research/better_fund_details.py        (same data folders as backtests/better_fund_round51.py)
"""
import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backtests"))
import better_fund_round51 as F  # noqa: E402

a = argparse.Namespace(long=Path("/tmp/long"), funds=Path("/tmp/funds"), data=Path("/tmp/s1"), minutes=Path("/tmp/chain/bs_m1.pkl"))
r, _ = F.funds(a, "2025-12-31")
cash = pd.read_pickle(a.long / "market.pkl").RF
early, late = F.early_bot(a, 1)["2013":], F.late_bot(a, 1)
q = r.QQQ["2013":]
k = .5 * q[:"2018-03-21"].std() * 252 ** .5 / (early.std() * 365 ** .5)
print("bot size %.3f times 0.25%% risk = %.3f%% a trade" % (k, .25 * k))
for s, e in (("2013-01-01", "2018-03-21"), ("2018-03-23", "2022-12-31"), ("2023-01-01", "2025-12-31")):
    d = pd.date_range(s, e)
    b = (early if e < "2018-04" else late).reindex(d).fillna(0).to_numpy()
    c = cash.reindex(q.index).ffill().reindex(d).fillna(0).to_numpy()
    x = q.reindex(d).fillna(0).to_numpy()
    y = x - c + k * b
    print(s, "at a 20%% drop: fund %.1f, bot %.1f, both %.1f; both moves with the bot %.2f, with the fund %.2f" % (F.T.fit(x - c)[0], F.T.fit(b)[0], F.T.fit(y)[0], np.corrcoef(y, b)[0, 1], np.corrcoef(y, x)[0, 1]))
    v = f = 1.0                                                       # plain recalculation, day by day
    for i in range(len(d)):
        v *= 1 + x[i] + k * b[i]
        f *= 1 + x[i]
    n = len(d) / 365.25
    print("   plain: fund %.1f%% a year, both %.1f%% a year" % (100 * (f ** (1 / n) - 1), 100 * (v ** (1 / n) - 1)))
b = pd.concat([early, late[late.index > early.index[-1]]])
both = (1 + pd.concat([q.reindex(b.index).fillna(0), k * b], axis=1).sum(axis=1)).groupby(b.index.year).prod() - 1
fund = (1 + q).groupby(q.index.year).prod() - 1
print("year: fund, both", {int(y): (round(100 * float(fund[y]), 1), round(100 * float(both[y]), 1)) for y in both.index})
