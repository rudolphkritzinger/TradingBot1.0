"""Search round 16: selling insurance on Bitcoin's and ETH's swings, with a limited loss. Plan: results/plans/2026-12-25_Search_Round16_plan.md

Plain English: every Friday (or last Friday of the month) sell one option and buy a cheaper one further away, hold both to the end. Real traded prices from Deribit.

Usage:  data first: python backtests/deribit_data.py --out /tmp/deribit --coins /tmp/coins
        python backtests/option_round16.py --deribit /tmp/deribit --long /tmp/long --data /tmp/s1 --coins /tmp/coins --exness /mnt/project-files --test | --search | --luck 0 40 | --check
"""
from __future__ import annotations

import argparse
import pickle
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

import coin_round12 as C
import coin_round15 as F  # noqa: F401   (its judge holds the line on the gain for the risk)
import deribit_data as D

R = C.RESULTS
WINGS, BODY = [(1.0, 2.0), (.7, 1.7), (1.3, 2.6)], [(0, 1.5), (0, 1.2), (0, 2.0)]
C.PLAN = "results/plans/2026-12-25_Search_Round16_plan.md"
C.FOUND, C.CHECKED = R / "2026-12-25_Search_Round16_practice.json", R / "2026-12-25_Search_Round16_check.json"
C.OLD, C.NEW = ("2017-09-01", "2021-12-31"), ("2022-01-01", "2025-12-31")
C.PLAYERS = dict(mput=("crash insurance, monthly", WINGS), mcall=("rise tickets, monthly", WINGS), mstill=("standing still, monthly", BODY), wput=("crash insurance, weekly", WINGS), wcall=("rise tickets, weekly", WINGS), wstill=("standing still, weekly", BODY))
RISK, FEE, GAP, LEAST, SLACK, YEAR = .025, .0003, .05, .0003, .4, 365.25
SELL = pd.Timedelta(hours=21)


def normal(x):
    """Area under the bell curve up to x (Abramowitz and Stegun 26.2.17, off by 0.0000001 at most)."""
    t = 1 / (1 + .2316419 * np.abs(x))
    q = np.exp(-x * x / 2) / np.sqrt(2 * np.pi) * t * (.319381530 + t * (-.356563782 + t * (1.781477937 + t * (-1.821255978 + t * 1.330274429))))
    return np.where(x > 0, 1 - q, q)


def price(s, k, t, v, put):
    """Dollar price of an option, no interest."""
    s, k, v = np.asarray(s, float), np.asarray(k, float), np.asarray(v, float)
    t = np.maximum(t, 1e-9)
    a = (np.log(s / k) + v * v * t / 2) / (v * np.sqrt(t))
    c = s * normal(a) - k * normal(a - v * np.sqrt(t))
    return np.where(put, c - s + k, c)


def implied(p, s, k, t, put):
    """The yearly swings that explain a price."""
    p, s, k, t, put = np.broadcast_arrays(*(np.asarray(x) for x in (p, s, k, t, put)))
    lo, hi = np.full(p.shape, .05), np.full(p.shape, 5.0)
    for _ in range(45):
        m = (lo + hi) / 2
        up = price(s, k, t, m, put) < p
        lo, hi = np.where(up, m, lo), np.where(up, hi, m)
    v = (lo + hi) / 2
    return np.where((v > .06) & (v < 4.9), v, np.nan)


