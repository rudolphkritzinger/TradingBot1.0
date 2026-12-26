"""Search round 41: cheap, strong, sound or careful companies in Japan, Europe and Asia, set against their own markets. Plan: results/plans/2026-12-26_Search_Round41_plan.md

Plain English: in each region we own a basket of big companies of one kind and bet against that region's whole market with an index future. If the kind does better than the rest, we earn the
difference, whether shares rise or fall. Judging comes from round 14, with the bar of round 21.

Source: Fama-French baskets, Kaggle nikitamanaenkov/famafrench-factors-and-portfolios (french.zip of long_data.py). They hold the companies as known at the time, dead ones included.
Usage:  python backtests/abroad_round41.py --futures /tmp/long --bot /tmp/s1/bot_1.npz --test | --search | --luck 0 40 | --check
"""
import io
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

import futures_round14 as G

G.PLAN = "results/plans/2026-12-26_Search_Round41_plan.md"
G.FOUND, G.CHECKED = G.RESULTS / "2026-12-26_Search_Round41_practice.json", G.RESULTS / "2026-12-26_Search_Round41_check.json"
G.OLD, G.NEW, G.OPENED = ("1991-11-01", "2012-12-31"), ("2013-01-01", "2025-08-29"), "2026-12-26"
G.YEAR, G.TOP = 261, 3.0
G.STAR, G.PARTNER, G.CHECK = .7, (1.0, .7, .8), (.7, .5)
SIZES = (30, 20, 24)                                                   # 30: best 30% of the bigger half; 20: best fifth of the biggest fifth; 24: best fifth of the second biggest fifth
G.PLAYERS = dict(cheap=("low price for what the company owns", ["US"], SIZES), strong=("rose most over the past year, without the last month", ["US"], SIZES),
                 sound=("high profit", ["US"], SIZES), careful=("grew its possessions slowly", ["US"], SIZES))
KIND = dict(cheap=("BE-ME", -1), strong=("Prior_250_20", -1), sound=("OP", -1), careful=("INV", 0))      # name of the file, and which end of each size row is ours
TRADED = dict(cheap=.8, strong=7.0, sound=.8, careful=1.4)             # dollars traded a year per dollar held (a guess; the baskets are renewed every July, "strong" all the time)
COST, KEEP = .0025, .005                                              # per dollar traded; a year's extra for renewing the future and for tax on foreign dividends
REGIONS = ("Japan", "Europe", "Asia_Pacific_ex_Japan")


def table(z, path):
    """First table of a file, as fractions. Holes stay holes."""
    L = z.read(path).decode("latin1").splitlines()
    i = next(k for k, l in enumerate(L) if l.strip().startswith(",") and "," in l.strip()[1:])
    j = next((k for k in range(i + 1, len(L)) if not L[k].strip()[:8].isdigit()), len(L))
    d = pd.read_csv(io.StringIO("\n".join(["day" + L[i].strip()] + L[i + 1:j])))
    d.index = pd.to_datetime(d.pop("day").astype(str))
    d.columns = [c.strip() for c in d]
    return d.where(d > -99) / 100


class Abroad:
    def __init__(self, folder, span, hide=None):
        end = pd.Timestamp(hide or span[1])
        z, B = zipfile.ZipFile(folder / "french.zip"), "data/Developed/"
        cut = lambda d: d[:end]  # noqa: E731
        us = cut(pd.read_pickle(folder / "market.pkl"))
        self.market = pd.DataFrame({r: cut(table(z, f"{B}Factors/{r}_3_Factors_Daily.csv"))["Mkt-RF"] for r in REGIONS})
        self.days = self.market.index
        rf = cut(table(z, f"{B}Factors/Japan_3_Factors_Daily.csv")).RF.reindex(self.days).fillna(0)
        self.r = pd.DataFrame({"SP500": us["Mkt-RF"].reindex(self.days).fillna(0)})
        self.b = {}
        for p, (k, side) in KIND.items():
            six = {r: cut(table(z, f"{B}Portfolios/{r}_6_Portfolios_ME_{k}_Daily.csv")) for r in REGIONS}
            many = {r: cut(table(z, f"{B}Portfolios/{r}_25_Portfolios_ME_{k}_Daily.csv")) for r in REGIONS}
            for n, src, row, wide in ((30, six, 1, 3), (20, many, 4, 5), (24, many, 3, 5)):
                self.b[p, n] = pd.DataFrame({r: src[r].iloc[:, row * wide + (wide - 1 if side else 0)].reindex(self.days) - rf for r in REGIONS})
        self.lo = int(self.days.searchsorted(pd.Timestamp(span[0])))

    def line(self, player, n, times=1):
        a, m = self.b[player, n], self.market
        beta = (a.rolling(250, min_periods=200).cov(m) / m.rolling(250, min_periods=200).var()).clip(.3, 2)     # how much of the market is in the basket
        first = pd.Series(self.days.month, self.days).diff() != 0
        beta = beta.shift(2).where(first).ffill().fillna(1)            # renewed monthly from what was known two days before
        x = (a.fillna(0) - beta * m.fillna(0)).mean(axis=1) - (TRADED[player] * COST + KEEP) * times / G.YEAR      # a third of the money in each region
        return x.iloc[self.lo:], TRADED[player]


G.Markets = Abroad

if __name__ == "__main__":
    if "--test" in sys.argv:                                          # hides the future and checks the files; shows no results
        folder = Path(sys.argv[sys.argv.index("--futures") + 1])
        S, H = Abroad(folder, G.OLD), Abroad(folder, G.OLD, "2005-06-30")
        for p in G.PLAYERS:
            for n in SIZES:
                x, y = S.line(p, n)[0], H.line(p, n)[0]
                a = S.b[p, n].iloc[S.lo:]
                print(p, n, "hiding the future changes the past by at most %.1e" % float((x.reindex(y.index) - y).abs().max()), "; holes %.2f%%" % (100 * a.isna().mean().mean()), "; largest day %.3f" % x.abs().max(), "; usual swing a year %.1f%%, costs a year %.2f%%" % (100 * x.std() * G.YEAR ** .5, 100 * (TRADED[p] * COST + KEEP)),
                      "; moves with its market", S.b[p, n].iloc[S.lo:].corrwith(S.market.iloc[S.lo:]).round(2).to_list())
        z = zipfile.ZipFile(folder / "french.zip")
        for p, (k, side) in KIND.items():
            print(p, [table(z, f"data/Developed/Portfolios/Europe_{c}_Portfolios_ME_{k}_Daily.csv").columns[row * w + (w - 1 if side else 0)] for c, row, w in ((6, 1, 3), (25, 4, 5), (25, 3, 5))])
    else:
        G.main()
