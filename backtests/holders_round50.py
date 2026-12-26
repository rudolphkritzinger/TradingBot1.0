"""Search round 50: follow what the big investors report. Plan: results/plans/2026-12-26_Search_Round50_plan.md

Plain English: every large US investor must publish its shares 45 days after each quarter. We own the companies that more and more of them buy, bet against the ones they leave, and
change the list four times a year.

Usage:  stocks as in round 11 (/tmp/stocks.npz) and names from round 18 (/tmp/news/panel/names.pkl); reports from Hugging Face, ZipLime/institutional-portfolio-13f, revision 990c70ab,
        data/features/knowledge_year=YEAR/part-0000.parquet saved as /tmp/f13/fYEAR.parquet (2021 to 2025 only after something is locked)
        python backtests/holders_round50.py --test | --search | --luck 0 40 | --check
"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

import two_stretch as T

RESULTS = Path(__file__).resolve().parents[1] / "results"
FOUND, CHECKED = RESULTS / "2026-12-26_Search_Round50_practice.json", RESULTS / "2026-12-26_Search_Round50_check.json"
PLAYERS = dict(joined=(10, 5, 20), added=(10, 5, 20), crowded=(10, 5, 20))      # share of the list on each side, in %
OLD, CHECK = (("2016-08-23", "2018-06-30"), ("2018-07-01", "2020-12-31")), ("2021-01-01", "2025-12-31")
COST, BORROW, LIST, HOLDERS = .0005, .01, 500, 50
FUNDS = ["QQQ", "SPY", "IWM", "DIA", "GLD", "TLT", "EEM", "SLV", "USO", "HYG", "XLF", "VXX"]      # not companies


class Data:
    def __init__(self, a, last):
        z = np.load(a.stocks)
        t = pd.to_datetime(z["t"], unit="D")
        n = int(t.searchsorted(pd.Timestamp(last), side="right"))
        self.t, f = t[:n], lambda k: z[k][:n].astype(float)  # noqa: E731
        self.night, self.day, money, rank = f("night"), f("day"), f("money"), f("rank")
        self.move = (1 + self.night) * (1 + self.day) - 1
        self.money = pd.DataFrame(money).rolling(63, min_periods=40).median().to_numpy()
        months, now = np.isfinite(rank).any(axis=1), np.zeros(rank.shape[1], bool)
        self.member = np.zeros(rank.shape, bool)
        for i in range(n):
            self.member[i] = now & np.isfinite(self.move[i])
            if months[i] and i + 1 < n:                               # a month end is only known when the next day exists
                now = rank[i] <= LIST
        self.fund = np.isin(z["ticker"], FUNDS)
        s = np.load(a.spy)
        spy = pd.Series(s["c"], pd.to_datetime(s["t"], unit="s").normalize())
        self.spy = spy.pct_change().reindex(self.t).fillna(0).to_numpy()
        m = pd.DataFrame(self.move)
        x = pd.Series(self.spy)
        self.beta = m.rolling(126, min_periods=60).cov(x).div(x.rolling(126, min_periods=60).var(), axis=0).clip(0, 3).fillna(1).to_numpy()
        # which column carried which ticker on which day
        w = pd.read_pickle(a.names)
        ends = [self.t[np.flatnonzero(np.isfinite(self.move[:, j]))[-1]] if np.isfinite(self.move[:, j]).any() else None for j in range(self.move.shape[1])]
        rows = []
        for j, (k, e) in enumerate(zip(z["ticker"], ends)):
            if e is None:
                continue
            c = w[(w.ticker == k) & (w["max"] >= e) & (w["min"] <= pd.Timestamp("2025-12-31"))]
            if len(c):
                rows += [(j, r.ticker, r["min"], r["max"]) for _, r in w[w.company == c.iloc[0].company].iterrows()]
        names = pd.DataFrame(rows, columns=["j", "ticker", "a", "b"])
        # rebalancing days: the first trading day from the 20th of February, May, August and November on
        self.when, got = [], []
        q = pd.concat([pd.read_parquet(p, columns=["knowledge_date", "ticker", "period_of_report", "n_managers", "n_new", "n_exits", "n_increased", "n_decreased", "value_usd_total"]) for p in sorted(a.reports.glob("f20*.parquet")) if int(p.stem[1:]) <= pd.Timestamp(last).year])
        q["known"], q["period"] = q.knowledge_date.dt.tz_localize(None), pd.to_datetime(q.period_of_report)
        for y in range(2016, pd.Timestamp(last).year + 1):
            for m_, end in ((2, f"{y - 1}-12-31"), (5, f"{y}-03-31"), (8, f"{y}-06-30"), (11, f"{y}-09-30")):
                d = pd.Timestamp(y, m_, 20)
                i = int(self.t.searchsorted(d))
                if i >= len(self.t) or self.t[i] - d > pd.Timedelta(days=6):
                    continue
                g = q[(q.period == end) & (q.known < self.t[i])].sort_values("known").groupby("ticker").tail(1).set_index("ticker")
                u = names[(names.a <= self.t[i]) & (names.b >= self.t[i] - pd.Timedelta(days=7))].drop_duplicates("j", keep="last").set_index("j").ticker
                got.append(g.reindex(u.str.replace(".", "", regex=False).where(~u.isin(g.index), u)).set_axis(u.index).reindex(range(self.move.shape[1])))
                self.when.append(i)
        self.reports = got

    def score(self, player, k):
        g, i = self.reports[k], self.when[k]
        if player == "joined":
            s = (g.n_new - g.n_exits) / g.n_managers
        elif player == "added":
            s = (g.n_increased - g.n_decreased) / g.n_managers
        else:
            s = g.value_usd_total / self.money[i]                     # how many days of trading the big investors would need to get out
        paper = (g.n_new > g.n_managers / 2) | (g.n_exits > g.n_managers / 2)      # most holders "new" at once: the company changed its registration number, nobody decided anything
        return s.where((g.n_managers >= HOLDERS) & ~paper & ~self.fund & self.member[i]).to_numpy(float)


class Book:
    def __init__(self, d, start, end):
        self.d, self.days = d, pd.date_range(start, end)
        self.x = self.spread(d.spy)
        self.kept = {}

    def spread(self, x):
        return pd.Series(x, self.d.t).reindex(self.days).fillna(0).to_numpy()

    def picks(self, k, rng=None):
        d, (player, part), out = self.d, k, []
        for q in range(len(d.when)):
            s, w = d.score(player, q), np.zeros(d.move.shape[1])
            ok = np.flatnonzero(np.isfinite(s))
            m = int(round(len(ok) * part / 100))
            if m >= 5:
                o = ok[np.argsort(s[ok], kind="stable")] if rng is None else rng.permutation(ok)
                w[o[-m:]], w[o[:m]] = 1 / m, -1 / m
            out.append(w)
        return out

    def run(self, W, times=1, late=False):
        """Decided at a close, traded at the next open (late: a day on). Sizes drift with prices in between; what is left of the market's move is hedged with the S&P 500 fund."""
        d, x = self.d, np.zeros(len(self.d.t))
        first = [i + 1 + late for i in d.when]
        w, hedge = np.zeros(d.move.shape[1]), 0.0
        for i in range(len(x)):
            if i in first:
                new = W[first.index(i)]
                night = np.nan_to_num(d.night[i])
                x[i] = w @ night + hedge * d.spy[i]                   # the hedge is changed at the close
                now = w * (1 + night)
                cost = np.abs(new - now).sum() * COST
                w = np.where(np.isfinite(d.move[i]), new, 0)
                r = np.nan_to_num(d.day[i])
                x[i] += w @ r - times * cost
                old, hedge = hedge, -float(w @ d.beta[i - 1])
                x[i] -= times * abs(hedge - old) * COST
            else:
                r = np.nan_to_num(d.move[i])
                x[i] = w @ r + hedge * d.spy[i]
            x[i] -= -w[w < 0].sum() * BORROW / 252
            w = w * (1 + r)
        return self.spread(x)

    def line(self, k, times=1, late=False):
        q = (k, times, late)
        if q not in self.kept:
            self.kept[q] = self.run(self.picks(k), times, late)
        return self.kept[q]

    def fake(self, rng, k):
        """The same number of companies, drawn by chance from the same list on the same days."""
        return self.run(self.picks(k, rng))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stocks", default="/tmp/stocks.npz", type=Path)
    ap.add_argument("--names", default="/tmp/news/panel/names.pkl", type=Path)
    ap.add_argument("--reports", default="/tmp/f13", type=Path)
    ap.add_argument("--spy", default="/tmp/s1/sealed/SPY.npz", type=Path)
    ap.add_argument("--bot", default="/tmp/s1/bot_1.npz", type=Path)
    for f in ("test", "search", "check"):
        ap.add_argument(f"--{f}", action="store_true")
    ap.add_argument("--luck", nargs=2, type=int)
    a = ap.parse_args()
    if a.test:
        d, e = Data(a, "2020-12-31"), Data(a, "2019-06-28")
        print("lists", [str(d.t[i].date()) for i in d.when][:6], "... companies with a report:", [int(np.isfinite(d.score("joined", k)).sum()) for k in range(len(d.when))])
        for n, s in PLAYERS.items():
            for q in s:
                x, y = Book(d, "2016-08-23", "2019-06-20").line((n, q)), Book(e, "2016-08-23", "2019-06-20").line((n, q))
                assert np.allclose(x, y), n                            # hiding the future changes nothing
        k = 10
        for n in PLAYERS:
            s = pd.Series(d.score(n, k), np.load(a.stocks)["ticker"]).dropna().sort_values()
            print(n, str(d.t[d.when[k]].date()), "lowest", s.head(4).round(3).to_dict(), "highest", s.tail(4).round(3).to_dict())
        print("future hidden: same")
    if a.search or a.luck:
        d = Data(a, OLD[1][1])
        B = [Book(d, *s) for s in OLD]
        if a.search:
            T.search(B, PLAYERS, FOUND, judge=T.judge_together)
        else:
            T.luck(B, PLAYERS, a.luck, judge=T.judge_together)
    if a.check:
        T.check(Book(Data(a, CHECK[1]), *CHECK), PLAYERS, FOUND, CHECKED, a.bot)


if __name__ == "__main__":
    main()
