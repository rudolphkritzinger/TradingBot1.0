"""Search round 26: the same raw material for two delivery months, one owned and one sold. Plan: results/plans/2026-12-25_Search_Round26_plan.md

Plain English: corn for September and corn for December are nearly the same thing, so the price of corn itself matters little. We bet only on the difference between the two.
Prices and judging come from round 14, with the bar of round 21.

Usage:  git clone --depth 1 https://github.com/robcarver17/pysystemtrade   (commit bbf5cf8)
        python backtests/months_round26.py --futures <pysystemtrade>/data/futures --bot /tmp/s1/bot_1.npz --test | --search | --luck 0 40 | --check
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

import futures_round14 as G

# left out before any result: gold, silver, platinum and palladium (the difference is only interest); cocoa, orange juice and coffee (one trade costs more than a usual day's move); red wheat, rice and oats (too few days with both prices)
NAMES = "SUGAR11 SUGAR_WHITE SOYOIL COTTON2 SOYMEAL LIVECOW CORN WHEAT LEANHOG FEEDCOW SOYBEAN CANOLA MILK MILLWHEAT COPPER HEATOIL GASOILINE CRUDE_W GAS_US_mini GASOIL BRENT_W".split()
G.PLAN = "results/plans/2026-12-25_Search_Round26_plan.md"
G.FOUND, G.CHECKED = G.RESULTS / "2026-12-25_Search_Round26_practice.json", G.RESULTS / "2026-12-25_Search_Round26_check.json"
G.RAW, G.MONEY = NAMES, []
G.PLAYERS = dict(later=("own the later month, sell the earlier one", NAMES, (120, 60, 250)), dearer=("own the dearer month, sell the cheaper one", NAMES, (60, 20, 120)), moving=("follow the way the difference has been moving", NAMES, (120, 60, 250)),
                 season=("what the difference did at this time of year before", NAMES, (10, 7, 13)), stretched=("against an unusually large difference", NAMES, (5, 3, 7)))
G.TOP = 3.0
G.STAR, G.PARTNER, G.CHECK = .7, (1.0, .7, .8), (.7, .5)
RISK, FLOOR, MOST, SHARE = .10 / G.YEAR ** .5, .33, 1.0, 6            # as in round 25; MOST is dollars per side
HIGH, HOME, LEAVE = .8, .5, 20                                        # days before the delivery month of the earlier contract at which we are out


class Months(G.Markets):
    def __init__(self, folder, span, hide=None):
        super().__init__(folder, span, hide)
        change, left, gain, gap = {}, {}, {}, {}
        for s in NAMES:
            m = pd.read_csv(folder / "multiple_prices_csv" / f"{s}.csv")
            m.index = pd.to_datetime(m.DATETIME).dt.normalize()
            m = m[m.PRICE.notna() & m.CARRY.notna()].groupby(level=0).last()       # both prices from the same moment
            m = m[(m.PRICE / m.CARRY).between(.2, 5)]                 # white sugar 1990 to 1993 has prices with the point in the wrong place
            m = m[(m.index <= self.days[-1]) & (m.index.dayofweek < 5)]
            early = np.minimum(G.months(m.PRICE_CONTRACT), G.months(m.CARRY_CONTRACT))      # counted as year times 12 plus month
            y, k = (early - 1) // 12, (early - 1) % 12 + 1
            first = pd.to_datetime(dict(year=y, month=k, day=1), errors="coerce")
            left[s] = (first - m.index.to_series()).dt.days
            n = np.sign(G.months(m.CARRY_CONTRACT) - G.months(m.PRICE_CONTRACT))
            other = (m.PRICE_CONTRACT != m.PRICE_CONTRACT.shift()) | (m.CARRY_CONTRACT != m.CARRY_CONTRACT.shift())
            gain[s] = ((m.PRICE.pct_change() - m.CARRY.pct_change()) * n).where(~other)      # nothing is counted on the day we move to the next months
            gap[s] = (m.PRICE - m.CARRY) / m.PRICE * 12 / (G.months(m.CARRY_CONTRACT) - G.months(m.PRICE_CONTRACT))
            change[s] = other.astype(float)
        self.change = pd.DataFrame(change).reindex(self.days).fillna(0)
        self.open = pd.DataFrame(left).reindex(self.days).ffill(limit=5) > LEAVE
        self.d = pd.DataFrame(gain).reindex(self.days).where(self.open)                   # the day's gain of owning the earlier month and selling the later one, in equal dollars
        self.g = pd.DataFrame(gap).reindex(self.days).where(self.open)                     # above 0: the earlier month is dearer

    def sized(self, n):
        v = self.d.rolling(n, min_periods=int(n * .5)).std()
        return v.clip(lower=FLOOR * v.rolling(1250, min_periods=60).median())

    def wanted(self, player, n):
        """+1: own the earlier month and sell the later one. -1: the other way round."""
        if player == "later":
            return pd.DataFrame(-1.0, self.days, NAMES)
        if player == "dearer":
            return np.sign(self.g.rolling(n, min_periods=n // 2).mean())
        if player == "moving":
            return np.sign(self.d.rolling(n, min_periods=n // 2).sum())
        if player == "season":                                        # the 21 sessions that start today, in each of the n years before
            f = self.d.fillna(0).rolling(21).sum().shift(-20).where(self.d.notna().rolling(21).sum().shift(-20) >= 11)
            old = [f.reindex(self.days - pd.Timedelta(days=round(365.25 * k)), method="ffill", limit=4).set_axis(self.days) for k in range(1, n + 1)]
            c = sum(o.notna().astype(int) for o in old)
            w = np.sign((sum(o.fillna(0) for o in old) / c).where(c >= .7 * n))
            first = pd.Series(self.days.month, self.days).diff() != 0
            return w.fillna(0).where(first).ffill()
        q = self.g.rolling(n * G.YEAR, min_periods=int(n * G.YEAR * .4)).rank(pct=True).to_numpy()
        out, now = np.zeros(q.shape), np.zeros(q.shape[1])
        for i in range(len(q)):
            v = q[i]
            now = np.where(~np.isfinite(v) | (now * (v - HOME) >= 0), 0, now)           # back in the middle: out
            now = np.where(v > HIGH, -1, np.where(v < 1 - HIGH, 1, now))
            out[i] = now
        return pd.DataFrame(out, self.days, NAMES)

    def held(self, player, n):
        vol = self.sized(n if player == "later" else 120)
        w = self.wanted(player, n)
        friday = pd.Series(self.days.dayofweek == 4, self.days)
        w = w.where(friday).ffill().fillna(0)
        first = (w != w.shift()) | (pd.Series(self.days.month, self.days).diff() != 0).to_numpy()[:, None] | (self.open & ~self.open.shift(fill_value=False))
        size = (RISK / vol / SHARE).clip(upper=MOST).where(first & (vol > 0)).ffill()
        return (w * size).shift(2).where(self.open.shift(1, fill_value=False)).fillna(0)       # wished at Friday's close, traded at the next one; near delivery we are out, by the calendar

    def line(self, player, n, times=1):
        h = self.held(player, n)
        trade = h.diff().abs().fillna(0) + 2 * self.change * h.abs()
        cost = self.cost[NAMES].fillna(0)                             # half a spread on each of the two sides
        x = (h * self.d.fillna(0)).sum(axis=1) - (trade * cost).sum(axis=1) * times
        return x.iloc[self.lo:], float(trade.iloc[self.lo:].sum(axis=1).mean() * G.YEAR)


G.Markets = Months

if __name__ == "__main__":
    if "--test" in sys.argv:                                          # hides the future; shows no results
        folder = Path(sys.argv[sys.argv.index("--futures") + 1])
        S, H = Months(folder, G.OLD), Months(folder, G.OLD, "2005-06-30")
        for p in G.PLAYERS:
            n = G.PLAYERS[p][2][0]
            x, y, h = S.line(p, n)[0], H.line(p, n)[0], S.held(p, n).iloc[S.lo:]
            print(p, "hiding the future changes the past by at most %.1e" % float((x.reindex(y.index) - y).abs().max()), "; markets held at once %.1f" % float((h != 0).sum(axis=1).mean()), "; dollars per side %.2f" % float(h.abs().sum(axis=1).mean()), "; largest day %.3f" % x.abs().max())
        d = S.d.loc["1990":]
        print("days with both prices:", d.notna().mean().round(2).to_dict())
        print("usual day, 0.01%:", (1e4 * d.std()).round(0).to_dict())
        print("cost, 0.01%:", (1e4 * S.cost[NAMES].loc["1990":].median()).round(1).to_dict())
        z = d.div(S.sized(120).shift().loc["1990":]).stack()
        print("largest days, in usual days:", z[z.abs() > 12].round(0).to_dict())
        print("prices that did not move, share of days:", (d == 0).sum().div(d.notna().sum()).round(2).to_dict())
    else:
        G.main()
