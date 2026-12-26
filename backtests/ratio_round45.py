"""Search round 45: trends in one coin measured in Bitcoin. Plan: results/plans/2026-12-26_Search_Round45_plan.md

Plain English: we don't ask if ETH goes up, but if it goes up faster than Bitcoin. We own the one that is winning and bet against the other.

Usage:  python backtests/ratio_data.py --out /tmp/ratio
        python -W ignore backtests/ratio_round45.py --data /tmp/ratio --bot /tmp/s1/bot_1.npz --btc /tmp/chain/bars5.npz --test | --search | --luck 0 40 | --check
"""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

import two_stretch as T

RESULTS = Path(__file__).resolve().parents[1] / "results"
FOUND, CHECKED = RESULTS / "2026-12-26_Search_Round45_practice.json", RESULTS / "2026-12-26_Search_Round45_check.json"
FIRST, SECOND, NEW = ("2018-01-01", "2020-06-30"), ("2020-07-01", "2022-12-31"), ("2023-01-01", "2025-12-31")
PLAYERS = dict(breakout=(20, 10, 40), average=(100, 50, 200), push=(30, 15, 60))      # 4-hour bars; days; days
COST, STABLE = .0015, {"TUSDBTC"}                                      # per dollar moved from one coin to the other, both legs; a digital dollar is no coin of its own


class Ratios:
    def __init__(self, folder, end):
        self.pick = {int(y): [p for p in v if p not in STABLE] for y, v in json.loads((folder / "pick.json").read_text()).items()}
        self.bars = pd.date_range("2017-07-01", pd.Timestamp(end) + pd.Timedelta(hours=20), freq="4h")
        self.names = sorted({p for y, v in self.pick.items() if y <= pd.Timestamp(end).year for p in v})
        P = {}
        for p in self.names:
            a = np.load(folder / f"{p}.npy")
            d = pd.DataFrame(a[:, 1:5], pd.to_datetime(a[:, 0], unit="s"), columns=list("ohlc"))
            P[p] = d[~d.index.duplicated()].reindex(self.bars)
        self.c, self.h, self.l = (pd.DataFrame({p: P[p][k] for p in self.names}) for k in "chl")
        self.r = self.c.ffill(limit=6).pct_change(fill_method=None).clip(-.8, 4)
        self.live = pd.DataFrame({p: [p in self.pick.get(y, []) for y in self.bars.year] for p in self.names}, self.bars) & self.c.notna()
        dead = (self.c / self.c.shift(18) < .3).astype(int).groupby(self.bars.year).cummax().astype(bool)      # fell 70% in 3 days, such as LUNA: out for the rest of the year,
        self.live &= ~dead                                             # because a bet against it cannot keep earning on a coin that is already nearly worthless
        vol = self.r.rolling(180, min_periods=90).std() * 6 ** .5      # usual day, from the past 30 days
        self.size = (.02 / vol).clip(upper=1).fillna(0) / T_COINS

    def position(self, player, n):
        """+1: own the coin, sell Bitcoin; -1 the other way round. Known at the close of each 4-hour bar."""
        c = self.c.ffill(limit=6)
        if player == "average":
            s = np.sign(c / c.rolling(n * 6, min_periods=int(n * 6 * .9)).mean() - 1)
            return s.where(pd.Series(self.bars.hour == 20, self.bars), axis=0).ffill(limit=5).fillna(0)
        if player == "push":
            s = np.sign(c / c.shift(n * 6) - 1)
            return s.where(pd.Series(self.bars.hour == 20, self.bars), axis=0).ffill(limit=5).fillna(0)
        out = {}
        for p in self.names:                                           # the Bitcoin bot's idea, on the ratio: break of n bars, right side of the 200-bar average, stop 2 and trail 4 usual bars
            c, h, l = (x[p].ffill(limit=6).to_numpy() for x in (self.c, self.h, self.l))
            pc = np.r_[np.nan, c[:-1]]
            tr = np.fmax(h - l, np.fmax(np.abs(h - pc), np.abs(l - pc)))
            atr = pd.Series(tr).rolling(14).mean().to_numpy()
            top, low = pd.Series(h).rolling(n).max().shift(1).to_numpy(), pd.Series(l).rolling(n).min().shift(1).to_numpy()
            mean = pd.Series(c).rolling(200).mean().to_numpy()
            pos, s, stop, best = np.zeros(len(c)), 0, 0., 0.
            for i in range(200, len(c)):
                if not np.isfinite(c[i]):
                    s = 0
                elif s:
                    best = max(best, h[i]) if s > 0 else min(best, l[i])
                    stop = max(stop, best - 4 * atr[i]) if s > 0 else min(stop, best + 4 * atr[i])
                    if (c[i] - stop) * s <= 0:
                        s = 0
                if s == 0 and np.isfinite(atr[i]) and np.isfinite(mean[i]):
                    if c[i] > top[i] and c[i] > mean[i]:
                        s, stop, best = 1, c[i] - 2 * atr[i], c[i]
                    elif c[i] < low[i] and c[i] < mean[i]:
                        s, stop, best = -1, c[i] + 2 * atr[i], c[i]
                pos[i] = s
            out[p] = pos
        return pd.DataFrame(out, self.bars)