class Coin:
    def __init__(self, a, cur, end):
        self.cur, self.folder = cur, a.deribit
        z = np.load(a.coins / f"{cur}.npz")
        s = pd.Series(z["c"], pd.to_datetime(z["t"], unit="m"))[:end + pd.Timedelta(hours=23, minutes=59)]
        self.spot = s.resample("1h", label="left").mean().ffill()          # average price inside each hour
        self.at = s.resample("1h", label="left").first().ffill()           # price at the start of each hour
        self.end = pd.read_pickle(a.deribit / f"{cur}_end.pkl")[:end]
        d = pd.read_pickle(a.deribit / f"{cur}_start.pkl")
        d = d[(d.end <= end) & (d.t < d.start + pd.Timedelta(hours=20)) & (d.t >= d.start + pd.Timedelta(hours=8))].copy()
        s = self.spot.reindex(d.t).to_numpy()
        d["years"] = ((d.end + pd.Timedelta(hours=8) - d.t).dt.total_seconds() / 86400 / YEAR).to_numpy()
        d["put"] = d.kind == "put"
        d["iv"] = implied((d.h + d.l + d.c).to_numpy() / 3 * s, s, d.strike.to_numpy(), d.years.to_numpy(), d.put.to_numpy())
        self.quotes = d.dropna(subset=["iv"]).groupby(["tenor", "start", "end", "put", "strike"]).agg(iv=("iv", "median"), name=("name", "first")).reset_index()
        f = a.deribit / f"{cur}_life.pkl"
        self.file, self.life = f, pickle.loads(f.read_bytes()) if f.exists() else {}

    def sales(self, player, how):
        """The options chosen for every sale: [(start, end, legs)], leg = (name, put, strike, amount, iv). Amount -1 is sold, +1 is bought."""
        out, near, far = [], *how
        for (start, end), g in self.quotes[self.quotes.tenor == ("month" if player[0] == "m" else "week")].groupby(["start", "end"]):
            s, t = float(self.at[start + SELL]), ((end - start) + pd.Timedelta(hours=8) - SELL).total_seconds() / 86400 / YEAR
            mid = g[(g.strike / s - 1).abs() < .08]
            if not len(mid):
                continue
            swing, legs = float(mid.iv.median()) * t ** .5, []
            for put in {"put": (True,), "call": (False,), "still": (True, False)}[player[1:]]:
                q = g[g.put == put]
                x = np.log(q.strike / s).to_numpy() / swing * (-1 if put else 1)
                if not len(q):
                    break
                i, j = int(np.abs(x - near).argmin()), int(np.abs(x - far).argmin())
                if abs(x[i] - near) > SLACK or abs(x[j] - far) > SLACK + .2 or x[j] - x[i] < .4:
                    break
                legs += [(q["name"].iloc[i], put, float(q.strike.iloc[i]), -1, float(q.iv.iloc[i])), (q["name"].iloc[j], put, float(q.strike.iloc[j]), 1, float(q.iv.iloc[j]))]
            else:
                out.append((start, end, legs))
        return out

    def fetch(self, sales):
        """Daily prices of the chosen options during their life."""
        need = {n: (s, e) for s, e, legs in sales for n, *_ in legs if n not in self.life}
        if need:
            with ThreadPoolExecutor(6) as pool:
                got = pool.map(lambda x: D.bars(x[0], x[1][0], x[1][1], "1D"), need.items())
                self.life.update({n: d.set_index("t").c for n, d in zip(need, got)})
            self.file.write_bytes(pickle.dumps(self.life))

    def result(self, sale, times, days):
        """Dollar result per day of one sale (one coin's worth), the most it can lose, the money taken in after normal costs, and the end result."""
        start, end, legs = sale
        s0, t0 = float(self.at[start + SELL]), ((end - start) + pd.Timedelta(hours=8) - SELL).total_seconds() / 86400 / YEAR
        span = pd.date_range(start, end)
        s = np.r_[self.at.reindex(span[1:]).to_numpy(), self.end[end]]       # price at midnight after each day, and the official end price
        left = np.r_[[(end + pd.Timedelta(hours=8) - d).total_seconds() / 86400 / YEAR for d in span[1:]], 0.0]
        total, credit, cost, entry = np.zeros(len(s)), 0.0, 0.0, 0.0
        for n, put, k, side, iv in legs:
            p0 = float(price(s0, k, t0, iv, put))
            entry += min(FEE * s0, .125 * p0) + max(GAP * p0, LEAST * s0)
            credit -= side * p0
            y = self.life.get(n, pd.Series(dtype=float)).reindex(span[:-1]).to_numpy(float) * s[:-1]     # last trade of the day, in dollars
            v = pd.Series(implied(np.nan_to_num(y, nan=1e-9), s[:-1], k, left[:-1], put)).where(np.isfinite(y))
            v = v.clip(iv / 2, iv * 3).ffill().fillna(iv).to_numpy()
            pay = max(k - s[-1], 0) if put else max(s[-1] - k, 0)
            total += side * np.r_[price(s[:-1], k, left[:-1], v, put), pay]
            cost += times * min(FEE / 2 * s[-1], .125 * pay)
        cost += times * entry
        width = {put: abs(legs[2 * i][2] - legs[2 * i + 1][2]) for i, put in enumerate(dict.fromkeys(x[1] for x in legs))}
        worst = max(width.values()) - credit + cost
        value = np.clip(total, -sum(width.values()), 0) + credit - cost      # what closing would leave, never better than keeping all the money
        d = pd.Series(np.diff(np.r_[0, value]), span)
        d.iloc[-2] += d.iloc[-1] if len(d) > 1 else 0                        # ends at 08:00; booked on the day before, so the next sale starts clean
        return d.iloc[:-1].reindex(days).fillna(0).to_numpy(), worst, credit - entry, float(value[-1])


