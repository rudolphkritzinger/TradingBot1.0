"""Search round 62: sell stock market insurance just before big news. Plan: results/plans/2026-12-26_Search_Round62_plan.md

Plain English: before a decision of the US central bank or the monthly jobs report, people pay extra for insurance that covers the news. We sell it at the close before the news and buy it back at the
close after. The most we can lose is fixed by insurance we buy further away.

Usage:  data first: python backtests/option_data.py (all years); dates of the central bank's meetings: Kaggle copy in --fomc
        python backtests/news_insurance_round62.py --test | --search | --luck 0 40 | --check
"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

import floor_round59 as F
import option_round9 as O
import two_stretch as T

RESULTS = Path(__file__).resolve().parents[1] / "results"
FOUND, CHECKED = RESULTS / "2026-12-26_Search_Round62_practice.json", RESULTS / "2026-12-26_Search_Round62_check.json"
WINGS = (10, 5, 15)                                                    # chance of paying out, in %, of the insurance we buy ourselves
PLAYERS = dict(fed=WINGS, jobs=WINGS)
OLD, CHECK = (("2010-02-01", "2014-12-31"), ("2015-01-01", "2019-12-31")), ("2020-01-01", "2025-12-31")
FAR = 9                                                                # the options end at most this many days after the news


def meetings(folder):
    d = pd.read_csv(folder / "output" / "fomc_market_reactions.csv", parse_dates=["market_date"])
    d = d[(d.meeting_type == "scheduled") & (d.market_date < "2026")]
    return d.market_date.to_numpy().astype("datetime64[D]").astype(int)    # only the dates are used


def job_days(first=2010, last=2025):
    """First Friday of the month; the second when the first falls on 1 to 3 January or on 3 or 4 July. My own rule, not the official list."""
    out = []
    for m in pd.date_range(f"{first}-01-01", f"{last}-12-01", freq="MS"):
        d = m + pd.Timedelta(days=(4 - m.dayofweek) % 7)
        if (d.month == 1 and d.day <= 3) or (d.month == 7 and d.day in (3, 4)):
            d += pd.Timedelta(days=7)
        out.append(int(np.datetime64(d, "D").astype(int)))
    return np.array(out)


class Book:
    def __init__(self, mk, fomc, start, end):
        self.mk, self.days, self.kept, self.trades = mk, pd.date_range(start, end), {}, {}
        self.x = F.Book.spread(self, mk.fund)
        a, b = O.D(start), O.D(end)
        inside = lambda e: np.array([d for d in e if a < d <= b and d in mk.by_day])  # noqa: E731
        self.news = dict(fed=inside(meetings(fomc)), jobs=inside(job_days()))
        busy = np.r_[self.news["fed"], self.news["jobs"]]
        self.quiet = np.array([d for d in mk.days if a < d <= b and d not in busy])

    def trade(self, d, wing, times, late):
        """Sold at the close before day d, bought back at the close of day d (one day later when late). Result per dollar at risk."""
        mk = self.mk
        i = int(np.searchsorted(mk.days, d))
        out = min(i + late, len(mk.days) - 1)
        if i == 0:
            return None
        a, z = mk.days[i - 1], mk.days[out]
        g = mk.by_day[a]
        e = g.exp[(g.exp >= z) & (g.exp <= z + FAR)]
        if not len(e):
            return None
        g, end = g[g.exp == e.min()], int(e.min())
        legs = []
        for put in (1, 0):
            s, o = O.pick(g, put, .5, .12), O.pick(g, put, wing / 100, .06)
            if s is None or o is None or (s.strike <= o.strike if put else s.strike >= o.strike):
                return None
            legs += [(-1, s), (1, o)]
        cost = sum((x.ask - x.bid) / 2 for _, x in legs) * times + O.FEE * times * 4
        got = -sum(n * (x.bid + x.ask) / 2 for n, x in legs) - cost
        most = max(legs[0][1].strike - legs[1][1].strike, legs[3][1].strike - legs[2][1].strike) - got
        if got <= 0 or most <= .02:
            return None
        s, now = mk.spot[z], 0.0
        for n, x in legs:
            worth = max(x.strike - s, 0) if x.put else max(s - x.strike, 0)
            now += n * (worth if end == z else mk.price(z, end, float(x.strike), int(x.put), 0.0)[0])
        back = 0 if end == z else cost
        return z, (got + now - back) / most

    def run(self, dates, wing, times=1, late=False):
        r, n = pd.Series(0.0, self.mk.days), 0
        for d in dates:
            q = self.trade(d, wing, times, int(late))
            if q:
                r[q[0]] += q[1]
                n += 1
        return F.Book.spread(self, r), n

    def line(self, k, times=1, late=False):
        q = (k, times, late)
        if q not in self.kept:
            self.kept[q], self.trades[q] = self.run(self.news[k[0]], k[1], times, late)
        return self.kept[q]

    def fake(self, rng, k):
        """The same trade on days without such news."""
        return self.run(np.sort(rng.choice(self.quiet, len(self.news[k[0]]), replace=False)), k[1])[0]


def show(b):
    for p, w in PLAYERS.items():
        for n in w:
            x = b.line((p, n))
            q = x[x != 0]
            print(p, n, "trades %d, won %.0f%%, average %.1f%% of the money at risk, without costs %.1f%%" % (len(q), 100 * (q > 0).mean(), 100 * q.mean(), 100 * b.line((p, n), times=0).sum() / len(q)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--folder", type=Path, default="/tmp")
    ap.add_argument("--fomc", type=Path, default="/tmp/kd/fomcx")
    for f in ("test", "search", "check"):
        ap.add_argument(f"--{f}", action="store_true")
    ap.add_argument("--luck", nargs=2, type=int)
    a = ap.parse_args()
    if a.test:                                                         # mechanics only
        mk = F.Market(a.folder, ("2010-01-04", "2013-01-01"))
        b = Book(mk, a.fomc, "2010-02-01", "2012-12-31")
        for p in PLAYERS:
            b.line((p, 10))
            print(p, "news days", len(b.news[p]), "trades", b.trades[((p, 10), 1, False)], "worst result against the limit of -1: %.2f" % b.line((p, 10)).min())
    if a.search or a.luck:
        mk = F.Market(a.folder, ("2010-01-04", "2020-01-01"))
        books = [Book(mk, a.fomc, *s) for s in OLD]
        if a.search:
            for b in books:
                show(b)
            T.search(books, PLAYERS, FOUND, judge=T.judge_together)
        else:
            T.luck(books, PLAYERS, a.luck, judge=T.judge_together)
    if a.check:
        b = Book(F.Market(a.folder, ("2019-12-02", "2026-01-01")), a.fomc, *CHECK)
        T.check(b, PLAYERS, FOUND, CHECKED, a.folder / "s1" / "bot_1.npz")
        show(b)


if __name__ == "__main__":
    main()