T_COINS = 12


class Book:
    def __init__(self, D, span, btc):
        self.D, self.span = D, span
        self.days = pd.date_range(*span)
        self.x = btc.reindex(self.days).fillna(0).to_numpy()
        self.on = np.asarray((D.bars >= span[0]) & (D.bars < pd.Timestamp(span[1]) + pd.Timedelta(days=1)))
        self.W, self.keep = {}, {}
        for p, ns in PLAYERS.items():
            for n in ns:
                w = D.position(p, n) * D.size
                w = w.where(D.live, 0)
                same = np.sign(w) == np.sign(w.shift())                # the size stays as it was bought until the direction changes or the month ends
                new = ~same | pd.DataFrame(np.repeat((D.bars.day == 1)[:, None] & (D.bars.hour == 0)[:, None], w.shape[1], 1), w.index, w.columns)
                self.W[p, n] = w.where(new).ffill().fillna(0).to_numpy()

    def run(self, W, times, late):
        W = np.vstack([np.zeros((1 + 6 * late, W.shape[1])), W[:-1 - 6 * late]])       # decided at one close, earned from the next bar; late: a day later
        r = (W * self.D.r.fillna(0).to_numpy()).sum(1) - np.abs(np.diff(W, axis=0, prepend=0)).sum(1) * COST * times
        return r[self.on].reshape(-1, 6).sum(1)

    def line(self, k, times=1, late=False):
        q = (k, times, late)
        if q not in self.keep:
            self.keep[q] = self.run(self.W[k], times, int(late))
        return self.keep[q]

    def fake(self, rng, k):
        """The same trades, each coin's moved to other dates within the stretch. Costs left out of the fake, so it is a lenient opponent."""
        i = np.flatnonzero(self.on)
        W, R = self.W[k][i], self.D.r.fillna(0).to_numpy()[i]
        out = np.zeros(len(i))
        for j in range(W.shape[1]):
            out += np.roll(W[:, j], int(rng.integers(180, len(i) - 180))) * R[:, j]
        return out.reshape(-1, 6).sum(1)


def bitcoin(bars, end):
    c = np.load(bars)["c"].reshape(-1, 288)[:, -1]
    s = pd.Series(c, pd.date_range("2012-01-01", periods=len(c)))[:end]
    return s.pct_change()


def main():
    ap = argparse.ArgumentParser()
    for k in ("data", "bot", "btc"):
        ap.add_argument(f"--{k}", type=Path, required=True)
    ap.add_argument("--luck", type=int, nargs=2)
    for k in ("test", "search", "check"):
        ap.add_argument(f"--{k}", action="store_true")
    a = ap.parse_args()
    if a.test:                                                         # shows no results
        D, H = Ratios(a.data, SECOND[1]), Ratios(a.data, "2019-12-31")
        b = Book(D, FIRST, bitcoin(a.btc, FIRST[1]))
        s = Book(D, SECOND, bitcoin(a.btc, SECOND[1]))
        for p, ns in PLAYERS.items():
            for n in ns:
                x, y = D.position(p, n)[H.names], H.position(p, n)
                print(p, n, "changed by hiding the future:", int((x.reindex(y.index) != y).sum().sum()), "| costs a year at usual size: %.1f%%, %.1f%%" % tuple(100 * 365 * (q.line((p, n), 0) - q.line((p, n))).mean() for q in (b, s)), "| money at work %.2f, %.2f" % tuple(np.abs(q.W[p, n][q.on]).sum(1).mean() for q in (b, s)))
        big = D.r.where(D.live).stack()
        print("largest 4-hour moves:", big[big.abs() > .45].round(2).to_dict())
        print("coins live:", D.live.sum(axis=1).groupby(D.bars.year).median().to_dict())
        return
    if a.check:
        T.check(Book(Ratios(a.data, NEW[1]), NEW, bitcoin(a.btc, NEW[1])), PLAYERS, FOUND, CHECKED, a.bot)
        return
    D = Ratios(a.data, SECOND[1])
    books = [Book(D, s, bitcoin(a.btc, s[1])) for s in (FIRST, SECOND)]
    if a.search:
        T.search(books, PLAYERS, FOUND)
    if a.luck:
        T.luck(books, PLAYERS, a.luck)


if __name__ == "__main__":
    main()
