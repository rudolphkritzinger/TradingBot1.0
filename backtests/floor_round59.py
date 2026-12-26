"""Search round 59: a floor under a stock fund. Plan: results/plans/2026-12-26_Search_Round59_plan.md

Plain English: we hold the S&P 500 fund all the time and buy insurance (put options) that pays when the fund falls a lot. The question is if the smaller falls are worth the yearly bill.
Real closing prices of the options: we buy at the price sellers ask and sell at the price buyers offer.

Usage:  data first: python backtests/option_data.py (all years), nasdaq3x_trend_v1.py --data /tmp/n3 --fetch
        python backtests/floor_round59.py --test | --search | --luck 0 40 | --check
"""
import argparse
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd

import nasdaq3x_trend_v1 as N
import option_round9 as O
import two_stretch as T

RESULTS = Path(__file__).resolve().parents[1] / "results"
FOUND, CHECKED = RESULTS / "2026-12-26_Search_Round59_practice.json", RESULTS / "2026-12-26_Search_Round59_check.json"
PLAYERS = dict(floor=(20, 10, 30), paid=(20, 10, 30), part=(30, 25, 40))        # chance of paying out, in %, that picks the contract (delta)
FAR = dict(part=.10)                                                            # the "part" floor stops where this cheaper contract starts
OLD, CHECK = (("2010-02-01", "2014-12-31"), ("2015-01-01", "2019-12-31")), ("2020-01-01", "2025-12-31")
LEFT, SLACK, SELL, SWITCH = 90, 25, 60, .0002                                    # days to run when bought, days held, cost of the fund per dollar when the options are paid from it


class Market(O.Market):
    def __init__(self, folder, span):
        a = SimpleNamespace(opt=folder / "opt", long=folder / "long", data=folder / "s1")
        super().__init__(a, tuple(O.D(s) for s in span))
        t = N.load(folder / "n3")[1]                                              # S&P 500 with dividends, above the cash rate
        x = t.tr - t.ff * t.days / 365
        self.fund = pd.Series(x.to_numpy(), x.index.to_numpy().astype("datetime64[D]").astype(int)).reindex(self.days).fillna(0)


class Book:
    def __init__(self, mk, start, end):
        self.mk, self.days, self.kept = mk, pd.date_range(start, end), {}
        self.x = self.spread(mk.fund)

    def spread(self, x):
        t = pd.Series(np.asarray(x), pd.to_datetime(np.asarray(x.index), unit="D"))
        return t.reindex(self.days).fillna(0).to_numpy()

    def legs(self, g, name, n, d):
        e = np.unique(g.exp[(g.exp >= d + LEFT - SLACK) & (g.exp <= d + LEFT + SLACK)])
        if not len(e):
            return None
        g = g[g.exp == e[np.abs(e - d - LEFT).argmin()]]
        own = O.pick(g, 1, n / 100)
        if name == "floor":
            return own is not None and [(1, own)] or None
        other = O.pick(g, 0, n / 100) if name == "paid" else O.pick(g, 1, FAR["part"])
        return None if own is None or other is None else [(1, own), (-1, other)]

    def cover(self, k, times=1, late=False):
        """Daily result of the options, per dollar held in the fund."""
        name, n = k
        mk, out = self.mk, pd.Series(0.0, self.mk.days)
        days = mk.days
        month = days.astype("datetime64[D]").astype("datetime64[M]")
        i = int(np.flatnonzero(month[1:] != month[:-1])[0]) + late              # last day of the first month
        self.uninsured = 0
        while i < len(days) - 1:
            d = days[i]
            legs = self.legs(mk.by_day[d], name, n, d)
            if legs is None:
                self.uninsured += 1
                i += 1
                continue
            slip = lambda x: (x.ask - x.bid) / 2 * times + O.FEE * times        # noqa: E731
            value = sum(s * (x.bid + x.ask) / 2 for s, x in legs)
            out[d] -= sum(slip(x) for _, x in legs) / mk.spot[d]
            tv, j = [0.0] * len(legs), i
            gap = [slip(x) for _, x in legs]
            while j < len(days) - 1 and days[j] < d + SELL:
                j += 1
                t, now = days[j], 0.0
                for q, (s, x) in enumerate(legs):
                    m, tv[q] = mk.price(t, int(x.exp), float(x.strike), int(x.put), tv[q])
                    now += s * m
                out[t] += (now - value) / mk.spot[days[j - 1]] - value / mk.spot[days[j - 1]] * float(mk.cash.get(t, mk.cash.iloc[-1]))
                value = now
            out[days[j]] -= sum(gap) / mk.spot[days[j]]
            i = j if j > i else i + 1
        return self.spread(out)

    def line(self, k, times=1, late=False):
        q = (k, times, late)
        if q not in self.kept:
            self.kept[q] = self.x + self.cover(k, times, late)
        return self.kept[q]

    def fake(self, rng, k):
        """The fund with the same insurance results, but quarters in another order, so that it no longer pays when it is needed."""
        c = self.line(k) - self.x
        blocks = [c[i:i + 91] for i in range(0, len(c), 91)]
        return self.x + np.concatenate([blocks[i] for i in rng.permutation(len(blocks))])


def plain(b, k=None):
    x = b.x if k is None else b.line(k)
    v = np.r_[1, np.cumprod(1 + x)]
    return dict(growth=100 * (v[-1] ** (365.25 / len(x)) - 1), drop=100 * (1 - v / np.maximum.accumulate(v)).max(), month=100 * float((v[30:] / v[:-30] - 1).min()))


def show(b):
    s = lambda r: "growth %.1f%% a year, worst drop %.1f%%, worst 30 days %.1f%%" % (r["growth"], r["drop"], r["month"])  # noqa: E731
    print("fund alone:", s(plain(b)))
    for p, n in PLAYERS.items():
        for v in n:
            print(p, v, s(plain(b, (p, v))), "| bill a year %.1f%%" % (-100 * 365.25 * (b.line((p, v)) - b.x).mean()))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--folder", type=Path, default="/tmp", help="holds opt, long, s1 and n3")
    for f in ("test", "search", "check"):
        ap.add_argument(f"--{f}", action="store_true")
    ap.add_argument("--luck", nargs=2, type=int)
    a = ap.parse_args()
    if a.test:                                                                   # mechanics only, no results
        A, B = (Book(Market(a.folder, ("2010-01-04", e)), "2010-02-01", "2011-12-31") for e in ("2013-01-01", "2012-01-01"))
        for p, n in PLAYERS.items():
            x, y = A.cover((p, n[0]))[:600], B.cover((p, n[0]))[:600]
            print(p, "largest gap when the future is hidden: %.1e" % np.abs(x - y).max(), "| days without a contract to buy:", A.uninsured, "| cost of double spreads a year: %.2f%%" % (100 * 365 * (A.cover((p, n[0])) - A.cover((p, n[0]), times=2)).mean()))
    if a.search or a.luck:
        mk = Market(a.folder, ("2010-01-04", "2020-01-01"))
        books = [Book(mk, *s) for s in OLD]
        if a.search:
            for b in books:
                show(b)
            T.search(books, PLAYERS, FOUND, judge=T.judge_together)
        else:
            T.luck(books, PLAYERS, a.luck, judge=T.judge_together)
    if a.check:
        b = Book(Market(a.folder, ("2019-12-02", "2026-01-01")), *CHECK)
        T.check(b, PLAYERS, FOUND, CHECKED, a.folder / "s1" / "bot_1.npz")
        show(b)


if __name__ == "__main__":
    main()
