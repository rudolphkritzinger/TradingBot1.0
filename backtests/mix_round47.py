"""Search round 47: a mix that predicts nothing. Plan: results/plans/2026-12-26_Search_Round47_plan.md

Plain English: own US shares, long US bonds, gold and a little Bitcoin at the same time, each sized to bring the same worry, and put the sizes right once a month.
There's no guess about what will go up. The question is only if such a mix grows faster than holding Bitcoin or the Nasdaq at the same worst drop.

Usage:  python backtests/mix_round47.py --test | --search | --luck 0 40 | --check     (add --bars /tmp/chain/bars5.npz --funds /tmp/funds --bot /tmp/s1/bot_1.npz)
"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

import two_stretch as T

RESULTS = Path(__file__).resolve().parents[1] / "results"
FOUND, CHECKED = RESULTS / "2026-12-26_Search_Round47_practice.json", RESULTS / "2026-12-26_Search_Round47_check.json"
PLAYERS = dict(equalrisk=(60, 30, 120), brake=(200, 100, 300), fixed=(5, 3, 10))
ASSETS, COST, WARM, BEATS = ("SPY", "TLT", "GLD", "BTC"), .0005, 320, 50
OLD, CHECK = (("2013-01-01", "2018-03-31"), ("2018-04-01", "2022-12-31")), ("2023-01-01", "2025-12-31")


def prices(a, last):
    """Daily closes on fund trading days, Bitcoin at the same moment (21:00 UTC), nothing after `last`."""
    old, new = pd.read_pickle(a.funds / "old_close.pkl"), pd.read_pickle(a.funds / "new_close.pkl")
    cols = [c for c in ("SPY", "TLT", "GLD", "QQQ", "BIL")]
    f = []
    for c in cols:
        x, y = old[c].dropna(), new[c].dropna()
        both = x.index.intersection(y.index)
        k = both[-1]                                                  # joined on returns, so different adjustments don't matter
        f.append(pd.concat([x[:k] * (y[k] / x[k]), y[y.index > k]]).rename(c))
    p = pd.concat(f, axis=1).dropna()
    z = np.load(a.bars)
    c = z["c"].reshape(-1, 288)                                       # five-minute bars from 1 January 2012, whole days
    b = pd.Series(c[:, 251], pd.date_range("2012-01-01", periods=len(c)))      # the bar that ends at 21:00 UTC
    p["BTC"] = b.reindex(p.index).ffill()
    return p[:last].dropna()


class Book:
    def __init__(self, p, start, end):
        self.p = p[:end]
        r = self.p.pct_change().fillna(0)
        self.cash = r.BIL.to_numpy()
        self.r = r[list(ASSETS)].to_numpy()
        self.tdays = self.p.index
        self.keep = pd.date_range(start, end)
        self.days = self.keep
        # yardstick: the better of holding Bitcoin and the Nasdaq at the same worst drop, both above cash
        both = {c: self.spread((r[c] - r.BIL).to_numpy()) for c in ("BTC", "QQQ")}
        self.held = max(both, key=lambda c: T.fit(both[c])[0])
        self.x = both[self.held]
        m = self.tdays.to_period("M")
        self.monthend = np.r_[np.asarray(m[1:] != m[:-1]), False]

    def spread(self, x):
        return pd.Series(x, self.tdays).reindex(self.keep).fillna(0).to_numpy()

    def weights(self, k):
        n, s = k
        c = self.p[list(ASSETS)]
        if n == "fixed":
            w = pd.DataFrame(np.tile([(1 - s / 100) / 3] * 3 + [s / 100], (len(c), 1)), c.index)
        else:
            v = c.pct_change().rolling(s if n == "equalrisk" else 60).std()
            w = 1 / v
            w = w.div(w.sum(axis=1), axis=0)
            if n == "brake":
                w = w * (c > c.rolling(s).mean())
        return w.to_numpy(float)

    def run(self, w, times=1, late=False):
        """Sizes are worked out at a month-end close and traded at the next close (late: one more day on). Money not in use, and money borrowed, at the cash rate."""
        w = pd.DataFrame(np.where(self.monthend[:, None], w, np.nan)).ffill().shift(2 + late).fillna(0).to_numpy()
        turn = np.abs(np.diff(w, axis=0, prepend=0 * w[:1])).sum(1)
        return self.spread((w * (self.r - self.cash[:, None])).sum(1) - turn * COST * times)

    def line(self, k, times=1, late=False):
        return self.run(self.weights(k), times, late)

    def fake(self, rng, k):
        """The same four things in random sizes, fixed for the whole stretch: asks if our way of sizing adds anything."""
        return self.run(np.tile(rng.dirichlet(np.ones(4)), (len(self.r), 1)))


def books(a, spans):
    p = prices(a, spans[-1][1])
    assert p.index[-1] <= pd.Timestamp(spans[-1][1])
    return [Book(p, *s) for s in spans]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bars", default="/tmp/chain/bars5.npz", type=Path)
    ap.add_argument("--funds", default="/tmp/funds", type=Path)
    ap.add_argument("--bot", default="/tmp/s1/bot_1.npz", type=Path)
    for f in ("test", "search", "check"):
        ap.add_argument(f"--{f}", action="store_true")
    ap.add_argument("--luck", nargs=2, type=int)
    a = ap.parse_args()
    judge = lambda b, p, never=(): T.judge_together(b, p, never, beats=BEATS)  # noqa: E731
    if a.test:
        p = prices(a, "2022-12-31")
        print(p.index[0], p.index[-1], len(p), "biggest daily moves", p.pct_change().abs().max().round(3).to_dict())
        full, cut = Book(p, "2013-01-01", "2018-03-31"), Book(p[:"2016-06-30"], "2013-01-01", "2016-06-30")
        for n, s in PLAYERS.items():
            for q in s:
                x, y = full.line((n, q)), cut.line((n, q))
                assert np.allclose(x[:len(y) - 5], y[:len(y) - 5]), n    # hiding the future changes nothing
        w = full.weights(("equalrisk", 60))[-1]
        print("future hidden: same; sizes at the end", w.round(3), "yardsticks", [b.held for b in books(a, OLD)])
    if a.search:
        T.search(books(a, OLD), PLAYERS, FOUND, judge=judge)
    if a.luck:
        T.luck(books(a, OLD), PLAYERS, a.luck, judge=judge)
    if a.check:
        T.check(books(a, (CHECK,))[0], PLAYERS, FOUND, CHECKED, a.bot)


if __name__ == "__main__":
    main()
