"""Search round 28: own (or sell) each of 48 futures on its own merits, with equal risk in six groups. Plan: results/plans/2026-12-25_Search_Round28_plan.md

Plain English: many futures gain or lose a little just because time passes. We own those that pay us for waiting, in bonds, shares, currencies, metals, energy and farm goods at once.
Prices and judging come from round 14, with the bar of round 21.

Usage:  git clone --depth 1 https://github.com/robcarver17/pysystemtrade   (commit bbf5cf8)
        python backtests/paid_round28.py --futures <pysystemtrade>/data/futures --bot /tmp/s1/bot_1.npz --test | --search | --luck 0 40 | --check
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

import futures_round14 as G

# left out before any result: second listings of the same thing, short-term interest rates (they hardly move, so they need huge amounts), and markets where one trade costs more than a fifth of a usual day's move or the cost is unknown
GROUPS = dict(bonds="US2 US5 US10 US20 GILT CAD10 JGB", shares="SP500 NASDAQ DAX FTSE100 HANG IBEX_mini MSCISING", currencies="AUD CAD CHF EUR GBP JPY MXP NOK NZD SEK ZAR BRE", metals="GOLD SILVER PLAT PALLAD COPPER",
              energy="CRUDE_W BRENT_W GASOIL GASOILINE HEATOIL GAS_US", farm="CORN WHEAT SOYBEAN SOYMEAL SOYOIL SUGAR11 COTTON2 CANOLA FEEDCOW LIVECOW LEANHOG")
GROUPS = {g: v.split() for g, v in GROUPS.items()}
NAMES = [m for v in GROUPS.values() for m in v]
G.PLAN = "results/plans/2026-12-25_Search_Round28_plan.md"
G.FOUND, G.CHECKED = G.RESULTS / "2026-12-25_Search_Round28_practice.json", G.RESULTS / "2026-12-25_Search_Round28_check.json"
G.RAW, G.MONEY = [m for m in NAMES if m != "SP500"], []
G.PLAYERS = dict(paid=("own what pays for waiting, sell what costs", NAMES, (60, 20, 120)), kept=("own what pays for waiting, stay out of the rest", NAMES, (60, 20, 120)), all=("own everything, with equal risk", NAMES, (120, 60, 250)),
                 cheap=("own what fell for years, sell what rose for years", NAMES, (5, 4, 6)), calm=("own what looks more dangerous than usual, sell what looks like a lottery ticket", NAMES, (250, 120, 375)))
G.TOP = 3.0
G.STAR, G.PARTNER, G.CHECK = .7, (1.0, .7, .8), (.7, .5)
RISK, FLOOR, MOST, STEP = .10 / G.YEAR ** .5, .33, 1.5, .25           # a day's usual swing if groups move apart; vol never below a third of its 5-year middle; dollars per market; traded only when the wish is this much of a full bet away
FULL = .3                                                             # yearly pay for waiting, per unit of yearly swing, that makes a full bet


class Paid(G.Markets):
    def __init__(self, folder, span, hide=None):
        super().__init__(folder, span, hide)
        self.r = self.r.where(self.r.abs() < .4)
        self.on = self.live[NAMES]
        v = self.r[NAMES].rolling(120, min_periods=60).std()
        self.floor = FLOOR * v.rolling(1250, min_periods=60).median()
        self.v = v.clip(lower=self.floor)
        self.g = self.gap[NAMES].ffill(limit=60).where(self.on)       # a year's gain from waiting, as a share of the price

    def wanted(self, player, n):
        """From -1 to 1 per market."""
        r = self.r[NAMES]
        if player == "all":
            return pd.DataFrame(1.0, self.days, NAMES)
        if player in ("paid", "kept"):
            w = (self.g.rolling(n, min_periods=n // 2).mean() / (self.v * G.YEAR ** .5) / FULL).clip(-1, 1)
            return w if player == "paid" else w.clip(lower=0)
        if player == "cheap":                                         # without the last year
            s = r.shift(250).rolling((n - 1) * 250, min_periods=int((n - 1) * 200)).sum()
            return (-s / (self.v * (n - 1) ** .5 * 250 ** .5)).clip(-1, 1)
        k = r.rolling(n, min_periods=int(n * .8)).skew()
        old = k.rolling(2500, min_periods=500)
        return (-(k - old.mean()) / old.std()).clip(-1, 1)

    def held(self, player, n):
        v = r_vol(self, n) if player == "all" else self.v
        w = self.wanted(player, n).where(self.on & (v > 0)).fillna(0)
        w = w.where(pd.Series(self.days.dayofweek == 4, self.days)).ffill().fillna(0)
        count = pd.concat({g: self.on[m].sum(axis=1) for g, m in GROUPS.items()}, axis=1)
        full = pd.DataFrame({m: RISK / v[m] / count[g].clip(lower=1) ** .5 / len(GROUPS) ** .5 for g, ms in GROUPS.items() for m in ms}).clip(upper=MOST)
        a, f, live = (w * full).fillna(0).to_numpy(), full.fillna(0).to_numpy(), self.on.to_numpy()
        h, now = np.zeros(a.shape), np.zeros(a.shape[1])
        for i in range(len(a)):
            now = np.where(~live[i] | (np.abs(a[i] - now) > STEP * f[i]), a[i], now)
            h[i] = now
        return pd.DataFrame(h, self.days, NAMES).shift(2).fillna(0)   # decided at one close, traded at the next, earning from the day after

    def line(self, player, n, times=1):
        h = self.held(player, n)
        trade = h.diff().abs().fillna(0) + 2 * self.roll[NAMES] * h.abs()
        x = (h * self.r[NAMES].fillna(0)).sum(axis=1) - (trade * self.cost[NAMES].fillna(0)).sum(axis=1) * times
        return x.iloc[self.lo:], float(trade.iloc[self.lo:].sum(axis=1).mean() * G.YEAR)


def r_vol(S, n):
    return S.r[NAMES].rolling(n, min_periods=n // 2).std().clip(lower=S.floor)


G.Markets = Paid

if __name__ == "__main__":
    if "--test" in sys.argv:                                          # hides the future and works out the costs; shows no results
        folder = Path(sys.argv[sys.argv.index("--futures") + 1])
        S, H = Paid(folder, G.OLD), Paid(folder, G.OLD, "2005-06-30")
        for p in G.PLAYERS:
            n = G.PLAYERS[p][2][0]
            (x, turn), y, h = S.line(p, n), H.line(p, n)[0], S.held(p, n).iloc[S.lo:]
            paid = 100 * G.YEAR * (S.line(p, n, 0)[0] - x).mean()
            print(p, "hiding the future changes the past by at most %.1e" % float((x.reindex(y.index) - y).abs().max()), "; markets %.1f, dollars held %.2f" % ((h != 0).sum(axis=1).mean(), h.abs().sum(axis=1).mean()), "; largest day %.3f" % x.abs().max(), "; usual swing a year %.1f%%, costs a year %.1f%%, traded %.0fx" % (100 * x.std() * G.YEAR ** .5, paid, turn))
        print("pay for waiting known, share of live days since 1990:", (S.g.notna() & S.on).loc["1990":].sum().div(S.on.loc["1990":].sum()).round(2).to_dict())
        print("cost, 0.01%:", (1e4 * S.cost[NAMES].loc["1990":].median()).round(1).to_dict())
        z = S.r[NAMES].loc["1990":].div(S.v.shift()).stack()
        print("largest days, in usual days:", z[z.abs() > 13].round(0).to_dict())
    else:
        G.main()
