"""Extra looks at search round 22, practice years only (2017 to 2022). They change nothing in the verdict.

Plain English: where does the money of "the same coin on two futures markets" come from: the fees or the prices, which coins, and does a second calculation agree?

Usage:  python research/twin_round22_details.py --twins ... --perps ... --long ... --data ... --coins ...   (folders as in backtests/twin_round22.py)
"""
import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backtests"))
import twin_round22 as T  # noqa: E402

ap = argparse.ArgumentParser()
for k in ("twins", "perps", "long", "data", "coins"):
    ap.add_argument(f"--{k}", type=Path, required=True)
a = ap.parse_args()
S = T.Twins(a, T.C.OLD)
names = [c for c in S.cm if c in S.um]
gap = (S.umfee[names] - S.cmfee[names]).where(S.um[names].notna() & S.cm[names].notna()).to_numpy()
cm, um, cash = S.cm[names].to_numpy(), S.um[names].to_numpy(), S.cash.to_numpy()
for least in (.10, .05, .20):
    now, was, plan = np.zeros(len(names)), np.zeros(len(names)), []
    fee, price, cost, x, by = np.zeros(len(S.days)), np.zeros(len(S.days)), np.zeros(len(S.days)), np.zeros(len(S.days)), np.zeros(len(names))
    for i in range(len(S.days)):
        for j in range(len(names)):                                   # the same rule once more, coin by coin
            w = gap[max(0, i - 6):i + 1, j]
            s = w.mean() * 365 if len(w) == 7 and np.isfinite(w).all() else np.nan
            if not np.isfinite(s) or now[j] * s < 0:
                now[j] = 0
            if now[j] == 0 and np.isfinite(s) and abs(s) >= least:
                now[j] = np.sign(s)
        plan.append(now / max(5, np.abs(now).sum()))
        held = plan[i - 2] if i >= 2 else np.zeros(len(names))
        for j in np.flatnonzero(held):
            f = held[j] * (gap[i, j] if np.isfinite(gap[i, j]) else 0)
            r = cm[i, j] / cm[i - 1, j] - um[i, j] / um[i - 1, j]
            p = held[j] * (r if np.isfinite(r) else 0)
            fee[i], price[i], by[j] = fee[i] + f, price[i] + p, by[j] + f + p
        cost[i] = 2 * np.abs(held - was).sum() * T.PERP
        x[i] = fee[i] + price[i] - cost[i] - np.abs(held).sum() * cash[i]
        was = held
    y = S.line("feegap", (least,))[0].to_numpy()
    print(f"least {least:.0%} a year: second calculation differs by at most {np.abs(x[S.lo:] - y).max():.1e}")
    for n, q in (("fees", fee), ("prices", price), ("costs", -cost)):
        print("   ", n, "% a year:", {int(k): round(100 * v, 1) for k, v in pd.Series(q, S.days).groupby(S.days.year).sum()["2020":].items()} if False else {k: round(100 * float(q[S.days.year == k].sum()), 1) for k in (2020, 2021, 2022)})
    o = np.argsort(-by)
    print("    best coins", {names[j][:-4]: round(100 * by[j], 1) for j in o[:6]}, "share of the best three", round(by[o[:3]].sum() / by.sum(), 2), "coins with a gain", int((by > 0).sum()), "of", int((by != 0).sum()))
