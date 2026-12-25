"""Search round 20: special moments in a company's life. Plan: results/plans/2026-12-25_Search_Round20_plan.md

Plain English: own companies that are being taken over, own companies that split their shares, and bet against new listings and companies that had to glue shares together. Engine, costs
and stops come from round 18, judging from round 12.

Usage:  data first: news_data.py and company_data.py
        python backtests/moments_round20.py --panel /tmp/news/panel --long /tmp/long --data /tmp/s1 --coins /tmp/coins --exness /mnt/project-files --test | --search | --luck 0 40 | --check
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

import news_round18 as N

C, F = N.C, N.F
C.PLAN = "results/plans/2026-12-25_Search_Round20_plan.md"
C.FOUND, C.CHECKED = C.RESULTS / "2026-12-25_Search_Round20_practice.json", C.RESULTS / "2026-12-25_Search_Round20_check.json"
C.PLAYERS = dict(deal=("own companies that are being taken over", [(.15,), (.10,), (.25,)]), split=("own companies after a share split", [(120,), (60,), (250,)]), glue=("bet against companies after a reverse split", [(120,), (60,), (250,)]),
                 alone=("own companies that are being taken over, without index funds", [(.15,), (.10,), (.25,)]), new=("bet against new listings", [(250,), (125,), (375,)]), lock=("bet against new listings when insiders may first sell", [(10,), (5,), (20,)]))
SLOT, CALM, WILD, LAST = .05, .015, .01, 250                          # most money per company; largest daily move while a takeover waits; least usual daily move of a real new company; most sessions in a takeover


class Moments(N.News):
    bare = {"alone"}
    short, borrow = {"glue", "new", "lock"}, dict(glue=.15, new=.10, lock=.10)

    def __init__(self, a, span, hide=None):
        super().__init__(a, span, hide)
        d = self.days
        g = pd.read_pickle(a.panel / "agreements.pkl")
        self.papers = {c: x.day.to_numpy() for c, x in g[g.day <= d[-1]].sort_values("day").groupby("company")}
        m = pd.read_pickle(a.panel / "moments.pkl")
        self.moments = m[(m.day <= d[-1]) & m.company.isin(self.col)]
        first = pd.read_pickle(a.panel / "life.pkl")["first"]
        self.first = first[(first > "2016-01-20") & (first <= d[-1])]
        self.usual = self.r.rolling(40, min_periods=30).std().to_numpy()

    def target(self, player, how):
        n, on, live = len(self.days), np.zeros(self.C.shape, bool), self.live.to_numpy()
        if player in ("deal", "alone"):
            R = self.r.to_numpy() - self.funds.SPY.to_numpy()[:, None]
            with np.errstate(invalid="ignore"):
                calm = np.abs(self.r.to_numpy()) <= CALM
                hit = R >= how[0]
            hit[:-3] &= calm[1:-2] & calm[2:-1] & calm[3:]
            hit[-3:] = False
            for i, k in zip(*np.nonzero(hit)):
                t, day = self.papers.get(self.C.columns[k]), self.days[i].to_datetime64()
                if t is None or not live[i + 3, k]:
                    continue
                j = np.searchsorted(t, day - np.timedelta64(1, "D"))
                if j < len(t) and t[j] <= self.days[i + 3].to_datetime64():             # the filing was public before we act
                    on[i + 3:i + 3 + LAST, k] = True
        elif player in ("split", "glue"):
            for c, day, times in self.moments[self.moments.kind == dict(split="forward_split", glue="reverse_split")[player]][["company", "day", "times"]].itertuples(index=False):
                i, k = self.days.searchsorted(day), self.col[c]
                if i < n and live[i, k] and ((times >= 1.5) if player == "split" else (times < 1)):
                    on[i:i + how[0], k] = True
        else:
            for c, day in self.first.items():
                i, k = self.days.searchsorted(day), self.col[c]
                if player == "new":
                    s, z = i + 45, i + how[0]
                else:
                    free = day + pd.Timedelta(days=180)
                    e = self.days.searchsorted(free)
                    if free > self.days[-1]:                          # beyond our prices: count ordinary weekdays
                        e = n + int(np.busday_count((self.days[-1] + pd.Timedelta(days=1)).date(), free.date()))
                    s, z = e - how[0] - 1, e + 5 - 1
                if s < n and live[s, k] and self.usual[s, k] >= WILD:
                    on[s:z, k] = True
        on &= self.C.notna().to_numpy()                               # a company that stopped trading frees its place
        return on / np.maximum(on.sum(axis=1, keepdims=True), 1 / SLOT) * (-1 if player in self.short else 1)


C.Coins = N.News = Moments


def test(a):
    """Hides the future and checks the past does not change. Shows no results."""
    S, G = Moments(a, C.OLD), Moments(a, C.OLD, "2019-06-28")
    for p, (_, sets) in C.PLAYERS.items():
        (x, f), (y, _) = S.line(p, sets[0]), G.line(p, sets[0])
        m = len(y) - 6
        assert np.allclose(x.iloc[:m], y.iloc[:m], atol=1e-7), f"{p} changes when the future is hidden"
        w = np.abs(S.target(p, sets[0]))
        assert w.max() <= SLOT + 1e-9 and w.sum(axis=1).max() <= 1 + 1e-9
        print(p, "money in use: %.2f on average" % w.sum(axis=1)[S.lo:].mean(), {k: round(v, 2) for k, v in f.items()})
    w = S.target("deal", (.15,)) > 0
    k = np.flatnonzero(w.any(axis=0))
    gone = [S.C.iloc[:, j].last_valid_index() for j in k]
    print("takeovers found:", len(k), "; stopped trading before the end of 2020: %.0f%%" % (100 * np.mean([g < pd.Timestamp("2020-12-20") for g in gone])))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    for k in ("panel", "long", "data", "coins", "exness"):
        ap.add_argument(f"--{k}", type=Path, required=True)
    for k in ("test", "search", "check"):
        ap.add_argument(f"--{k}", action="store_true")
    ap.add_argument("--luck", type=int, nargs=2)
    a = ap.parse_args()
    if a.test:
        test(a)
    if a.search:
        C.search(a)
    if a.luck:
        F.Trends = Moments
        F.luck(a, range(*a.luck))
    if a.check:
        C.check(a)
