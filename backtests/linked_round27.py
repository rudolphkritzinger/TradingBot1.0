"""Search round 27: raw materials that are linked in real life, one owned and the other sold. Plan: results/plans/2026-12-25_Search_Round27_plan.md

Plain English: soybeans are pressed into meal and oil, and crude oil is boiled into petrol and diesel. Their prices can drift apart, but not without limit. We bet on the gap between them.
Prices and judging come from round 14, with the bar of round 21.

Usage:  git clone --depth 1 https://github.com/robcarver17/pysystemtrade   (commit bbf5cf8)
        python backtests/linked_round27.py --futures <pysystemtrade>/data/futures --bot /tmp/s1/bot_1.npz --test | --search | --luck 0 40 | --check
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

import futures_round14 as G

# left out before any result, because one trade costs too much: New York against London cocoa, platinum against palladium
PAIRS = {"beans : meal and oil": ("SOYBEAN", "SOYMEAL SOYOIL"), "crude oil : petrol and heating oil": ("CRUDE_W", "GASOILINE HEATOIL"), "petrol : heating oil": ("GASOILINE", "HEATOIL"), "US : Brent oil": ("CRUDE_W", "BRENT_W"),
         "heating oil : gasoil": ("HEATOIL", "GASOIL"), "gas : crude oil": ("GAS_US", "CRUDE_W"), "white : raw sugar": ("SUGAR_WHITE", "SUGAR11"), "wheat : corn": ("WHEAT", "CORN"), "wheat : hard wheat": ("WHEAT", "REDWHEAT"),
         "corn : beans": ("CORN", "SOYBEAN"), "canola : soy oil": ("CANOLA", "SOYOIL"), "gold : silver": ("GOLD", "SILVER"), "gold : platinum": ("GOLD", "PLAT"),
         "young : fat cattle": ("FEEDCOW", "LIVECOW"), "young cattle : corn": ("FEEDCOW", "CORN"), "pigs : cattle": ("LEANHOG", "LIVECOW"), "pigs : corn": ("LEANHOG", "CORN")}
P = list(PAIRS)
NAMES = sorted({m for a, b in PAIRS.values() for m in [a, *b.split()]})
G.PLAN = "results/plans/2026-12-25_Search_Round27_plan.md"
G.FOUND, G.CHECKED = G.RESULTS / "2026-12-25_Search_Round27_practice.json", G.RESULTS / "2026-12-25_Search_Round27_check.json"
G.RAW, G.MONEY = NAMES, []
G.PLAYERS = dict(back=("the gap is unusually large: bet that it closes", P, (250, 120, 500)), away=("follow the way the gap has been moving", P, (120, 60, 250)), season=("what the gap did in the same three months of earlier years", P, (10, 7, 13)), scarce=("own the scarcer of the two, sell the other", P, (60, 20, 120)))
G.TOP = 3.0
G.STAR, G.PARTNER, G.CHECK = .7, (1.0, .7, .8), (.7, .5)
RISK, FLOOR, MOST, SHARE = .10 / G.YEAR ** .5, .33, 1.0, 5            # a day's usual swing; vol never below a third of its 5-year middle; dollars per side and pair; full bets that make up that swing
FAR, NEAR, OFF = 1.5, .25, .3                                          # usual swings from the middle: in, out; resized only when the size is this far off


class Linked(G.Markets):
    def __init__(self, folder, span, hide=None):
        super().__init__(folder, span, hide)
        self.r = self.r.where(self.r.abs() < .4)                      # white sugar 1990 to 1993 has prices with the point in the wrong place
        r = self.r[NAMES]
        v = r.rolling(120, min_periods=60).std()
        self.v = v.clip(lower=FLOOR * v.rolling(1250, min_periods=60).median())
        u = (r / self.v.shift()).where(self.live[NAMES])              # moves in usual days, with what was known the day before
        side = lambda X, names: X[names.split()].mean(axis=1, skipna=False)  # noqa: E731
        self.legs = {p: {a: 1.0, **{m: -1 / len(b.split()) for m in b.split()}} for p, (a, b) in PAIRS.items()}
        self.d = pd.DataFrame({p: u[a] - side(u, b) for p, (a, b) in PAIRS.items()})          # above 0: the first one won
        self.ok = self.d.notna().rolling(10, min_periods=1).max() > 0
        self.g = pd.DataFrame({p: self.gap[a] - side(self.gap, b) for p, (a, b) in PAIRS.items()})
        self.usual = self.d.rolling(120, min_periods=60).std()

    def wanted(self, player, n):
        """+1: own the first and sell the second. -1: the other way round."""
        d, first = self.d, pd.Series(self.days.quarter, self.days).diff() != 0
        if player == "away":
            return np.sign(d.rolling(n, min_periods=int(n * .7)).sum())
        if player == "scarce":
            return np.sign(self.g.rolling(n, min_periods=n // 2).mean())
        if player == "season":
            f = d.fillna(0).rolling(63).sum().shift(-62).where(d.notna().rolling(63).sum().shift(-62) >= 40)
            old = [f.reindex(self.days - pd.Timedelta(days=round(365.25 * k)), method="ffill", limit=4).set_axis(self.days) for k in range(1, n + 1)]
            c = sum(o.notna().astype(int) for o in old)
            return np.sign((sum(o.fillna(0) for o in old) / c).where(c >= .7 * n)).fillna(0).where(first).ffill()
        c = d.fillna(0).cumsum().where(self.ok)
        z = ((c - c.rolling(n, min_periods=int(n * .7)).mean()) / c.rolling(n, min_periods=int(n * .7)).std()).to_numpy()
        out, now = np.zeros(z.shape), np.zeros(z.shape[1])
        for i in range(len(z)):
            v = np.where(np.isfinite(z[i]), z[i], 0)
            now = np.where(now * v >= -NEAR, 0, now)                  # back in the middle, or no price: out
            now = np.where((now == 0) & (np.abs(v) > FAR), -np.sign(v), now)
            out[i] = now
        return pd.DataFrame(out, self.days, P)

    def held(self, player, n):
        w = self.wanted(player, n).where(self.ok).fillna(0)
        when = self.days.dayofweek == 4 if player == "back" else (pd.Series(self.days.month).diff() != 0).to_numpy()      # closing gaps weekly, the others monthly
        w = w.where(pd.Series(when, self.days)).ffill().where(self.ok).fillna(0)
        total = pd.DataFrame(0.0, self.days, NAMES)
        for p in P:
            size = {m: (RISK / SHARE / self.usual[p] / self.v[m]).clip(upper=MOST) for m in self.legs[p]}
            a = size[next(iter(size))].to_numpy()
            wish, fresh, now = w[p].to_numpy(), np.zeros(len(w), bool), np.nan
            for i in range(len(w)):
                if np.isfinite(a[i]) and (not np.isfinite(now) or wish[i] != wish[i - 1] or abs(a[i] / now - 1) > OFF):
                    fresh[i], now = True, a[i]
            for m, k in self.legs[p].items():
                total[m] += (w[p] * size[m].where(fresh).ffill()).fillna(0) * k
        return total.shift(2).fillna(0)                               # decided at one close, traded at the next, earning from the day after

    def line(self, player, n, times=1):
        h = self.held(player, n)
        trade = h.diff().abs().fillna(0) + 2 * self.roll[NAMES] * h.abs()
        x = (h * self.r[NAMES].fillna(0)).sum(axis=1) - (trade * self.cost[NAMES].fillna(0)).sum(axis=1) * times
        return x.iloc[self.lo:], float(trade.iloc[self.lo:].sum(axis=1).mean() * G.YEAR)


G.Markets = Linked

if __name__ == "__main__":
    if "--test" in sys.argv:                                          # hides the future and works out the costs; shows no results
        folder = Path(sys.argv[sys.argv.index("--futures") + 1])
        S, H = Linked(folder, G.OLD), Linked(folder, G.OLD, "2005-06-30")
        for p in G.PLAYERS:
            n = G.PLAYERS[p][2][0]
            (x, turn), y, h = S.line(p, n), H.line(p, n)[0], S.held(p, n).iloc[S.lo:]
            paid = 100 * G.YEAR * (S.line(p, n, 0)[0] - x).mean()
            print(p, "hiding the future changes the past by at most %.1e" % float((x.reindex(y.index) - y).abs().max()), "; dollars held %.2f" % float(h.abs().sum(axis=1).mean()), "; largest day %.3f" % x.abs().max(), "; usual swing a year %.1f%%, costs a year %.1f%%, traded %.0fx" % (100 * x.std() * G.YEAR ** .5, paid, turn))
        print("pairs, share of days since 1990:", S.d.loc["1990":].notna().mean().round(2).to_dict())
        print("cost, 0.01%:", (1e4 * S.cost[NAMES].loc["1990":].median()).round(1).to_dict())
        z = S.d.loc["1990":].div(S.usual.shift()).stack()
        print("largest days, in usual days:", z[z.abs() > 11].round(0).to_dict())
    else:
        G.main()
