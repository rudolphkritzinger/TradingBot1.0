"""Search round 22: two prices for the same thing. Plan: results/plans/2026-12-25_Search_Round22_plan.md

Plain English: some things are worth the same but trade in two places. When their prices drift apart we own the cheap one, sell the dear one where that is possible, and wait. Judging comes from round 12.

Usage:  data first: python backtests/twin_data.py --out /tmp/twins, and perp_data.py, long_data.py, search_data.py, team_data.py
        python backtests/twin_round22.py --twins /tmp/twins --perps /tmp/perps --long /tmp/long --data /tmp/s1 --coins /tmp/coins --exness /mnt/project-files --test | --search | --luck 0 40 | --check
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

import coin_round15 as F
from twin_data import DOLLARS, SHARES

C = F.C
C.PLAN = "results/plans/2026-12-25_Search_Round22_plan.md"
C.FOUND, C.CHECKED = C.RESULTS / "2026-12-25_Search_Round22_practice.json", C.RESULTS / "2026-12-25_Search_Round22_check.json"
C.OLD, C.NEW, C.TOP = ("2017-01-01", "2022-12-31"), ("2023-01-01", "2025-12-31"), 3.0
C.PLAYERS = dict(dollar=("digital dollars below one dollar", [(.005,), (.003,), (.01,)]), wrap=("wrapped coins below their usual price", [(.005,), (.003,), (.01,)]),
                 feegap=("the same coin on two futures markets", [(.10,), (.05,), (.20,)]), shares=("two kinds of shares of one company", [(2.0,), (1.5,), (2.5,)]))
HOURS = {"WBTCBTC": 1, "BETHETH": 10, "WBETHETH": 10}                  # least traded in a usual hour, in Bitcoin or ETH; all others in dollars:
MONEY_HOUR, MONEY_DAY = 25e3, 2e6                                     # for coins an hour; for each kind of share a day
SPOT, HEDGE, PERP, SHARE, BORROW = .0010, .0005, .0007, .0010, .01    # cost per dollar traded: coin, the future against it, each future of a pair, each share; a year for shares sold short
STOP, HOME, GROW = .10, .002, 5.0                                     # loss that closes a coin; a dollar is back home within this; growth a year a partner must leave


def pay(x):
    """Gain for the risk from the first day that anything happened: some of these markets are younger than the test."""
    x = np.asarray(x)
    on = np.flatnonzero(x)
    x = x[on[0]:] if len(on) else x
    return float(x.mean() / x.std() * C.YEAR ** .5) if x.std() > 0 else 0.0


C.pay = pay


def buy_cheap(price, ok, usual, d, home, cost):
    """One coin, hour by hour: own it from the hour after it is d below its usual price until the hour after it is back, or until it has lost STOP. Returns hourly results and whether it is held."""
    p, u, ok = price.to_numpy(), usual.to_numpy(), ok.to_numpy()
    x, on, entry, want, wait = np.zeros(len(p)), np.zeros(len(p)), 0.0, 0, False
    for i in range(1, len(p)):
        held = on[i - 1]
        if held:
            x[i] = p[i] / p[i - 1] - 1
        if want != held:
            x[i] -= cost
            entry = p[i]
        on[i] = want
        if not np.isfinite(u[i]):
            want = 0
            continue
        gap = p[i] / u[i] - 1
        if want and (gap >= -home or p[i] <= entry * (1 - STOP)):
            wait, want = gap < -home, 0
        elif not want:
            wait = wait and gap < -home                               # after a stop, only once it has been home again
            want = int(ok[i] and gap <= -d and not wait)
            entry = p[i] if want else entry
    if on[-1]:
        x[-1] -= cost                                                 # the coin ends, or the test does
    return pd.Series(x, price.index), pd.Series(on, price.index)


class Twins:
    def __init__(self, a, span, hide=None):
        self.end = end = pd.Timestamp(hide or span[1])
        self.days = d = pd.date_range("2016-01-01", end)
        self.lo = int(d.searchsorted(pd.Timestamp(span[0])))
        cut = lambda z: z[z.index < end + pd.Timedelta(days=1)]  # noqa: E731
        self.coin = {s: cut(q) for s, q in pd.read_pickle(a.twins / "coins.pkl").items()}
        self.coin = {s: q for s, q in self.coin.items() if len(q) > 24 * 7}
        z = np.load(a.data / "sealed" / "XAUUSD.npz")
        self.gold = cut(pd.Series(z["c"], pd.to_datetime(z["t"], unit="s")))
        self.cm, self.cmfee = (cut(pd.read_pickle(a.twins / f"cm_{k}.pkl")).reindex(d) for k in ("close", "fee"))
        self.um, self.umfee = (cut(pd.read_pickle(a.perps / f"{k}.pkl")).reindex(d) for k in ("close", "fee"))
        self.sh, self.shm = (cut(pd.read_pickle(a.twins / f"{k}.pkl")) for k in ("shares", "shares_money"))
        rf = pd.read_pickle(a.long / "market.pkl").RF
        wk = pd.date_range(d[0], d[-1], freq="B")
        self.cash = rf.reindex(wk).ffill().reindex(d).fillna(0)

    def daily(self, x):
        return x.groupby(x.index.normalize()).sum().reindex(self.days).fillna(0)

    def cheap(self, names, d, times):
        """At most a third of the money in one coin."""
        tot, trades, used = pd.Series(0.0, self.days), 0, pd.Series(0.0, self.days)
        for s in names:
            q = self.coin.get(s)
            if q is None:
                continue
            p = q.close
            if s == "PAXGUSDT":
                g = self.gold.reindex(p.index)                        # only in hours in which gold itself trades
                p, q = (p / g)[g.notna()], q[g.notna()]
            stable = s[:-4] in DOLLARS and s != "PAXGUSDT"
            usual = pd.Series(1.0, p.index) if stable else p.rolling(720, min_periods=240).median()
            ok = q.money.rolling(168, min_periods=100).median() >= HOURS.get(s, MONEY_HOUR)
            x, on = buy_cheap(p, ok, usual, d, HOME if stable else 0.0, (SPOT + (0 if stable else HEDGE)) * times)
            tot += self.daily(x) / 3
            used += self.daily(on).clip(upper=24) / 24 / 3
            trades += int((on.diff() > 0)[on.index >= self.days[self.lo]].sum())
        over = used.clip(lower=1)
        return tot / over - used / over * self.cash, trades, used / over

    def feegap(self, least, times):
        """Sells the future whose buyers paid more over the past week and owns the other one; from `least` a year until the difference has gone. At most a fifth in one coin."""
        names = [c for c in self.cm if c in self.um]
        gap = (self.umfee[names] - self.cmfee[names]).where(self.um[names].notna() & self.cm[names].notna())
        s = gap.rolling(7, min_periods=7).mean().to_numpy() * 365
        want, now = np.zeros(s.shape), np.zeros(s.shape[1])
        for i in range(len(s)):
            now = np.where(~np.isfinite(s[i]) | (now * s[i] <= 0), 0, now)
            now = np.where((now == 0) & (np.abs(np.nan_to_num(s[i])) >= least), np.sign(np.nan_to_num(s[i])), now)
            want[i] = now
        w = pd.DataFrame(want, self.days, names)                     # +1: sell the dollar-paid future, own the coin-paid one
        w = w.div(w.abs().sum(axis=1).clip(lower=5), axis=0)
        held = w.shift(2).fillna(0)                                   # decided at one close, traded at the next, earning from the day after
        r = self.cm[names].pct_change(fill_method=None) - self.um[names].pct_change(fill_method=None)
        x = (held * (r.fillna(0) + gap.fillna(0))).sum(axis=1) - 2 * held.diff().abs().sum(axis=1) * PERP * times
        used = held.abs().sum(axis=1)
        return x - used * self.cash, int(((held != 0) & (held.shift() == 0)).iloc[self.lo:].sum().sum()), used

    def shares(self, z, times):
        """Owns the cheap kind and sells the dear kind when they are z usual swings from their 60-day middle, until they are back or 40 sessions have passed. At most a fifth in one pair."""
        P, M = self.sh, self.shm.fillna(0).rolling(60, min_periods=40).median()
        W, R = {}, {}
        for pair in SHARES:
            a, b = pair.split()
            q = np.log(P[a] / P[b])
            s = ((q - q.rolling(60, min_periods=50).mean()) / q.rolling(60, min_periods=50).std()).to_numpy()
            ok = ((M[a] >= MONEY_DAY) & (M[b] >= MONEY_DAY)).to_numpy()
            w, now, age, wait = np.zeros(len(s)), 0, 0, False
            for i in range(len(s)):
                if not np.isfinite(s[i]):
                    now = 0
                elif now:
                    age += 1
                    if now * s[i] >= 0 or age >= 40:
                        wait, now = now * s[i] < 0, 0
                else:
                    wait = wait and abs(s[i]) >= .5                   # after 40 sessions, only once it has been back
                    if ok[i] and abs(s[i]) >= z and not wait:
                        now, age = -np.sign(s[i]), 0
                w[i] = now
            W[pair], R[pair] = w, P[a].pct_change(fill_method=None) - P[b].pct_change(fill_method=None)
        w = pd.DataFrame(W, P.index)
        held = w.div(w.abs().sum(axis=1).clip(lower=5), axis=0).shift(2).fillna(0)
        x = (held * pd.DataFrame(R).fillna(0)).sum(axis=1) - 2 * held.diff().abs().sum(axis=1) * SHARE * times - held.abs().sum(axis=1) * BORROW / 252
        trades = int(((held != 0) & (held.shift() == 0))[self.days[self.lo]:].sum().sum())
        return self.daily(x), trades, held.abs().sum(axis=1).reindex(self.days).ffill().fillna(0)

    def line(self, player, how, times=1):
        if player in ("dollar", "wrap"):
            x, n, used = self.cheap([f"{s}USDT" for s in DOLLARS] if player == "dollar" else ["WBTCBTC", "BETHETH", "WBETHETH", "PAXGUSDT"], how[0], times)
        else:
            x, n, used = getattr(self, player)(how[0], times)
        idx = (self.days - pd.Timestamp("1970-01-01")).days
        return pd.Series(x.to_numpy()[self.lo:], idx[self.lo:]), dict(trades=n, money_in_use=float(used.iloc[self.lo:].mean()))

    def holding(self, a):
        z = np.load(a.data / "sealed" / "QQQ.npz")
        q = pd.Series(z["c"], pd.to_datetime(z["t"] // 86400, unit="D")).pct_change().reindex(self.days).fillna(0)
        z = np.load(a.coins / "BTC.npz")
        b = pd.Series(z["c"], pd.to_datetime(z["t"], unit="m"))
        b = b.groupby(b.index.normalize()).last().reindex(self.days).ffill().pct_change().fillna(0)
        idx = (self.days - pd.Timestamp("1970-01-01")).days
        return {k: pd.Series((v - self.cash).to_numpy()[self.lo:], idx[self.lo:]) for k, v in (("BTC", b), ("QQQ", q))}


C.Coins = Twins
OLD_CHOOSE = C.choose


def choose(L, q, H, days):
    """Round 12's choice, with a gain for the risk of 0.70 for a star. A partner must grow at least GROW a year at the allowed size and not move with the Nasdaq either."""
    if len(q):
        keep = []
        for t in q.team:
            f = C.team(L, [(p, 0) for p in t])
            x = f(1.0)
            on = np.flatnonzero(x)[0]
            g = C.O.fit(lambda k: f(k)[on:], days[on:])[1]
            keep.append(g >= GROW and abs(np.corrcoef(x, H["QQQ"])[0, 1]) <= .3)
        q = q.assign(partner=q.partner & np.array(keep), good=q.good & (q.risk_pay >= F.MIN_PAY))
    return OLD_CHOOSE(L, q, H, days)


C.choose = choose


def test(a):
    """Hides the future and checks the past does not change. Shows no results."""
    S, G = Twins(a, C.OLD), Twins(a, C.OLD, "2021-06-30")
    for p, (_, sets) in C.PLAYERS.items():
        (x, f), (y, _) = S.line(p, sets[0]), G.line(p, sets[0])
        n = len(y) - 1                                                # on the last day a held coin is sold
        assert np.allclose(x.iloc[:n], y.iloc[:n], atol=1e-12), f"{p} changes when the future is hidden"
        print(p, {k: round(v, 2) for k, v in f.items()}, "first day", np.datetime64(int(x.index[np.flatnonzero(x)[0]]), "D"), "largest daily move %.3f" % x.abs().max())
    print("coins", len([c for c in S.cm if c in S.um]), "; pairs of shares big enough at some time:", sum(bool(((S.shm.fillna(0).rolling(60, min_periods=40).median()[p.split()] >= MONEY_DAY).all(axis=1)).any()) for p in SHARES))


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
        F.Trends = Twins
        F.luck(a, range(*a.luck))
    if a.check:
        C.check(a)
