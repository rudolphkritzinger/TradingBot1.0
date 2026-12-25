"""Search round 23: who is buying, not what the price did. Plan: results/plans/2026-12-25_Search_Round23_plan.md

Plain English: once a week, own the fifth of the coins that look best by how they were traded and sell the worst fifth short. Trading, stops, costs and judging come from round 12.
An idea must also have worked in 2018 to March 2020, on coins priced in Bitcoin.

Usage:  data first: perp_data.py, flow_data.py (both parts), long_data.py, team_data.py
        python backtests/flow_round23.py --flow /tmp/flow --perps /tmp/perps --long /tmp/long --data /tmp/s1 --coins /tmp/coins --exness /mnt/project-files --test | --search | --luck 0 40 | --check
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

import coin_round15 as F

C = F.C
C.PLAN = "results/plans/2026-12-25_Search_Round23_plan.md"
C.FOUND, C.CHECKED = C.RESULTS / "2026-12-25_Search_Round23_practice.json", C.RESULTS / "2026-12-25_Search_Round23_check.json"
C.OLD, C.NEW = ("2020-07-01", "2022-12-31"), ("2023-01-01", "2025-12-31")
EARLY = ("2018-01-01", "2020-03-31")                                  # coins priced in Bitcoin; nobody could sell most of them short then, so this tests the signal, not a trade
WEEK = [(7,), (3,), (14,)]
C.PLAYERS = dict(hurry=("buyers in a hurry", WEEK), size=("large trades arriving", WEEK), quiet=("rising without a push", WEEK))
NORMAL, EARLY_MONEY, EARLY_PRICE, EARLY_PAY = 90, 100.0, 1e-6, .5     # days that count as usual; Bitcoin traded a day; lowest price in Bitcoin; gain for the risk needed in the early years


class Flow(C.Coins):
    def __init__(self, a, span, hide=None):
        early = span == EARLY
        if not early:
            super().__init__(a, span, hide)
        end = hide or span[1]
        kind = "bitcoin" if early else "futures"
        P = {k: pd.read_pickle(a.flow / f"{kind}_{k}.pkl")[:end] for k in ("open", "high", "low", "close", "money", "trades", "hurry")}
        if early:
            self.days = days = pd.date_range(P["close"].index[0], end)
            names = [c for c in P["close"] if c != "WBTCBTC"]
            self.C, self.O, self.Hi, self.Lo, self.M = (P[k].reindex(index=days, columns=names) for k in ("close", "open", "high", "low", "money"))
            self.C = self.C.where(self.M > 0)
            self.fee = self.C * 0.0
            self.fee = self.fee.fillna(0)
            self.btc = pd.Series(0.0, days)                           # everything is counted in Bitcoin
            self.big = pd.DataFrame(0.0, days, ["BTCUSDT", "ETHUSDT"])
            self.lo = int(days.searchsorted(pd.Timestamp(span[0])))
            self.r = self.C.pct_change(fill_method=None)
            self.first = self.C.apply(pd.Series.first_valid_index)
            self.age = pd.DataFrame({c: (days - f).days if f is not None else -1 for c, f in self.first.items()}, days)
            self.live = self.C.notna() & (self.M.rolling(14, min_periods=4).median() >= EARLY_MONEY) & (self.C >= EARLY_PRICE)
            self.rel = self.r
        self.trades, self.hurry, self.money = (P[k].reindex(index=self.days, columns=self.C.columns).fillna(0) for k in ("trades", "hurry", "money"))

    def target(self, player, how):
        n = how[0]
        s = lambda x, k: x.rolling(k, min_periods=k).sum()  # noqa: E731
        ok = self.live & (self.age >= NORMAL + 7)
        share = self.hurry / self.money.where(self.money > 0)
        push = (s(self.hurry, n) / s(self.money, n) - s(self.hurry, NORMAL) / s(self.money, NORMAL)) / share.rolling(NORMAL, min_periods=60).std()
        if player == "hurry":
            v = push
        elif player == "size":
            v = np.log(s(self.money, n) / s(self.trades, n)) - np.log(s(self.money, NORMAL) / s(self.trades, NORMAL))
        else:                                                         # the rank by price change minus the rank by push
            gain = np.log1p(self.rel.clip(lower=-.99)).rolling(n, min_periods=n).sum()
            v = gain.where(ok).rank(axis=1, pct=True) - push.where(ok).rank(axis=1, pct=True)
        return C.weeks_only(self.sides(v.replace([np.inf, -np.inf], np.nan), ok), self.days)


C.Coins = Flow
OLD_CHOOSE, BEFORE = C.choose, None


def choose(L, q, H, days):
    """Round 12's choice; a team must also have worked in the early years."""
    if len(q):
        q = q.assign(good=q.good & (q.risk_pay >= F.MIN_PAY))
        if BEFORE is not None:
            q = q.assign(early=[C.pay(C.team(BEFORE, [(p, 0) for p in t])(1.0)) for t in q.team])
            q = q.assign(good=q.good & (q.early >= EARLY_PAY), partner=q.partner & (q.early >= EARLY_PAY))
    return OLD_CHOOSE(L, q, H, days)


C.choose = choose


def test(a):
    """Hides the future and checks the past does not change. Shows no results."""
    for span, cut in ((C.OLD, "2021-12-31"), (EARLY, "2019-06-30")):
        S, G = Flow(a, span), Flow(a, span, cut)
        for p in C.PLAYERS:
            (x, f), (y, _) = S.line(p, (7,)), G.line(p, (7,))
            assert np.allclose(x.iloc[:len(y)], y, atol=1e-9), f"{p} changes when the future is hidden"
            w = S.target(p, (7,)).iloc[S.lo:]
            assert w.abs().max().max() <= C.SLOT + 1e-9
            print(span[0], p, "each side in use %.2f" % w.clip(lower=0).sum(axis=1).mean(), {k: round(v, 2) for k, v in f.items()})
        n = (S.live & (S.age >= NORMAL + 7)).sum(axis=1)
        print("   coins to choose from, by year:", n.iloc[S.lo:].groupby(n.index[S.lo:].year).mean().round().to_dict(), "; buyers in a hurry, usual share %.3f" % float((S.hurry.sum(axis=1) / S.money.sum(axis=1)).iloc[S.lo:].median()))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    for k in ("flow", "perps", "long", "data", "coins", "exness"):
        ap.add_argument(f"--{k}", type=Path, required=True)
    for k in ("test", "search", "check"):
        ap.add_argument(f"--{k}", action="store_true")
    ap.add_argument("--luck", type=int, nargs=2)
    a = ap.parse_args()
    if a.test:
        test(a)
    if a.search:
        E = Flow(a, EARLY)
        BEFORE = {(p, i): E.line(p, how)[0] for p, (_, sets) in C.PLAYERS.items() for i, how in enumerate(sets)}
        print("2018 to March 2020, in Bitcoin:", {f"{p} {C.PLAYERS[p][1][i][0]}": round(C.pay(x), 2) for (p, i), x in BEFORE.items()})
        C.search(a)
    if a.luck:                                                        # without the early years, so luck gets an easier bar than we did
        F.Trends = Flow
        F.luck(a, range(*a.luck))
    if a.check:
        C.check(a)
