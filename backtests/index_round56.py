"""Search round 56: companies thrown out of an index. Plan: results/plans/2026-12-26_Search_Round56_plan.md

Plain English: when a company leaves the S&P 500 or the S&P 400, index funds must sell it at any price. We buy it a day later and wait. When a company joins, they must buy, and we bet against it.
The market is hedged with a fund of small companies.

Data: price panel of backtests/news_data.py, and the lists of changes on Wikipedia, saved as hist500.html and sp400.html:
  https://en.wikipedia.org/wiki/Historical_components_of_the_S%26P_500 and https://en.wikipedia.org/wiki/List_of_S%26P_400_companies (read 26 December 2026)
Usage:  python backtests/index_round56.py --test | --search | --luck 0 40 | --check
"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

import two_stretch as T

RESULTS = Path(__file__).resolve().parents[1] / "results"
FOUND, CHECKED = RESULTS / "2026-12-26_Search_Round56_practice.json", RESULTS / "2026-12-26_Search_Round56_check.json"
PLAYERS = dict(out=(126, 63, 252), new=(126, 63, 252), both=(126, 63, 252))            # trading days a position is held
OLD, CHECK = (("2016-07-01", "2018-09-30"), ("2018-10-01", "2020-12-31")), ("2021-01-01", "2025-12-31")
COST, HEDGE, BORROW, EACH = .001, .0002, .01 / 252, .02                                # one position is 2% of the account


def changes(folder):
    out = []
    for k, f in ((500, "hist500.html"), (400, "sp400.html")):
        for t in pd.read_html(folder / f):
            t.columns = [" ".join(dict.fromkeys(map(str, c))) if isinstance(c, tuple) else str(c) for c in t.columns]
            if "Removed Ticker" in t.columns:
                when = pd.to_datetime(t[next(c for c in t.columns if "Date" in c)].astype(str).str.replace(r"\[.*", "", regex=True))
                out += [(k, s, d, str(x).replace("-", ".").strip()) for s in ("Added", "Removed") for d, x in zip(when, t[f"{s} Ticker"]) if isinstance(x, str)]
    e = pd.DataFrame(out, columns="index side day ticker".split()).drop_duplicates()
    # a company that only moves up from the 400 to the 500 isn't thrown out, and one that moves down from the 500 to the 400 isn't new
    other = e.merge(e, on="ticker", suffixes=("", "_2"))
    same = (other.day - other.day_2).abs() <= pd.Timedelta(days=7)
    up = other[same & (other["index"] == 400) & (other.side == "Removed") & (other.index_2 == 500) & (other.side_2 == "Added")]
    down = other[same & (other["index"] == 400) & (other.side == "Added") & (other.index_2 == 500) & (other.side_2 == "Removed")]
    drop = pd.concat([up, down])[["index", "side", "day", "ticker"]].drop_duplicates()
    e = e.merge(drop, how="left", indicator=True)
    return e[e._merge == "left_only"].drop(columns="_merge")


class Data:
    def __init__(self, panel, lists, last):
        c = pd.read_pickle(panel / "close.pkl")[:last]
        f = pd.read_pickle(panel / "funds.pkl")[:last]
        names = pd.read_pickle(panel / "names.pkl")
        money = pd.read_pickle(panel / "money.pkl")[:last]
        self.t, self.cols = c.index, c.columns
        r = c.pct_change(fill_method=None)
        small = f.IWM.pct_change().fillna(0)
        beta = r.rolling(126, min_periods=60).cov(small).div(small.rolling(126, min_periods=60).var(), axis=0).clip(.3, 2).ffill().fillna(1)
        self.r, self.beta, self.small, self.spy = r.fillna(0).to_numpy(), beta.to_numpy(), small.to_numpy(), f.SPY.pct_change().fillna(0).to_numpy()
        self.live = c.notna().to_numpy()
        rank = money.rank(axis=1, ascending=False)
        self.pool = (rank.between(200, 1200) if hasattr(rank, "between") else (rank >= 200) & (rank <= 1200)).to_numpy() & self.live      # where the chance picks come from
        place = {x: i for i, x in enumerate(c.columns)}
        self.events = []
        e = changes(lists)
        e = e[(e.day >= c.index[70]) & (e.day <= c.index[-1])]
        for side, day, tick in zip(e.side, e.day, e.ticker):
            n = names[(names.ticker == tick) & (names["min"] <= day) & (names["max"] >= day - pd.Timedelta(days=5)) & names.company.isin(place)]
            i = int(np.searchsorted(c.index, day))
            if len(n) and i + 1 < len(c) and self.live[i, place[n.company.iloc[0]]]:                  # still traded on the first day out of the index
                self.events.append((side, i, place[n.company.iloc[0]]))
        self.asked = len(e)


class Book:
    def __init__(self, d, start, end):
        self.d, self.days, self.kept = d, pd.date_range(start, end), {}
        self.x = self.spread(d.spy)

    def spread(self, x):
        return pd.Series(x, self.d.t).reindex(self.days).fillna(0).to_numpy()

    def run(self, k, times=1, late=False, rng=None):
        d, (name, hold) = self.d, k
        w = np.zeros_like(d.r)
        for side, i, j in d.events:
            s = 1 if side == "Removed" else -1
            if (s == 1 and name == "new") or (s == -1 and name == "out"):
                continue
            if rng is not None:
                j = rng.choice(np.flatnonzero(d.pool[i]))
            a = i + 1 + late                                          # bought at the close of the first day out, so it earns from the next day on
            w[a:a + hold, j] += s * EACH
        dead = ~d.live & (np.cumsum(d.live[::-1], axis=0)[::-1] == 0)    # no price any more: the money is back in cash
        w[dead] = 0
        gross = np.abs(w).sum(1)
        w = w / np.maximum(gross, 1)[:, None]
        h = -(w * np.vstack([d.beta[:1], d.beta[:-1]])).sum(1)
        turn, turn_h = np.abs(np.diff(w, axis=0, prepend=0)).sum(1), np.abs(np.diff(h, prepend=0))
        x = (w * d.r).sum(1) + h * d.small + (np.minimum(w, 0).sum(1) + np.minimum(h, 0)) * BORROW - times * (turn * COST + turn_h * HEDGE)
        return self.spread(x)

    def line(self, k, times=1, late=False):
        q = (k, times, late)
        if q not in self.kept:
            self.kept[q] = self.run(k, times, late)
        return self.kept[q]

    def fake(self, rng, k):
        return self.run(k, rng=rng)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--panel", type=Path, default="/tmp/news/panel")
    ap.add_argument("--lists", type=Path, default="/tmp/spx")
    ap.add_argument("--bot", type=Path, default="/tmp/s1/bot_1.npz")
    for f in ("test", "search", "check"):
        ap.add_argument(f"--{f}", action="store_true")
    ap.add_argument("--luck", nargs=2, type=int)
    a = ap.parse_args()
    if a.test:
        d, e = Data(a.panel, a.lists, "2020-12-31"), Data(a.panel, a.lists, "2019-06-28")
        for n, s in PLAYERS.items():
            x, y = (Book(z, "2016-07-01", "2019-06-20").line((n, s[0])) for z in (d, e))
            print(n, "largest gap when the future is hidden:", np.abs(x - y).max())
        v = pd.Series([(s, d.t[i].year) for s, i, _ in d.events]).value_counts().sort_index()
        print(d.asked, "changes,", len(d.events), "usable", v.to_dict())
    if a.search or a.luck:
        d = Data(a.panel, a.lists, OLD[1][1])
        B = [Book(d, *s) for s in OLD]
        if a.search:
            T.search(B, PLAYERS, FOUND, judge=T.judge_together)
        else:
            T.luck(B, PLAYERS, a.luck, judge=T.judge_together)
    if a.check:
        T.check(Book(Data(a.panel, a.lists, CHECK[1]), *CHECK), PLAYERS, FOUND, CHECKED, a.bot)


if __name__ == "__main__":
    main()
