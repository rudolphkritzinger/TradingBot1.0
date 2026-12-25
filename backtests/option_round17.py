"""Search round 17: buying tickets on Bitcoin's and ETH's big moves. Plan: results/plans/2026-12-25_Search_Round17_plan.md

Plain English: every Friday (or last Friday of the month) buy an option and hold it to the end. The price paid is all that can be lost. Prices, costs and dates as in round 16.

Usage:  data first: python backtests/deribit_data.py --out /tmp/deribit --coins /tmp/coins
        python backtests/option_round17.py --deribit /tmp/deribit --long /tmp/long --data /tmp/s1 --coins /tmp/coins --exness /mnt/project-files --test | --search | --luck 0 40 | --check
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

import option_round16 as P

C, F = P.C, P.F
BOTH, SIDE = [(0,), (.4,), (.8,)], [(.5,), (0,), (1.0,)]
C.PLAN = "results/plans/2026-12-25_Search_Round17_plan.md"
C.FOUND, C.CHECKED = C.RESULTS / "2026-12-25_Search_Round17_practice.json", C.RESULTS / "2026-12-25_Search_Round17_check.json"
C.PLAYERS = dict(mboth=("any big move, monthly", BOTH), mcall=("big rise, monthly", SIDE), mput=("big fall, monthly", SIDE), wboth=("any big move, weekly", BOTH), wcall=("big rise, weekly", SIDE), wput=("big fall, weekly", SIDE))
BEST = 3


class Buyer(P.Coin):
    def sales(self, player, how):
        """The options bought every time: [(start, end, legs)], leg = (name, put, strike, 1, iv)."""
        out = []
        for (start, end), g in self.quotes[self.quotes.tenor == ("month" if player[0] == "m" else "week")].groupby(["start", "end"]):
            s, t = float(self.at[start + P.SELL]), ((end - start) + pd.Timedelta(hours=8) - P.SELL).total_seconds() / 86400 / P.YEAR
            mid = g[(g.strike / s - 1).abs() < .08]
            if not len(mid):
                continue
            swing, legs = float(mid.iv.median()) * t ** .5, []
            for put in {"put": (True,), "call": (False,), "both": (True, False)}[player[1:]]:
                q = g[g.put == put]
                if not len(q):
                    break
                x = np.log(q.strike / s).to_numpy() / swing * (-1 if put else 1)
                i = int(np.abs(x - how[0]).argmin())
                if abs(x[i] - how[0]) > P.SLACK:
                    break
                legs.append((q["name"].iloc[i], put, float(q.strike.iloc[i]), 1, float(q.iv.iloc[i])))
            else:
                out.append((start, end, legs))
        return out

    def result(self, sale, times, days):
        """Dollar result per day of one purchase, and the most it can lose: the price paid and the costs."""
        start, end, legs = sale
        s0, t0 = float(self.at[start + P.SELL]), ((end - start) + pd.Timedelta(hours=8) - P.SELL).total_seconds() / 86400 / P.YEAR
        span = pd.date_range(start, end)
        s = np.r_[self.at.reindex(span[1:]).to_numpy(), self.end[end]]
        left = np.r_[[(end + pd.Timedelta(hours=8) - d).total_seconds() / 86400 / P.YEAR for d in span[1:]], 0.0]
        total, paid, late = np.zeros(len(s)), 0.0, 0.0
        for n, put, k, _, iv in legs:
            p0 = float(P.price(s0, k, t0, iv, put))
            paid += p0 + times * (min(P.FEE * s0, .125 * p0) + max(P.GAP * p0, P.LEAST * s0))
            y = self.life.get(n, pd.Series(dtype=float)).reindex(span[:-1]).to_numpy(float) * s[:-1]
            v = pd.Series(P.implied(np.nan_to_num(y, nan=1e-9), s[:-1], k, left[:-1], put)).where(np.isfinite(y)).clip(iv / 2, iv * 3).ffill().fillna(iv).to_numpy()
            pay = max(k - s[-1], 0) if put else max(s[-1] - k, 0)
            total += np.r_[P.price(s[:-1], k, left[:-1], v, put), pay]
            late += times * min(P.FEE / 2 * s[-1], .125 * pay)
        total[-1] -= late
        d = pd.Series(np.diff(np.r_[0, total - paid]), span)
        d.iloc[-2] += d.iloc[-1]
        return d.iloc[:-1].reindex(days).fillna(0).to_numpy(), paid, paid, float(total[-1] - paid)      # third number: only has to be above 0


P.Coin = Buyer
OLD_CHOOSE = C.choose


def choose(L, q, H, days):
    """Round 12's choice, without teams that only live off their best three months."""
    if len(q):
        keep = []
        for t in q.team:
            x = C.team(L, [(p, 0) for p in t])(1.0)
            m = pd.Series(np.log1p(x)).groupby(pd.Series(days.astype("datetime64[D]").astype("datetime64[M]"))).transform("sum")
            top = sorted(set(m.round(12)), reverse=True)[:BEST]
            keep.append(C.pay(x[~m.round(12).isin(top).to_numpy()]) > 0)
        keep = np.array(keep)
        q = q.assign(good=q.good & keep, partner=q.partner & keep)
    return OLD_CHOOSE(L, q, H, days)


C.choose = choose

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    for k in ("deribit", "long", "data", "coins", "exness"):
        ap.add_argument(f"--{k}", type=Path, required=True)
    for k in ("test", "search", "check"):
        ap.add_argument(f"--{k}", action="store_true")
    ap.add_argument("--luck", type=int, nargs=2)
    a = ap.parse_args()
    if a.test:
        P.test(a, None)                                               # a bought option can give back a large gain in one day, so that limit is for sellers only
    if a.search:
        C.search(a)
    if a.luck:
        F.Trends = P.Options
        F.luck(a, range(*a.luck))
    if a.check:
        C.check(a)
