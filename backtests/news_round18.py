"""Search round 18: company news. Plan: results/plans/2026-12-25_Search_Round18_plan.md

Plain English: buy companies whose own bosses just bought shares, or trade in the direction of the market's reaction to a company's results. Each company gets a small, equal amount, and the same amount
of two index funds is set against it, so the direction of the whole stock market hardly matters. Judging comes from round 12, with the extra line of round 14.

Usage:  data first: python backtests/news_data.py ... --out /tmp/news/panel
        python backtests/news_round18.py --panel /tmp/news/panel --long /tmp/long --data /tmp/s1 --coins /tmp/coins --exness /mnt/project-files --test | --search | --luck 0 40 | --check
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

import coin_round15 as F

C = F.C
C.PLAN = "results/plans/2026-12-25_Search_Round18_plan.md"
C.FOUND, C.CHECKED = C.RESULTS / "2026-12-25_Search_Round18_practice.json", C.RESULTS / "2026-12-25_Search_Round18_check.json"
C.OLD, C.NEW = ("2016-07-01", "2020-12-31"), ("2021-01-01", "2025-12-31")
C.YEAR = C.O.YEAR = 252
C.PLAYERS = dict(club=("three bosses buy", [(3, 60), (2, 60), (3, 120)]), chief=("the chief or finance chief buys", [(1e5, 60), (2.5e5, 60), (1e5, 120)]), dip=("two bosses buy after a fall", [(.30, 60), (.20, 60), (.40, 60)]),
                 good=("own companies after good results", [(.05, 40), (.08, 40), (.05, 60)]), bad=("bet against companies after bad results", [(.05, 40), (.08, 40), (.05, 60)]), wait=("own companies just before results", [(5,), (3,), (10,)]))
SLOT, STOP, WINDOW, LEAST = .02, .25, 30, 1e5                         # most money per company; loss that closes it; days in which the purchases must fall; dollars bought together
FUND_COST, SHORT_FEE, FUND_FEE = .0002, .02 / 252, .005 / 252         # index funds, per dollar traded; borrowing shares and funds, per day


class Held(dict):
    """Holding the S&P 500 and the Nasdaq. The judge asks for a line called BTC to measure what moves together: here that is the S&P 500."""

    def __missing__(self, key):
        return self["SPY"]


def cost(money):
    """Per dollar traded near the close: half the average gap between buying and selling price, plus 0.03% (results/2026-12-23_SmallMid_cost_check.md)."""
    return np.select([money >= 1e8, money >= 2e7, money >= 5e6], [.0007, .0012, .0015], .0026)


class News:
    bare = set()                                                      # players without index funds against them; their money could have earned the interest on cash
    short, borrow = {"bad"}, {}                                       # players that bet against companies; yearly borrowing cost where it isn't SHORT_FEE

    def __init__(self, a, span, hide=None):
        end = hide or span[1]
        P = {k: pd.read_pickle(a.panel / f"{k}.pkl")[:end] for k in ("open", "high", "low", "close", "money", "price")}
        self.C = P["close"].ffill(limit=5)                            # a trading halt of up to a week: the position simply waits
        self.C = self.C.where(self.C.notna() & P["close"].bfill().notna())
        self.O, self.Hi, self.Lo, self.M = P["open"], P["high"], P["low"], P["money"].ffill(limit=5)
        self.days = d = self.C.index
        self.lo = int(d.searchsorted(pd.Timestamp(span[0])))
        self.r = self.C.pct_change(fill_method=None)
        self.live = (P["price"] >= 5) & (P["money"] >= 2e6)
        f = pd.read_pickle(a.panel / "funds.pkl")[:end].pct_change().fillna(0)
        self.funds, self.hedge = f, f[["SPY", "IWM"]].mean(axis=1).to_numpy()
        self.col = {c: i for i, c in enumerate(self.C.columns)}
        b = pd.read_pickle(a.panel / "bosses.pkl")
        # traded at the close of the first session after the day the filing became public, so the signal row is the session before that
        b["row"] = d.searchsorted(b.day, side="right") - 1
        self.bosses = b[(b.row >= 0) & (b.day <= d[-1])].sort_values(["company", "day"])
        r = pd.read_pickle(a.panel / "results.pkl")
        self.results = r[r.day <= d[-1]].sort_values(["company", "day"])
        c = pd.read_pickle(a.long / "market.pkl").RF
        self.cash = c.reindex(d).ffill().fillna(0)

    def boss_days(self, people, dollars, chiefs=False):
        """(company, row) on which, over the past 30 days, enough different bosses have bought for enough money."""
        b = self.bosses[self.bosses.primary_role.isin(["CEO", "CFO"])] if chiefs else self.bosses
        out = []
        for c, g in b.groupby("company"):
            t, who, v, row = g.day.to_numpy(), g.insider_cik.to_numpy(), g.transaction_value.to_numpy(), g.row.to_numpy()
            j = np.searchsorted(t, t - np.timedelta64(WINDOW, "D"), side="right")
            for i in range(len(t)):
                k = slice(j[i], i + 1)
                if v[k].sum() >= dollars and len(set(who[k])) >= people:
                    out.append((c, row[i]))
        return out

    def target(self, player, how):
        """Wanted weights, decided one close before they are traded."""
        N, on, live = len(self.days), np.zeros(self.C.shape, bool), self.live.to_numpy()
        if player == "wait":
            d, before = self.days, how[0]
            for c, g in self.results.groupby("company"):
                t, k = g.day.to_numpy(), self.col[c]
                for due in t + np.timedelta64(364, "D"):              # the same quarter of last year
                    e = d.searchsorted(pd.Timestamp(due))
                    s, z = e - before, e + 5
                    if s < 1 or s >= N:
                        continue
                    real = t[(t >= due - np.timedelta64(45, "D")) & (t <= due + np.timedelta64(45, "D"))]
                    if len(real):
                        q = d.searchsorted(pd.Timestamp(real[0]))
                        if q <= s:
                            continue                                  # it was early: already out
                        z = min(z, q)                                 # sold at the first close after the news
                    if live[s - 1, k]:
                        on[s - 1:z - 1, k] = True
        else:
            if player in ("good", "bad"):
                r = self.results[self.results.day >= self.days[0]]
                rows, cols = self.days.searchsorted(r.day), r.company.map(self.col).to_numpy()
                ok = rows < N
                rows, cols = rows[ok], cols[ok]
                move = self.r.to_numpy()[rows, cols] - self.funds.SPY.to_numpy()[rows]
                with np.errstate(invalid="ignore"):
                    hit = move >= how[0] if player == "good" else (move <= -how[0]) & (self.M.to_numpy()[rows, cols] >= 1e7)
                ev = list(zip(cols[hit], rows[hit]))
            else:
                if player == "club":
                    ev = self.boss_days(how[0], LEAST)
                elif player == "chief":
                    ev = self.boss_days(1, how[0], True)
                else:
                    far = (self.C / self.C.rolling(252, min_periods=120).max()).to_numpy()
                    ev = [(c, i) for c, i in self.boss_days(2, LEAST) if far[i, self.col[c]] <= 1 - how[0]]
                ev = [(self.col[c], i) for c, i in ev]
            for k, i in ev:
                if live[i, k]:
                    on[i:i + how[1], k] = True
        n = on.sum(axis=1, keepdims=True)
        return on / np.maximum(n, 1 / SLOT) * (-1 if player == "bad" else 1)

    def line(self, player, how, times=1):
        """Daily result for one dollar on each side. A target set at one close is traded at the NEXT close. Stops use the day's high and low."""
        W = self.target(player, how)
        K, Op, Hi, Lo, R = (x.to_numpy(float) for x in (self.C, self.O, self.Hi, self.Lo, self.r))
        toll = np.vstack([np.full(K.shape[1], .0026), cost(self.M.to_numpy())[:-1]]) * times
        N, M = W.shape
        pos, entry, block, last, x, turn = np.zeros(M), np.full(M, np.nan), np.zeros(M, bool), np.full(M, np.nan), np.zeros(N), np.zeros(N)
        side, h, stops, trades, held = -1 if player in self.short else 1, 0.0, 0, 0, []
        fee = self.borrow[player] / 252 if player in self.borrow else SHORT_FEE
        for i in range(max(self.lo - 130, 1), N):
            on, r = pos != 0, np.nan_to_num(R[i])
            stop = entry * (1 - side * STOP)
            with np.errstate(invalid="ignore"):
                hit = on & np.isfinite(last) & ((Lo[i] <= stop) if side > 0 else (Hi[i] >= stop))
                fill = np.minimum(Op[i], stop) if side > 0 else np.maximum(Op[i], stop)
            r = np.where(hit, fill / last - 1, r)
            x[i] = (pos * r).sum() + h * self.hedge[i] - np.maximum(-pos, 0).sum() * fee - max(-h, 0) * FUND_FEE
            now = pos * (1 + r)
            want = W[i - 1]                                          # decided one close earlier
            block = (block | hit) & (want != 0)                      # after a stop, wait until this signal has ended
            new = np.where(block | ~np.isfinite(K[i]), 0, want)
            fresh = (new != 0) & (~on | hit)
            entry = np.where(fresh, K[i], np.where(new != 0, entry, np.nan))
            step = np.abs(new - now)
            g = 0.0 if player in self.bare else -new.sum()
            x[i] -= pos.sum() * self.cash.iloc[i] if player in self.bare else 0.0
            x[i] -= (step * toll[i]).sum() + abs(g - h * (1 + self.hedge[i])) * FUND_COST * times
            turn[i] = step.sum()
            if i >= self.lo:
                stops, trades = stops + int(hit.sum()), trades + int(fresh.sum())
                held.append(int((new != 0).sum()))
            pos, h, last = new, g, np.where(np.isfinite(K[i]), K[i], last)
        idx = (self.days - pd.Timestamp("1970-01-01")).days
        return pd.Series(x[self.lo:], idx[self.lo:]), dict(trades=trades, stops=stops, companies_held=float(np.mean(held)), turnover_a_day=float(turn[self.lo:].mean()))

    def holding(self, a):
        idx = (self.days - pd.Timestamp("1970-01-01")).days
        return Held({k: pd.Series((self.funds[k] - self.cash).to_numpy()[self.lo:], idx[self.lo:]) for k in ("SPY", "QQQ")})