class Options:
    """Same face as round 12's Coins, so its search and check can be used."""

    def __init__(self, a, span, hide=None):
        end = pd.Timestamp(hide or span[1])
        self.coins = [Coin(a, c, end) for c in ("BTC", "ETH")]
        self.days, self.lo, self.cache = pd.date_range("2017-08-18", end), 0, {}
        self.lo = int(self.days.searchsorted(pd.Timestamp(span[0])))
        b = self.coins[0].at.reindex(self.days + pd.Timedelta(days=1)).ffill()
        self.btc = pd.Series(b.to_numpy(), self.days).pct_change().fillna(0)
        c = pd.read_pickle(a.long / "market.pkl").RF
        self.cash = c.reindex(pd.date_range(self.days[0], self.days[-1], freq="B")).ffill().reindex(self.days).fillna(0)

    holding = C.Coins.holding

    def chosen(self, player, how):
        k = (player, how)
        if k not in self.cache:
            self.cache[k] = [c.sales(player, how) for c in self.coins]
            for c, s in zip(self.coins, self.cache[k]):
                c.fetch([x for x in s if x[0] >= self.days[self.lo] - pd.Timedelta(days=100)])
        return self.cache[k]

    def line(self, player, how, times=1):
        """Daily result as a share of the account when every sale can lose at most 2.5% of it. Sales start inside the years; both coins share the risk."""
        S, x, facts = self.chosen(player, how), np.zeros(len(self.days)), []
        starts = [{s[0] for s in c} for c in S]
        for i, (c, sales) in enumerate(zip(self.coins, S)):
            for s in sales:
                if s[0] < self.days[self.lo]:
                    continue
                share = RISK / (1 + (s[0] in starts[1 - i]))
                d, worst, credit, final = c.result(s, times, self.days)
                if credit <= 0:
                    continue                                        # nothing left after costs, so nobody would sell this
                assert worst > 0 and final >= -worst * 1.0001, s
                x += share / worst * d
                facts.append((c.cur, final / worst, credit / worst))
        f = pd.DataFrame(facts, columns=["coin", "result", "credit"])
        idx = (self.days - pd.Timestamp("1970-01-01")).days
        return pd.Series(x[self.lo:], idx[self.lo:]), dict(trades=len(f), btc=int((f.coin == "BTC").sum()), won=100 * float((f.result > 0).mean()), money_in_pct_of_worst=100 * float(f.credit.mean()), average=float(f.result.mean()))


def team(L, names):
    """Equal risk from the past year's swings, set monthly. Every player may use at most its own 2.5% per sale."""
    X = pd.concat([L[n] for n in names], axis=1).to_numpy()
    if len(names) == 1:
        return lambda k: np.minimum(k, 1.0) * X[:, 0]
    vol = pd.DataFrame(X).rolling(365, min_periods=60).std().shift(1)
    m = L[names[0]].index.to_numpy().astype("datetime64[D]").astype("datetime64[M]")
    w = (1 / vol.where(vol > 0)).where(pd.Series(np.r_[True, m[1:] != m[:-1]]), np.nan).ffill().fillna(0).to_numpy()
    w = np.where(w.max(axis=1, keepdims=True) > 0, w / np.maximum(w.max(axis=1, keepdims=True), 1e-12), 1.0)
    return lambda k: (np.minimum(k * w, 1.0) * X).sum(axis=1)


C.Coins, C.team = Options, team


def check_years(x):
    return sum(v > 0 for v in x.values())


def test(a, most=-.06):
    full, cut = Options(a, C.OLD), Options(a, C.OLD, "2020-12-31")
    for p, (_, sets) in C.PLAYERS.items():
        A, B = (o.chosen(p, sets[0]) for o in (full, cut))
        for x, y in zip(A, B):
            assert [s for s in x if s[1] <= pd.Timestamp("2020-12-31")] == y, p
        (u, f), (v, _) = full.line(p, sets[0]), cut.line(p, sets[0])
        last = (pd.Timestamp("2020-11-20") - pd.Timestamp("1970-01-01")).days
        assert np.allclose(u.loc[:last], v.loc[:last], atol=1e-12), f"{p} changes when the future is hidden"
        lost = u.min()
        print(p, dict(sales=[len(s) for s in A], first=[str(s[0][0].date()) if s else None for s in A], money_in=round(f["money_in_pct_of_worst"], 1)), "example", A[0][len(A[0]) // 2][2], flush=True)
        assert most is None or lost > most
    v = implied(price(100, 90, .1, .8, True), 100, 90, .1, True)
    assert abs(v - .8) < 1e-6
    print("Options with a trade on the start day:", {c.cur: len(c.quotes) for c in full.coins}, "typical swings:", {c.cur: round(float(c.quotes.iv.median()), 2) for c in full.coins})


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
        F.C.Coins = F.Trends = Options
        F.luck(a, range(*a.luck))
    if a.check:
        C.check(a)
