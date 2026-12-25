"""Search round 19: own the coin, sell the future that ends on a fixed date. Plan: results/plans/2026-12-25_Search_Round19_plan.md

Plain English: people who bet on a rise with borrowed money pay more for Bitcoin in three months than it costs today. We own the coin and sell it to them for that later date, so the
difference is known from the first day. Judging comes from round 12.

Usage:  data first: python backtests/dated_data.py --out /tmp/deribit
        python backtests/dated_round19.py --deribit /tmp/deribit --long /tmp/long --data /tmp/s1 --coins /tmp/coins --exness /mnt/project-files --test | --search | --luck 0 40 | --check
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

import coin_round15 as F

C = F.C
C.PLAN = "results/plans/2026-12-25_Search_Round19_plan.md"
C.FOUND, C.CHECKED = C.RESULTS / "2026-12-25_Search_Round19_practice.json", C.RESULTS / "2026-12-25_Search_Round19_check.json"
C.OLD, C.NEW = ("2020-01-01", "2025-12-31"), ("2017-09-01", "2019-12-31")     # the older years are the unseen ones for this kind of idea
LEAST = [(.03,), (.015,), (.06,)]                                     # premium a year above the interest on cash that is needed to start
QUARTER, MONTH = (60, 200, 91), (20, 59, 35)                         # days to the end: from, to, wanted
C.PLAYERS = dict(btcq=("Bitcoin, about three months", LEAST), ethq=("ETH, about three months", LEAST), btcm=("Bitcoin, about one month", LEAST), ethm=("ETH, about one month", LEAST), best=("the best paid of all", LEAST))
COIN_COST, FUTURE_COST, END_COST, FAIL = .0015, .0010, .00025, .025   # per dollar: buying or selling the coin, selling the future, at its end; what has to be left a year for the risk that an exchange fails


class Dated:
    def __init__(self, a, span, hide=None):
        end = pd.Timestamp(hide or span[1])
        self.days = d = pd.date_range("2017-08-25", end)
        self.lo = int(d.searchsorted(pd.Timestamp(span[0])))
        self.spot = pd.DataFrame({c: pd.read_pickle(a.deribit / f"{c}_end.pkl").reindex(d).ffill(limit=2) for c in ("BTC", "ETH")})
        self.book = {}
        for c in ("BTC", "ETH"):
            q = pd.read_pickle(a.deribit / f"{c}_dated.pkl")
            for n, g in q[q.day <= end].groupby("name"):
                self.book[n] = (c, g.end.iloc[0], (g.set_index("day").price / self.spot[c]).reindex(d).to_numpy())    # price of the future divided by the coin
        rf = pd.read_pickle(a.long / "market.pkl").RF
        wk = pd.date_range(d[0], d[-1], freq="B")
        self.cash = rf.reindex(wk).ffill().reindex(d).fillna(0)
        self.rate = ((1 + rf).rolling(21).apply(np.prod, raw=True) ** 12 - 1).reindex(d, method="ffill").to_numpy()

    def pick(self, player, i, least):
        """The future to sell on day i, judged on the prices of the day before. It must have traded in that hour on both days."""
        lo, hi, want = dict(q=QUARTER, m=MONTH).get(player[-1], (20, 200, 91))
        coins = ("BTC", "ETH") if player == "best" else (player[:3].upper(),)
        out = []
        for n, (c, end, p) in self.book.items():
            left = (end - self.days[i]).days
            if c in coins and lo <= left <= hi and np.isfinite(p[i - 1]) and np.isfinite(p[i]):
                y = p[i - 1] ** (365 / (left + 1)) - 1 - self.rate[i - 1]
                if y >= least:
                    out.append((-y if player == "best" else abs(left - want), n))
        return min(out)[1] if out else None

    def line(self, player, how, times=1):
        """Daily result above cash of one dollar of coin with the same dollar sold for later. Its worth on any day is coin price / future price, times the locked premium."""
        x, name, was, coin, trades, used = np.zeros(len(self.days)), None, 1.0, None, 0, 0
        for i in range(1, len(self.days)):
            held, coin_was = name is not None, coin
            if held:
                c, end, p = self.book[name]
                over = self.days[i] >= end
                now = 1.0 if over else p[i] if np.isfinite(p[i]) else was
                x[i] = was / now - 1 - self.cash.iloc[i]
                was = now
                if over:
                    x[i] -= END_COST * times
                    name = coin = None
            if name is None:
                n = self.pick(player, i, how[0])
                if n:
                    name, coin, was = n, self.book[n][0], self.book[n][2][i]
                    x[i] -= (FUTURE_COST + (0 if coin == coin_was else COIN_COST)) * times
                    trades += i >= self.lo
                if coin_was and coin != coin_was:
                    x[i] -= COIN_COST * times
            used += (name is not None) * (i >= self.lo)
        idx = (self.days - pd.Timestamp("1970-01-01")).days
        return pd.Series(x[self.lo:], idx[self.lo:]), dict(trades=int(trades), time_in_use=used / (len(x) - self.lo))

    def holding(self, a):
        z = np.load(a.data / "sealed" / "QQQ.npz")
        q = pd.Series(z["c"], pd.to_datetime(z["t"] // 86400, unit="D")).pct_change().reindex(self.days).fillna(0)
        idx = (self.days - pd.Timestamp("1970-01-01")).days
        return {k: pd.Series((v - self.cash).to_numpy()[self.lo:], idx[self.lo:]) for k, v in (("BTC", self.spot.BTC.pct_change().fillna(0)), ("QQQ", q))}


C.Coins = Dated
OLD_CHOOSE = C.choose


def choose(L, q, H, days):
    """Round 12's choice; a partner must also leave enough a year for the risk that an exchange fails."""
    if len(q):
        q = q.assign(partner=q.partner & np.array([C.O.grow(C.team(L, [(p, 0) for p in t])(1.0), days)[0] >= 100 * FAIL for t in q.team]))
    return OLD_CHOOSE(L, q, H, days)


C.choose = choose


def test(a):
    """Hides the future and checks the past does not change; checks one sale by hand. Shows no yearly results."""
    S, G = Dated(a, C.OLD), Dated(a, C.OLD, "2022-06-30")
    for p, (_, sets) in C.PLAYERS.items():
        (x, f), (y, _) = S.line(p, sets[0]), G.line(p, sets[0])
        assert np.allclose(x.iloc[:len(y)], y, atol=1e-12), f"{p} changes when the future is hidden"
        print(p, {k: round(v, 2) for k, v in f.items()})
    c, end, p = S.book["BTC-25JUN21"]
    i, z = S.days.get_loc(pd.Timestamp("2021-03-26")), S.days.get_loc(end)
    q = np.r_[p[i:z], 1.0]
    q = pd.Series(q).ffill().to_numpy()
    print("one sale by hand: locked %.4f, sum of the daily steps %.4f" % (p[i], np.prod(q[:-1] / q[1:])))
    for c in ("BTC", "ETH"):
        n = [np.isfinite(v[2][:-1]).sum() for v in S.book.values() if v[0] == c]
        print(c, "futures", len(n), "; days with a trade in the hour, middle future:", int(np.median(n)))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    for k in ("deribit", "long", "data", "coins", "exness"):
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
        F.Trends = Dated
        F.luck(a, range(*a.luck))
    if a.check:
        C.check(a)
