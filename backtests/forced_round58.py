"""Search round 58: funds that own what others must sell or must insure. Plan: results/plans/2026-12-26_Search_Round58_plan.md

Plain English: some big owners must sell a bond when its grade drops, whatever the price. Others pay a little extra for a right they like to have. We own the fund on the other side of that,
and bet against ordinary funds that move with it, so only the extra payment is left.

Data: old_close.pkl and new_close.pkl of backtests/fund_data.py (dividends included).
Usage:  python backtests/forced_round58.py --test | --search | --luck 0 40 | --check
"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

import two_stretch as T

RESULTS = Path(__file__).resolve().parents[1] / "results"
FOUND, CHECKED = RESULTS / "2026-12-26_Search_Round58_practice.json", RESULTS / "2026-12-26_Search_Round58_check.json"
WINDOWS = (250, 125, 500)                                              # days used to work out the hedge
PLAYERS = dict(fallen=WINDOWS, homes=WINDOWS, swaps=WINDOWS)
OWN = dict(fallen=("ANGL", ("HYG", "IEF")), homes=("MBB", ("SHY", "IEF")), swaps=("CWB", ("SPY", "HYG")))
OLD, CHECK = (("2012-09-01", "2015-12-31"), ("2016-01-01", "2019-12-31")), ("2020-01-01", "2025-12-31")
COST, LOAN = .0005, .005 / 252                                         # per dollar traded; own fund bought with borrowed money, above the cash rate
SHORT = dict(HYG=.0075 / 252, SPY=.0025 / 252, IEF=.0025 / 252, SHY=.0025 / 252)


def clean(c):
    """A close more than 4% away from the close before and the close after, on the same side, is a wrong price (in ANGL in 2013, one of them 49% too high) and is left out."""
    before, after = c / c.shift() - 1, c / c.shift(-1) - 1
    return c.mask(((before > .04) & (after > .04)) | ((before < -.04) & (after < -.04)))


class Book:
    def __init__(self, folder, start, end, hide=None):
        a, b = (pd.read_pickle(folder / f"{k}_close.pkl").sort_index() for k in ("old", "new"))
        need = sorted({s for o, h in OWN.values() for s in (o, *h)} | {"BIL", "SPY"})
        a, b = clean(a[need]), clean(b[need])
        r = [x.ffill(limit=5).pct_change(fill_method=None) for x in (a, b)]
        cut = r[1].index[1]
        r = pd.concat([r[0][r[0].index < cut], r[1][r[1].index >= cut]])[:hide or end]
        r = r[r.SPY.notna()]
        self.r = r.sub(r.BIL, axis=0).fillna(0)
        self.days, self.kept = pd.date_range(start, min(pd.Timestamp(hide or end), pd.Timestamp(end))), {}
        self.x = self.spread(self.r.SPY)

    def spread(self, x):
        return x.reindex(self.days).fillna(0).to_numpy()

    def sizes(self, k):
        """Hedge sizes from five-day moves, set at a month's last close."""
        own, hedge = OWN[k[0]]
        w = self.r.rolling(5).sum()
        out = {}
        month = pd.Series(self.r.index.month, self.r.index)
        first = self.r.index.get_loc(self.r[own].ne(0).idxmax())
        for i in np.flatnonzero((month != month.shift(-1)).to_numpy()[:-1]):
            z = w.iloc[max(first + 5, i - k[1] + 1):i + 1]
            if len(z) >= 60:
                b = np.linalg.lstsq(z[list(hedge)].to_numpy(), z[own].to_numpy(), rcond=None)[0]
                out[self.r.index[i]] = np.clip(b, 0, 1.5)
        return pd.DataFrame(out, index=list(hedge)).T.reindex(self.r.index).ffill()

    def parts(self, k, times=1, late=False):
        own, hedge = OWN[k[0]]
        s = self.sizes(k).shift(2 if late else 1)                      # late: one day after the close that decides
        on = s.iloc[:, 0].notna().astype(float)
        s = s.fillna(0)
        turn = s.diff().abs().sum(axis=1) + on.diff().abs().fillna(0) * (1 + s.sum(axis=1))
        paid = turn * COST + on * LOAN + sum(s[h] * SHORT[h] for h in hedge)
        return on * self.r[own] - (s * self.r[list(hedge)]).sum(axis=1), paid * times

    def line(self, k, times=1, late=False):
        q = (k, times, late)
        if q not in self.kept:
            x, paid = self.parts(k, times, late)
            self.kept[q] = self.spread(x - paid)
        return self.kept[q]

    def fake(self, rng, k):
        """The same position, but bought or sold short by a coin toss each quarter, with the same costs."""
        x, paid = self.parts(k)
        s = np.repeat(rng.choice((-1, 1), len(x) // 63 + 1), 63)[:len(x)]
        return self.spread(x * s - paid)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", type=Path, default="/tmp/funds")
    ap.add_argument("--bot", type=Path, default="/tmp/s1/bot_1.npz")
    for f in ("test", "search", "check"):
        ap.add_argument(f"--{f}", action="store_true")
    ap.add_argument("--luck", nargs=2, type=int)
    a = ap.parse_args()
    if a.test:
        A, B = Book(a.data, OLD[0][0], OLD[1][1]), Book(a.data, OLD[0][0], OLD[1][1], hide="2017-06-14")
        for p in PLAYERS:
            for n in WINDOWS:
                x, y = A.line((p, n)), B.line((p, n))
                s = A.sizes((p, n))[OLD[0][0]:]
                print(p, n, "largest gap when the future is hidden: %.1e" % np.abs(x[:len(y)] - y).max(), "| sizes, middle:", s.median().round(2).to_dict(), "| costs a year %.2f%%" % (100 * 365 * (A.line((p, n), times=0) - x).mean()), "| usual swing a year %.1f%%" % (100 * x.std() * 365 ** .5), "| worst day %.1f%%" % (100 * x.min()))
    if a.search or a.luck:
        books = [Book(a.data, *s) for s in OLD]
        if a.search:
            T.search(books, PLAYERS, FOUND, judge=T.judge_together)
        else:
            T.luck(books, PLAYERS, a.luck, judge=T.judge_together)
    if a.check:
        T.check(Book(a.data, *CHECK), PLAYERS, FOUND, CHECKED, a.bot)


if __name__ == "__main__":
    main()
