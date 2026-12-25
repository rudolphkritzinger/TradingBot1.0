"""The one refining round of "the same coin on two futures markets" from search round 22. Plan: results/plans/2026-12-25_Fee_Gap_v2_plan.md

Plain English: Binance has two futures markets for the same coin, each with its own fee. Own the coin on one, sell it on the other, and keep the difference. This version waits for a larger
difference, only uses coins that trade enough on both markets, and counts the cost of the coins that must be left as a deposit.

Usage:  data as for backtests/twin_round22.py, then
        python backtests/twin_round22b.py --twins /tmp/twins --perps /tmp/perps --long /tmp/long --data /tmp/s1 --coins /tmp/coins --exness /mnt/project-files --test | --search | --luck 0 40 | --check
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

import twin_round22 as T

C, F = T.C, T.F
C.PLAN = "results/plans/2026-12-25_Fee_Gap_v2_plan.md"
C.FOUND, C.CHECKED = C.RESULTS / "2026-12-25_Fee_Gap_v2_practice.json", C.RESULTS / "2026-12-25_Fee_Gap_v2_check.json"
C.PLAYERS = dict(feegap=("the same coin on two futures markets", [(.20,), (.15,), (.30,)]))
COIN_PAID, DOLLAR_PAID = 1e6, 5e6                                     # dollars traded in a usual day of the past 30, on each market
GONE = .01                                                            # a year: below this the difference has gone
DEPOSIT = (T.SPOT + T.PERP) / 3                                       # coins worth a third of the position are bought as a deposit and hedged with the other future


class Gap(T.Twins):
    def __init__(self, a, span, hide=None):
        super().__init__(a, span, hide)
        self.cmm = pd.read_pickle(a.twins / "cm_money.pkl")[:self.end].reindex(self.days)
        self.umm = pd.read_pickle(a.perps / "money.pkl")[:self.end].reindex(self.days)

    def wanted(self, least):
        names = [c for c in self.cm if c in self.um]
        gap = (self.umfee[names] - self.cmfee[names]).where(self.um[names].notna() & self.cm[names].notna())
        s = (gap.rolling(7, min_periods=7).mean() * 365).to_numpy()
        ok = ((self.cmm[names].rolling(30, min_periods=20).median() >= COIN_PAID) & (self.umm[names].rolling(30, min_periods=20).median() >= DOLLAR_PAID)).to_numpy()
        want, now = np.zeros(s.shape), np.zeros(s.shape[1])
        with np.errstate(invalid="ignore"):
            for i in range(len(s)):
                now = np.where(now * s[i] >= GONE, now, 0)             # also closes a coin without a fee
                now = np.where((now == 0) & ok[i] & (np.abs(s[i]) >= least), np.sign(s[i]), now)
                want[i] = now
        w = pd.DataFrame(want, self.days, names)
        return names, gap, w.div(w.abs().sum(axis=1).clip(lower=5), axis=0).shift(2).fillna(0)

    def feegap(self, least, times):
        names, gap, held = self.wanted(least)
        r = self.cm[names].pct_change(fill_method=None) - self.um[names].pct_change(fill_method=None)
        x = (held * (r.fillna(0) + gap.fillna(0))).sum(axis=1) - held.diff().abs().sum(axis=1) * (2 * T.PERP + DEPOSIT) * times
        used = held.abs().sum(axis=1)
        return x - used * self.cash, int(((held != 0) & (held.shift() == 0)).iloc[self.lo:].sum().sum()), used


C.Coins = Gap


def test(a):
    """Hides the future and checks the past does not change. Shows no results."""
    S, G = Gap(a, C.OLD), Gap(a, C.OLD, "2021-12-31")
    for how in C.PLAYERS["feegap"][1]:
        (x, f), (y, _) = S.line("feegap", how), G.line("feegap", how)
        assert np.allclose(x.iloc[:len(y)], y, atol=1e-12), "the past changes when the future is hidden"
        print(how, {k: round(v, 2) for k, v in f.items()}, "largest daily move %.3f" % x.abs().max())
    held = S.wanted(.20)[2]
    print("coins held at once, by year:", (held != 0).sum(axis=1).groupby(held.index.year).mean().round(1).to_dict(), "; ever held", int((held != 0).any().sum()))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    for k in ("twins", "perps", "long", "data", "coins", "exness"):
        ap.add_argument(f"--{k}", type=Path, required=True)
    for k in ("test", "search", "check"):
        ap.add_argument(f"--{k}", action="store_true")
    ap.add_argument("--luck", type=int, nargs=2)
    a = ap.parse_args()
    if a.test:
        test(a)
    if a.search:
        C.search(a)
    if a.luck:
        F.Trends = Gap
        F.luck(a, range(*a.luck))
    if a.check:
        C.check(a)
