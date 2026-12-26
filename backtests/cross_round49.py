"""Search round 49: shares, bonds and oil that warn each other. Plan: results/plans/2026-12-26_Search_Round49_plan.md

Plain English: when interest falls, bonds rise first and shares often follow months later. When shares boom, bonds often fall later. A higher oil price works like a tax on everybody.
We trade one kind of market by what the other kind did. Futures of 7 bond and 7 share markets, decided once a week.

Usage:  git clone --depth 1 https://github.com/robcarver17/pysystemtrade   (commit bbf5cf8)
        python backtests/cross_round49.py --futures <pysystemtrade>/data/futures --test | --search | --luck 0 40 | --check
"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

import paid_round28 as P
import two_stretch as T

RESULTS = Path(__file__).resolve().parents[1] / "results"
FOUND, CHECKED = RESULTS / "2026-12-26_Search_Round49_practice.json", RESULTS / "2026-12-26_Search_Round49_check.json"
PLAYERS = dict(shares=(250, 120, 375), bonds=(250, 120, 375), oil=(20, 10, 40))
OLD, CHECK = (("1990-01-01", "2002-06-30"), ("2002-07-01", "2014-12-31")), ("2015-01-01", "2024-03-28")
SHARES, BONDS, OIL = P.GROUPS["shares"], P.GROUPS["bonds"], ["CRUDE_W", "BRENT_W"]


class Book:
    def __init__(self, folder, span, hide=None):
        S = self.S = P.Paid(folder, span, hide)
        self.lo, self.end = S.lo, S.days[-1]
        self.days = pd.date_range(span[0], self.end)
        self.x = self.spread(S.r["SP500"].fillna(0))
        self.friday = pd.Series(S.days.dayofweek == 4, S.days)
        self.kept = {}

    def spread(self, x):
        return x.reindex(self.days).fillna(0).to_numpy()

    def rose(self, names, n):
        """Did this kind of market rise over n days? Average of the markets, each measured in its own usual swings."""
        r = self.S.r[names].div(self.S.v[names]).where(self.S.on[names]).clip(-5, 5)
        return np.sign(r.mean(axis=1).rolling(n, min_periods=int(n * .8)).sum())

    def bet(self, k):
        """Which markets, and +1, 0 or -1 for all of them together."""
        n, days = k
        if n == "oil":
            return SHARES, -self.rose(OIL, days)
        s, b = self.rose(SHARES, days), self.rose(BONDS, days)
        if n == "shares":                                             # both rose: own shares; both fell: sell them; else nothing
            return SHARES, ((s + b) / 2).where(s == b, 0)
        return BONDS, ((b - s) / 2).where(s == -b, 0)                 # bonds rose while shares fell: own bonds; the other way round: sell them

    def run(self, names, bet, times, late):
        S = self.S
        count = S.on[names].sum(axis=1).clip(lower=1)
        full = (P.RISK / S.v[names]).div(count ** .5, axis=0).clip(upper=P.MOST).where(S.on[names])
        w = full.mul(bet, axis=0).where(self.friday).ffill().fillna(0)
        w = w.where(S.on[names], 0)
        h = w.shift(2 + late).fillna(0)                               # decided at Friday's close, traded at the next close, earning from the day after
        trade = h.diff().abs().fillna(0) + 2 * S.roll[names] * h.abs()
        return self.spread((h * S.r[names].fillna(0)).sum(axis=1) - times * (trade * S.cost[names].fillna(0)).sum(axis=1))

    def line(self, k, times=1, late=False):
        q = (k, times, late)
        if q not in self.kept:
            self.kept[q] = self.run(*self.bet(k), times, late)
        return self.kept[q]

    def fake(self, rng, k):
        """The same bets, moved to another place in time."""
        names, b = self.bet(k)
        live = b.iloc[self.lo:].to_numpy()
        c = b.copy()
        c.iloc[self.lo:] = np.roll(live, rng.integers(60, len(live) - 60))
        return self.run(names, c, 1, False)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--futures", type=Path, default="/home/user/robcarver17/pysystemtrade/data/futures")
    ap.add_argument("--bot", default="/tmp/s1/bot_1.npz", type=Path)
    for f in ("test", "search", "check"):
        ap.add_argument(f"--{f}", action="store_true")
    ap.add_argument("--luck", nargs=2, type=int)
    a = ap.parse_args()
    if a.test:
        full, cut = Book(a.futures, OLD[0]), Book(a.futures, OLD[0], "1999-06-30")
        for n, s in PLAYERS.items():
            for q in s:
                x, y = full.line((n, q)), cut.line((n, q))
                assert np.allclose(x[:len(y)], y, atol=1e-9), n        # hiding the future changes nothing
            b = full.bet((n, s[0]))[1].iloc[full.lo:]
            print(n, "days in use %.0f%%, changes a year %.1f, usual swing a year %.1f%%, costs a year %.2f%%" % (100 * (b != 0).mean(), (b.diff().abs() > 0).mean() * 261, 100 * full.line((n, s[0])).std() * 365 ** .5, 36500 * (full.line((n, s[0]), 0) - full.line((n, s[0]))).mean()))
        print("future hidden: same")
    if a.search or a.luck:
        B = [Book(a.futures, s) for s in OLD]
        if a.search:
            T.search(B, PLAYERS, FOUND, judge=T.judge_together)
        else:
            T.luck(B, PLAYERS, a.luck, judge=T.judge_together)
    if a.check:
        T.check(Book(a.futures, CHECK), PLAYERS, FOUND, CHECKED, a.bot)


if __name__ == "__main__":
    main()
