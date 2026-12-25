"""Extra looks at search round 24: is "own after the auction" more than owning bonds, or than month end? Practice years, or the check years after they were opened with --new.

Usage:  python research/auction_round24_details.py --futures <pysystemtrade>/data/futures --auctions auctions_1979_2026.csv [--new]
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backtests"))
import auction_round24 as Q  # noqa: E402

G = Q.G
if "--new" in sys.argv and not G.CHECKED.exists():
    raise SystemExit("The check years are still closed.")
S = Q.Auctions(Path(sys.argv[sys.argv.index("--futures") + 1]), G.NEW if "--new" in sys.argv else G.OLD)
B = Q.BONDS
x = S.line("after", 5)[0]
size = ((Q.RISK / S.vol).clip(upper=Q.MOST).shift(1) / 2).fillna(0)
unit = (S.r[B].fillna(0) * size).iloc[S.lo:]                          # every bond future, always owned at the same risk, without costs
hold = unit.mean(axis=1) * 2
h = (S.held("after", 5).iloc[S.lo:] != 0)
print("own after the auction: %.2f ; always own all four: %.2f ; move together %.2f" % (G.pay(x), G.pay(hold), np.corrcoef(x, hold)[0, 1]))
beta = np.cov(x, hold)[0, 1] / hold.var()
print("what is left after taking out plain owning: %.2f" % G.pay(x - beta * hold))
print("average day of one position, in 0.01% of the account: after auctions", {m: round(1e4 * float(unit[m][h[m]].mean()), 2) for m in B}, "; other days", {m: round(1e4 * float(unit[m][~h[m]].mean()), 2) for m in B})
d = pd.Series(S.days, S.days)
left = d.groupby([S.days.year, S.days.month]).cumcount(ascending=False)
near = pd.Series(((left < 5) | (d.groupby([S.days.year, S.days.month]).cumcount() < 1)).to_numpy(), S.days)      # the last five sessions of a month and the first of the next
a = S.sales
late = a.day.map(lambda t: bool(near.get(t, False)))
keep = S.sales
for name, k in (("month-end auctions left out", ~late), ("only month-end auctions", late)):
    S.sales = keep[k.to_numpy()]
    y = S.line("after", 5)[0]
    print(name, "%.2f" % G.pay(y), "; positions", len(S.sales[S.sales.day >= S.days[S.lo]]))
S.sales = keep
rng, luck = np.random.default_rng(1), []
for _ in range(60):                                                   # the same number of positions, every auction moved 5 to 16 sessions later
    S.sales = keep.assign(day=[t + pd.offsets.BDay(int(j)) for t, j in zip(keep.day, rng.integers(5, 17, len(keep)))])
    luck.append(G.pay(S.line("after", 5)[0]))
print("60 calendars with every auction moved 5 to 16 sessions later: middle %.2f, best %.2f ; the real one beats %d%%" % (np.median(luck), max(luck), 100 * np.mean(np.array(luck) < G.pay(x))))
