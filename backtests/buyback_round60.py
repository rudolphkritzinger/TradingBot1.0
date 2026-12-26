"""Search round 60: companies that buy their own shares, but not in the weeks before their results. Plan: results/plans/2026-12-26_Search_Round60_plan.md

Plain English: US companies are big buyers of US shares. Around the end of each quarter most of them stop, because they already know their results and others don't. We own more of the
market when they may buy and less when they mostly may not. On average we own nothing, so only the timing earns.

Usage:  python backtests/nasdaq3x_trend_v1.py --data /tmp/n3 --fetch        (S&P 500 with dividends)
        python backtests/buyback_round60.py --test | --search | --luck 0 40 | --check
"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

import nasdaq3x_trend_v1 as N
import two_stretch as T

RESULTS = Path(__file__).resolve().parents[1] / "results"
FOUND, CHECKED = RESULTS / "2026-12-26_Search_Round60_practice.json", RESULTS / "2026-12-26_Search_Round60_check.json"
PLAYERS = dict(open=(22, 17, 27), restart=(15, 10, 20), pause=(10, 5, 15))
STOP = 10                                                              # trading days before the end of a quarter on which most companies stop
OLD, CHECK = (("1995-01-01", "2004-12-31"), ("2005-01-01", "2014-12-31")), ("2015-01-01", "2025-12-31")
COST = .0002                                                           # per dollar traded


class Book:
    def __init__(self, folder, start, end, hide=None):
        t = N.load(folder)[1][:hide or end]
        self.ex = (t.tr - t.ff * t.days / 365).fillna(0)
        q = pd.Series(t.index.to_period("Q"), t.index)
        # trading days counted from the exchange's calendar, which is known years ahead; weekdays stand in for the days still to come
        self.since = q.groupby(q).cumcount() + 1
        ends = q.dt.end_time.dt.normalize()
        self.left = pd.Series(np.busday_count(t.index.values.astype("datetime64[D]"), ends.values.astype("datetime64[D]") + np.timedelta64(1, "D")) - 1, t.index)
        self.days, self.kept = pd.date_range(start, min(pd.Timestamp(hide or end), pd.Timestamp(end))), {}
        self.x = self.spread(self.ex)

    def spread(self, x):
        return x.reindex(self.days).fillna(0).to_numpy()

    def on(self, k):
        name, n = k
        if name == "open":                                             # from trading day n of a quarter until most companies stop
            return ((self.since >= n) & (self.left >= STOP)).astype(float)
        if name == "restart":                                          # only the first n days after most results are out
            return self.since.between(22, 21 + n).astype(float)
        return -((self.left < STOP) | (self.since <= n)).astype(float)    # bet against the market while most may not buy, until trading day n

    def result(self, w, times=1):
        w = w - w[self.days[0]:].mean()
        return self.spread(w * self.ex - w.diff().abs().fillna(0) * COST * times)

    def line(self, k, times=1, late=False):
        q = (k, times, late)
        if q not in self.kept:
            self.kept[q] = self.result(self.on(k).shift(1 if late else 0).fillna(0), times)
        return self.kept[q]

    def fake(self, rng, k):
        """The same pattern, moved to another part of the quarter: every quarter gets its own random shift."""
        w = self.on(k)
        q = w.index.to_period("Q")
        return self.result(w.groupby(q, group_keys=False).transform(lambda x: np.roll(x.to_numpy(), rng.integers(len(x)))))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", type=Path, default="/tmp/n3")
    ap.add_argument("--bot", type=Path, default="/tmp/s1/bot_1.npz")
    for f in ("test", "search", "check"):
        ap.add_argument(f"--{f}", action="store_true")
    ap.add_argument("--luck", nargs=2, type=int)
    a = ap.parse_args()
    if a.test:
        A, B = Book(a.data, *OLD[0]), Book(a.data, *OLD[0], hide="2001-05-09")
        for p, v in PLAYERS.items():
            for n in v:
                x, y = A.on((p, n)), B.on((p, n))
                w = x["1995":]
                print(p, n, "days that change when the future is hidden:", int((x[y.index] != y).sum()), "| share of days: %.0f%%" % (100 * w.abs().mean()), "| changes a year: %.1f" % (w.diff().abs().sum() / 10))
    if a.search or a.luck:
        books = [Book(a.data, *s) for s in OLD]
        if a.search:
            T.search(books, PLAYERS, FOUND, judge=T.judge_together)
        else:
            T.luck(books, PLAYERS, a.luck, judge=T.judge_together)
    if a.check:
        T.check(Book(a.data, *CHECK), PLAYERS, FOUND, CHECKED, a.bot)


if __name__ == "__main__":
    main()
