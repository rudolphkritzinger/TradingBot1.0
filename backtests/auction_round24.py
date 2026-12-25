"""Search round 24: US bond auctions, days on which big players must trade. Plan: results/plans/2026-12-25_Search_Round24_plan.md

Plain English: every month the US government sells a mountain of new bonds on dates that are announced in advance. Dealers make room by selling before the sale and buy back after it.
We sell before the auction or own after it. Prices and judging come from round 14, with the bar of round 21.

Usage:  git clone --depth 1 https://github.com/robcarver17/pysystemtrade   (commit bbf5cf8)
        auction dates: Kaggle, johnnykhan1/us-treasury-auction-results-1979-2026, file auctions_1979_2026.csv
        python backtests/auction_round24.py --futures <pysystemtrade>/data/futures --auctions auctions_1979_2026.csv --bot /tmp/s1/bot_1.npz --test | --search | --luck 0 40 | --check
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

import futures_round14 as G

BONDS = "US2 US5 US10 US20".split()
MARKET = {"2-Year": "US2", "3-Year": "US2", "5-Year": "US5", "7-Year": "US10", "10-Year": "US10", "20-Year": "US20", "30-Year": "US20"}      # the future that is closest to the bond being sold
DAYS = (5, 3, 8)
G.PLAN = "results/plans/2026-12-25_Search_Round24_plan.md"
G.FOUND, G.CHECKED = G.RESULTS / "2026-12-25_Search_Round24_practice.json", G.RESULTS / "2026-12-25_Search_Round24_check.json"
G.RAW, G.MONEY = BONDS, []
G.PLAYERS = dict(before=("sell before the auction", BONDS, DAYS), after=("own after the auction", BONDS, DAYS), beforeh=("sell before the auction, own the other bonds", BONDS, DAYS), afterh=("own after the auction, sell the other bonds", BONDS, DAYS))
G.TOP = 3.0
G.STAR, G.PARTNER, G.CHECK = .7, (1.0, .7, .8), (.7, .5)
RISK, FLOOR, MOST = .10 / G.YEAR ** .5, .33, 5.0                     # a day's usual swing of a full position; vol never below a third of its 5-year middle; dollars per market per dollar of account
AUCTIONS = Path(sys.argv[sys.argv.index("--auctions") + 1]) if "--auctions" in sys.argv else None


def auctions():
    d = pd.read_csv(AUCTIONS, low_memory=False)
    d = d[d.security_type.isin(["Note", "Bond"]) & (d.inflation_index_security.astype(str).str.lower() != "yes") & (d.floating_rate.astype(str).str.lower() != "yes")]
    term = d.original_security_term.where(d.original_security_term.isin(MARKET), d.security_term)
    d = d.assign(market=term.map(MARKET), day=pd.to_datetime(d.auction_date), told=pd.to_datetime(d.announcemt_date)).dropna(subset=["market", "day", "told"])
    return d[["market", "day", "told"]].drop_duplicates(["market", "day"]).sort_values("day")


class Auctions(G.Markets):
    def __init__(self, folder, span, hide=None):
        super().__init__(folder, span, hide)
        v = self.r[BONDS].rolling(120, min_periods=60).std()
        self.vol = v.clip(lower=FLOOR * v.rolling(1250, min_periods=60).median())
        a = auctions()
        self.sales = a[(a.day <= self.days[-1]) if hide is None else (a.told <= self.days[-1])]

    def held(self, player, n):
        """Position over each day, from the close before it. Sold from n sessions before the auction, but never before the day after it was announced, until the close of the auction day; or owned for n sessions from that close."""
        on = pd.DataFrame(0.0, self.days, BONDS)
        for m, day, told in self.sales.itertuples(index=False):
            i = int(self.days.searchsorted(day))
            if player.startswith("before"):
                lo = max(i - n + 1, int(self.days.searchsorted(told, side="right")) + 1)
                on.iloc[max(lo, 0):i + 1, BONDS.index(m)] = -1.0      # earns the returns of the last n sessions up to and including the auction day
            else:
                on.iloc[i + 1:i + 1 + n, BONDS.index(m)] = 1.0
        ok = (self.live[BONDS] & (self.vol > 0)).shift(1, fill_value=False)
        size = (RISK / self.vol).clip(upper=MOST).shift(1)
        w = on.where(ok, 0)
        if player.endswith("h"):                                      # the other bonds, with the same risk in total
            other = ok & (w == 0)
            k = other.sum(axis=1)
            w = w - other.astype(float).mul((w.sum(axis=1) / k.where(k > 0)).fillna(0), axis=0)
            w = w.where((k > 0), 0)
        return (w * size).fillna(0) / 2                               # two full positions make one dollar of usual risk; on most days there is at most that

    def line(self, player, n, times=1):
        h = self.held(player, n)
        trade = h.diff().abs().fillna(0) + 2 * self.roll[BONDS] * h.abs()
        x = (h * self.r[BONDS].fillna(0)).sum(axis=1) - (trade * self.cost[BONDS].fillna(0)).sum(axis=1) * times
        return x.iloc[self.lo:], float(trade.iloc[self.lo:].sum(axis=1).mean() * G.YEAR)


G.Markets = Auctions

if __name__ == "__main__":
    if "--test" in sys.argv:                                          # hides the future; shows no results
        folder = Path(sys.argv[sys.argv.index("--futures") + 1])
        S, H = Auctions(folder, G.OLD), Auctions(folder, G.OLD, "2005-06-30")
        for p in G.PLAYERS:
            x, y = S.line(p, 5)[0], H.line(p, 5)[0]
            print(p, "hiding the future changes the past by at most", float((x.reindex(y.index) - y).abs().max()), "; share of days with a position %.2f" % float((S.held(p, 5).iloc[S.lo:] != 0).any(axis=1).mean()))
        a = S.sales[S.sales.day >= G.OLD[0]]
        print("auctions 1990 to 2009:", a.groupby("market").size().to_dict(), "; sessions between the announcement and the auction, middle:", float(np.median(np.busday_count(a.told.values.astype("datetime64[D]"), a.day.values.astype("datetime64[D]")))))
        print("first day of each future:", {m: str(S.r[m].first_valid_index().date()) for m in BONDS})
    else:
        import argparse
        keep = argparse.ArgumentParser.parse_args

        def parse(self, args=None, namespace=None):                   # round 14's own options do not know --auctions
            i = sys.argv.index("--auctions")
            return keep(self, sys.argv[1:i] + sys.argv[i + 2:], namespace)

        argparse.ArgumentParser.parse_args = parse
        G.main()
