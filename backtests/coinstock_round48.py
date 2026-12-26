"""Search round 48: Bitcoin shares that open late to Bitcoin's news. Plan: results/plans/2026-12-26_Search_Round48_plan.md

Plain English: Bitcoin trades day and night, but the shares of miners and coin exchanges sleep when New York is closed. We work out where such a share should open after
Bitcoin's move overnight, and bet that a share that opens too low or too high comes back. Bitcoin itself is used the other way round, so that its own rise or fall cancels out.

Usage:  data first: python backtests/coinstock_data.py --out /tmp/coinstock --start 2017-10-01 --end 2022-12-31
        python backtests/coinstock_round48.py --test | --search | --luck 0 40 | --check
"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

import two_stretch as T

RESULTS = Path(__file__).resolve().parents[1] / "results"
FOUND, CHECKED = RESULTS / "2026-12-26_Search_Round48_practice.json", RESULTS / "2026-12-26_Search_Round48_check.json"
PLAYERS = dict(open=(60, 30, 120), days=(3, 1, 5), evening=(60, 30, 120))
OLD, CHECK = (("2018-01-01", "2020-12-31"), ("2021-01-01", "2022-12-31")), ("2023-01-01", "2025-12-31")
SHARE, CENT, COIN, BORROW, MONEY, ONE = .0005, .005, .0005, .20, 2e6, .10


def bitcoin(a, days, minute):
    """Bitcoin's price at a New York clock time (minutes after midnight) on each day."""
    c = np.load(a.bars)["c"]
    t = (days + pd.to_timedelta(minute, unit="min")).tz_localize("America/New_York").tz_convert("UTC").tz_localize(None)
    return pd.Series(c[((t - pd.Timestamp("2012-01-01")) // pd.Timedelta(minutes=5)).to_numpy() - 1], days)      # the last bar that has ended


class Data:
    def __init__(self, a, last):
        got = {}
        for f in sorted(a.data.glob("bars_*.pkl")):
            for s, (b, d) in pd.read_pickle(f).items():
                got.setdefault(s, []).append((b, d))
        got = {s: (pd.concat([x[0] for x in v]).drop_duplicates(["day", "bar"]), pd.concat([x[1] for x in v])) for s, v in got.items()}
        self.names = sorted(got)
        cut = lambda x: x[x.index <= last]  # noqa: E731
        wide = lambda f: pd.DataFrame({s: cut(f(*got[s])) for s in self.names}).sort_index()  # noqa: E731
        at = lambda k, c: lambda b, d: b[b.bar == k].set_index("day")[c]  # noqa: E731
        self.p935 = wide(at(0, "c"))                                  # end of the first five minutes: the price we judge by
        self.in_ = wide(at(1, "o"))                                   # and the first price after it: the price we pay
        self.late = wide(at(6, "o"))                                  # half an hour after the bell, for the lateness test
        self.p1550 = wide(at(75, "c"))                                # 15:50: judged here for the night
        self.out = wide(lambda b, d: b.groupby("day").c.last())
        self.raw = self.out
        self.first = wide(lambda b, d: b.sort_values("bar").groupby("day").o.first())
        self.money = wide(lambda b, d: (b.c * b.v).groupby(b.day).sum())
        self.adj = wide(lambda b, d: d.c)
        self.days = self.out.index
        self.adj = self.adj.reindex(self.days)
        split = (self.adj / self.out)
        split = split / split.shift()                                 # puts yesterday's price in today's shares
        self.split = split.where((split - 1).abs() > .2, 1.0)         # small differences are only two sources of the closing price
        self.btc = {m: bitcoin(a, self.days, m) for m in (575, 600, 950, 960)}
        n = self.days
        self.gross = self.adj.pct_change(fill_method=None)
        self.coin = self.btc[960].pct_change()
        self.fine = (self.money.rolling(20).median().shift() > MONEY) & (self.raw.shift() > 1)
        assert len(n) == len(set(n))

    def beta(self, s, window):
        """How hard a share usually moves with Bitcoin, close to close, up to the day before."""
        cov = s.rolling(window, min_periods=window // 2).cov(self.coin)
        return cov.div(self.coin.rolling(window, min_periods=window // 2).var(), axis=0).shift().clip(0, 2)


class Book:
    def __init__(self, d, start, end):
        self.d, self.keep = d, pd.date_range(start, end)
        self.days = self.keep
        self.x = self.spread(d.coin)
        self.cache = {}

    def spread(self, x):
        return x.reindex(self.keep).fillna(0).to_numpy()

    def signal(self, k):
        """How far each share stands from where Bitcoin says it should be, +1 = buy, and the days it holds for."""
        d, (n, s) = self.d, k
        if n == "open":
            b = d.beta(d.gross, s)
            gap = d.p935 / (d.out.shift() / d.split) - 1
            off = gap - b.mul(d.btc[575] / d.btc[960].shift() - 1, axis=0)
        elif n == "days":
            b = d.beta(d.gross, 60)
            off = (d.gross - b.mul(d.coin, axis=0)).rolling(s).sum()
        else:
            b = d.beta(d.gross, s)
            off = d.p1550 / d.p935 - 1 - b.mul(d.btc[950] / d.btc[575] - 1, axis=0)
        usual = off.rolling(60, min_periods=30).std().shift()
        z = -(off / usual)
        return z.where(d.fine).where(z.abs() > 1).clip(-3, 3), b

    def legs(self, k, late):
        """Weight per share, its result while held, Bitcoin's result over the same hours, and if it's held overnight."""
        d, n = self.d, k[0]
        z, b = self.signal(k)
        if n == "open":
            r, c = d.out / (d.late if late else d.in_) - 1, d.btc[960] / d.btc[600 if late else 575] - 1
        elif n == "days":                                             # known at one close, in at the next open, out at the open after
            z, b = z.shift(1 + late), b.shift(1 + late)
            o, bo = d.in_, d.btc[575]
            r, c = o.shift(-1) * d.split.shift(-1) / o - 1, bo.shift(-1) / bo - 1
        else:                                                         # judged at 15:50, in at the close, out at 09:35 the next day
            if late:
                z, b = z.shift(1), b.shift(1)
            r, c = d.in_.shift(-1) * d.split.shift(-1) / d.out - 1, d.btc[575].shift(-1) / d.btc[960] - 1
        ok = r.notna() & z.notna() & b.notna()
        w = z.where(ok).fillna(0)
        w = (w.div(w.abs().sum(axis=1).clip(lower=1e-9), axis=0)).clip(-ONE, ONE)                    # at most 10% of the money in one share
        return w, r.where(ok).fillna(0), c.fillna(0), b.where(ok).fillna(0), n != "open"

    def daily(self, k, w, r, c, b, night, times):
        price = self.d.raw.shift().clip(lower=.5)
        coin = (w * b).sum(axis=1)
        cost = 2 * (w.abs() * (SHARE + CENT / price)).sum(axis=1) + 2 * coin.abs() * COIN
        if night:
            cost = cost + w.clip(upper=0).abs().sum(axis=1) * BORROW / 252
        x = (w * r).sum(axis=1) - coin * c - times * cost
        return self.spread(x.shift(1) if night else x)                # a night's result belongs to the next day

    def line(self, k, times=1, late=False):
        q = (k, times, late)
        if q not in self.cache:
            self.cache[q] = self.daily(k, *self.legs(k, late), times)
        return self.cache[q]

    def fake(self, rng, k):
        """The same sizes on the same days with buying and selling drawn by chance, one coin toss per share and day; costs stay."""
        w, r, c, b, night = self.legs(k, False)
        flip = pd.DataFrame(rng.choice([-1, 1], w.shape), w.index, w.columns)
        return self.daily(k, w * flip, r, c, b, night, 1)


def books(a, spans):
    d = Data(a, pd.Timestamp(spans[-1][1]))
    return [Book(d, *s) for s in spans]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="/tmp/coinstock", type=Path)
    ap.add_argument("--bars", default="/tmp/chain/bars5.npz", type=Path)
    ap.add_argument("--bot", default="/tmp/s1/bot_1.npz", type=Path)
    for f in ("test", "search", "check"):
        ap.add_argument(f"--{f}", action="store_true")
    ap.add_argument("--luck", nargs=2, type=int)
    a = ap.parse_args()
    if a.test:
        d, e = Data(a, pd.Timestamp("2022-12-31")), Data(a, pd.Timestamp("2021-06-30"))
        print(len(d.names), "shares", d.days[0], d.days[-1], "good enough to trade per year", d.fine.groupby(d.days.year).apply(lambda x: x.sum(axis=1).mean()).round(1).to_dict())
        print("splits", {s: [str(t.date()) for t in d.split.index[(d.split[s] - 1).abs() > .2]] for s in d.names if ((d.split[s] - 1).abs() > .2).any()})
        for n, s in PLAYERS.items():
            for q in s:
                x, y = Book(d, "2018-01-01", "2021-06-20").line((n, q)), Book(e, "2018-01-01", "2021-06-20").line((n, q))
                assert np.allclose(x, y), n                            # hiding the future changes nothing
            w = Book(d, "2018-01-01", "2022-12-31").legs((n, s[0]), False)[0]
            print(n, "share of days in use", round(float((w.abs().sum(axis=1) > 0).mean()), 2), "shares at once", round(float((w != 0).sum(axis=1)[lambda v: v > 0].mean()), 1), "money in use", round(float(w.abs().sum(axis=1).mean()), 2))
        print("future hidden: same")
    if a.search:
        T.search(books(a, OLD), PLAYERS, FOUND, judge=T.judge_together)
    if a.luck:
        T.luck(books(a, OLD), PLAYERS, a.luck, judge=T.judge_together)
    if a.check:
        T.check(books(a, (CHECK,))[0], PLAYERS, FOUND, CHECKED, a.bot)


if __name__ == "__main__":
    main()
