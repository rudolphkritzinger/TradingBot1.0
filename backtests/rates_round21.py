"""Search round 21: bonds and share indices of different countries against each other, 1990 to March 2024. Plan: results/plans/2026-12-25_Search_Round21_plan.md

Plain English: own the bonds (or share indices) that score best and sell the ones that score worst, with the same risk on both sides, renewed once a month. Prices and judging come from round 14.

Usage:  git clone --depth 1 https://github.com/robcarver17/pysystemtrade   (commit bbf5cf8)
        python backtests/rates_round21.py --futures <pysystemtrade>/data/futures --bot /tmp/s1/bot_1.npz --test | --search | --luck 0 40 | --check
"""
import numpy as np
import pandas as pd

import futures_round14 as G

BONDS = "FED SOFR EURIBOR US2 US5 US10 US20 CAD10 GILT JGB".split()        # SOFR is the old Eurodollar future before 2023
SHARES = "SP500 NASDAQ SP400 FTSE100 FTSE250 DAX HANG SGX MSCISING".split()
G.PLAN = "results/plans/2026-12-25_Search_Round21_plan.md"
G.FOUND, G.CHECKED = G.RESULTS / "2026-12-25_Search_Round21_practice.json", G.RESULTS / "2026-12-25_Search_Round21_check.json"
G.RAW, G.MONEY = BONDS, SHARES
G.PLAYERS = dict(roll=("bonds that pay most for waiting against those that pay least", BONDS, (60, 20, 120)), front=("short-term against long-term bonds", BONDS, (250, 120, 500)), bstrong=("strong against weak bonds", BONDS, (250, 120, 375)),
                 income=("share indices that pay most for waiting", SHARES, (250, 120, 375)), istrong=("strong against weak share indices", SHARES, (250, 120, 375)), icheap=("share indices that fell behind over years", SHARES, (5, 4, 6)))
G.LEAST, G.TOP = 4, 3.0
G.STAR, G.PARTNER, G.CHECK = .7, (1.0, .7, .8), (.7, .5)
RISK, FLOOR, MOST = .10 / G.YEAR ** .5, .33, 5.0                     # a day's usual swing per side; vol is never taken below a third of its 5-year middle; dollars per market per dollar of account


class Rates(G.Markets):
    def __init__(self, folder, span, hide=None):
        super().__init__(folder, span, hide)
        v = self.r.rolling(120, min_periods=60).std()
        self.vol = v.clip(lower=FLOOR * v.rolling(1250, min_periods=60).median())

    def score(self, player, n):
        names = G.PLAYERS[player][1]
        r, v = self.r[names], self.vol[names]
        if player in ("roll", "income"):
            return self.gap[names].rolling(n, min_periods=int(n * .6)).mean() / v
        if player == "front":
            return -r.rolling(n, min_periods=int(n * .8)).std()
        if player in ("bstrong", "istrong"):
            return r.rolling(n, min_periods=int(n * .8)).sum() / v
        return -r.shift(250).rolling((n - 1) * 250, min_periods=int((n - 1) * 200)).sum() / v

    def line(self, player, n, times=1):
        names = G.PLAYERS[player][1]
        s = self.score(player, n).where(self.live[names] & (self.vol[names] > 0))
        k, c = s.rank(axis=1, method="first"), s.notna().sum(axis=1)
        third = (c / 3).round().clip(lower=1)
        w = k.gt(c - third, axis=0).astype(float) - k.le(third, axis=0).astype(float)
        w = (w.where(s.notna(), 0) / self.vol[names]).replace([np.inf, -np.inf], 0).fillna(0).div(third, axis=0) * RISK
        w = w.clip(-MOST, MOST).where(c >= G.LEAST, 0)
        month = pd.Series(self.days.month, self.days)
        w = w.where(month != month.shift(), np.nan).ffill().fillna(0)      # set at the close of the first trading day of a month
        held = w.shift(2).fillna(0)                                       # traded at the next close, earning from the day after
        trade = held.diff().abs().fillna(0) + 2 * self.roll[names] * held.abs()
        x = (held * self.r[names].fillna(0)).sum(axis=1) - (trade * self.cost[names].fillna(0)).sum(axis=1) * times
        return x.iloc[self.lo:], float(trade.iloc[self.lo:].sum(axis=1).mean() * G.YEAR)


G.Markets = Rates

if __name__ == "__main__":
    G.main()