C.Coins = News
OLD_DUMP = C.dump
C.dump = lambda o: OLD_DUMP(o).replace('"with_bitcoin"', '"with_sp500"')


def test(a):
    """Hides the future and checks the past does not change; checks sizes and one trade by hand. Shows no results."""
    S, G = News(a, C.OLD), News(a, C.OLD, "2019-06-28")
    for p, (_, sets) in C.PLAYERS.items():
        (x, f), (y, _) = S.line(p, sets[0]), G.line(p, sets[0])
        n = len(y) - (12 if p == "wait" else 1)                       # "wait" sells on the day of the news itself, known before that close
        assert np.allclose(x.iloc[:n], y.iloc[:n], atol=1e-7), f"{p} changes when the future is hidden"
        w = np.abs(S.target(p, sets[0]))
        assert w.max() <= SLOT + 1e-9 and w.sum(axis=1).max() <= 1 + 1e-9
        print(p, "money in use: %.2f on average" % w.sum(axis=1)[S.lo:].mean(), {k: round(v, 2) for k, v in f.items()})
    print("companies:", int(S.live.any().sum()), "; stopped trading before the end of 2020:", int((S.C.apply(pd.Series.last_valid_index) < pd.Timestamp("2020-12-20")).sum()))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    for k in ("panel", "long", "data", "coins", "exness"):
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
        F.Trends = News
        F.luck(a, range(*a.luck))
    if a.check:
        C.check(a)
