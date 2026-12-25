"""Extra looks at search round 18, July 2016 to 2020 only: do the news days line up with prices, what is left before costs, and how do the chosen companies do against all companies. Not a new test.

Usage:  python research/news_round18_details.py --panel /tmp/news/panel --long /tmp/long
"""
import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backtests"))
import news_round18 as Q  # noqa: E402

ap = argparse.ArgumentParser()
for k in ("panel", "long"):
    ap.add_argument(f"--{k}", type=Path, required=True)
a = ap.parse_args()
S = Q.News(a, Q.C.OLD)
R, live = S.r.to_numpy(), S.live.to_numpy()
r = S.results[S.results.day >= S.days[S.lo]]
i, k = S.days.searchsorted(r.day), r.company.map(S.col).to_numpy()
print("average size of the move, in %, from 3 sessions before to 3 after the results day:", {d: round(100 * float(np.nanmean(np.abs(np.where(live[i, k], R[np.clip(i + d, 0, len(R) - 1), k], np.nan)))), 2) for d in range(-3, 4)})
allc = np.nan_to_num(np.nanmean(np.where(np.roll(live, 1, axis=0), R, np.nan), axis=1))      # every company that could have been picked
f = S.hedge
lo = S.lo
print("a year, before costs: all companies against the two funds %.1f%%" % (252 * 100 * (allc - f)[lo:].mean()))
for p, (name, sets) in Q.C.PLAYERS.items():
    W = np.vstack([np.zeros(R.shape[1]), np.zeros(R.shape[1]), S.target(p, sets[0])[:-2]])     # set at one close, traded at the next, earns from the day after
    g, n = np.nansum(W * np.nan_to_num(R), axis=1), W.sum(axis=1)
    print(f"{name}: a year before costs and stops, against the two funds {252 * 100 * (g - n * f)[lo:].mean():.1f}%, against all companies {252 * 100 * (g - n * allc)[lo:].mean():.1f}%; after costs and stops {252 * 100 * S.line(p, sets[0])[0].mean():.1f}%")
