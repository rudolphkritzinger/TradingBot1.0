"""Search round 54: bet against freshly launched theme funds. Plan: results/plans/2026-12-26_Search_Round54_plan.md

Plain English: fund companies launch a theme fund when everybody talks about the theme, so buyers often get in near the top. We bet against young theme funds and hedge the market with
the S&P 500 fund. The same idea as the new-coins helper of round 12, in another market.

Usage:  python backtests/fund_data.py ... first; python backtests/themes_round54.py --test | --search | --luck 0 40 | --check
"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

import two_stretch as T

RESULTS = Path(__file__).resolve().parents[1] / "results"
FOUND, CHECKED = RESULTS / "2026-12-26_Search_Round54_practice.json", RESULTS / "2026-12-26_Search_Round54_check.json"
PLAYERS = dict(young=(36, 24, 48), against=(36, 24, 48), crowded=(33, 20, 50))      # up to this age in months; share of the list in %
OLD, CHECK = (("2017-01-01", "2018-12-31"), ("2019-01-01", "2020-12-31")), ("2021-01-01", "2025-12-31")
COST, HEDGE, BORROW, MONEY, OWN, LEAST, MOST = .001, .0002, .05 / 252, 1e6, .10, 5, .10


class Data:
    def __init__(self, folder, last):
        c, m = (pd.read_pickle(folder / f"new_{k}.pkl")[:last] for k in ("close", "money"))
        c = c.dropna(axis=1, how="all")
        spy = c.SPY.pct_change()
        r = c.pct_change(fill_method=None)
        self.t, self.spy = c.index, spy.fillna(0).to_numpy()
        age = c.notna().cumsum()
        known = c.apply(lambda s: s.first_valid_index()) > pd.Timestamp("2016-03-01")      # listed before our prices begin: at least as old as the prices
        beta = r.rolling(63, min_periods=60).cov(spy).div(spy.rolling(63, min_periods=60).var(), axis=0)
        rest = r.sub(beta.mul(spy, axis=0)).rolling(63, min_periods=60).std() * 252 ** .5
        money = m.reindex(columns=c.columns).rolling(63, min_periods=40).median()
        theme = (age >= 63) & (money >= MONEY) & (beta >= .5) & (beta <= 2.5) & (rest >= OWN) & r.notna()
        months = self.t.month.to_numpy()
        self.when = np.flatnonzero(months[1:] != months[:-1])          # the last trading day of a month; traded a day later
        self.names = list(c.columns)
        self.r, self.beta = r.fillna(0).to_numpy(), beta.fillna(1).to_numpy()
        self.age = np.where(known.to_numpy()[None, :], age / 21, 999)
        self.theme, self.grown = theme.to_numpy(), (money / money.shift(250)).to_numpy()


class Book:
    def __init__(self, d, start, end):
        self.d, self.days, self.kept = d, pd.date_range(start, end), {}
        self.x = self.spread(d.spy)

    def spread(self, x):
        return pd.Series(x, self.d.t).reindex(self.days).fillna(0).to_numpy()

    def picks(self, k, rng=None):
        """Per month: weights of the funds, minus = bet against."""
        d, (n, v), out = self.d, k, []
        for i in self.d.when:
            w, ok = np.zeros(len(d.names)), np.flatnonzero(d.theme[i])
            if n == "crowded":
                g = d.grown[i][ok]
                ok, g = ok[np.isfinite(g)], g[np.isfinite(g)]
                short, long = ok[np.argsort(-g)][:int(round(len(ok) * v / 100))], []
            else:
                short, long = ok[d.age[i][ok] <= v], ok[d.age[i][ok] > 48] if n == "against" else []
            if rng is not None:                                        # the same number of theme funds, drawn by chance
                q = rng.permutation(np.flatnonzero(d.theme[i]))
                short, long = q[:len(short)], q[len(short):len(short) + len(long)]
            if len(short) >= LEAST and (n != "against" or len(long) >= LEAST):
                w[short] = -min(1 / len(short), MOST)
                if len(long):
                    w[long] = -w[short].sum() / len(long)
            out.append(w)
        return out

    def run(self, W, times=1, late=False):
        d, x, w, h = self.d, np.zeros(len(self.d.t)), np.zeros(len(self.d.names)), 0.0
        at = {i + 1 + late: (i, W[q]) for q, i in enumerate(d.when)}
        for i in range(len(x)):
            x[i] = w @ d.r[i] + h * d.spy[i] + w[w < 0].sum() * BORROW
            w = w * (1 + d.r[i])
            if i in at:                                               # traded at this close
                j, new = at[i]
                g = -float(new @ d.beta[j])
                x[i] -= times * (np.abs(new - w).sum() * COST + abs(g - h) * HEDGE)
                w, h = new.copy(), g
        return self.spread(x)

    def line(self, k, times=1, late=False):
        q = (k, times, late)
        if q not in self.kept:
            self.kept[q] = self.run(self.picks(k), times, late)
        return self.kept[q]

    def fake(self, rng, k):
        return self.run(self.picks(k, rng))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--funds", type=Path, default="/tmp/funds")
    ap.add_argument("--bot", type=Path, default="/tmp/s1/bot_1.npz")
    for f in ("test", "search", "check"):
        ap.add_argument(f"--{f}", action="store_true")
    ap.add_argument("--luck", nargs=2, type=int)
    a = ap.parse_args()
    if a.test:
        d, e = Data(a.funds, "2020-12-31"), Data(a.funds, "2019-06-28")
        for n, s in PLAYERS.items():
            for q in s:
                x, y = (Book(z, "2017-01-01", "2019-06-20").line((n, q)) for z in (d, e))
                assert np.allclose(x, y, atol=1e-10), n                # hiding the future changes nothing
            W = Book(d, *OLD[0]).picks((n, s[0]))
            print(n, "funds bet against, each half year:", [int((w < 0).sum()) for w in W][11::6])
        print("future hidden: same")
    if a.search or a.luck:
        d = Data(a.funds, OLD[1][1])
        B = [Book(d, *s) for s in OLD]
        if a.search:
            T.search(B, PLAYERS, FOUND, judge=T.judge_together)
        else:
            T.luck(B, PLAYERS, a.luck, judge=T.judge_together)
    if a.check:
        T.check(Book(Data(a.funds, CHECK[1]), *CHECK), PLAYERS, FOUND, CHECKED, a.bot)


if __name__ == "__main__":
    main()
