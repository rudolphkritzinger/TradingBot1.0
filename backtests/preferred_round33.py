"""Search round 33: US preferred shares and small listed bonds that sell too cheaply next to ones like them. Plan: results/plans/2026-12-26_Search_Round33_plan.md

Plain English: a preferred share pays a fixed dividend, like a bond that trades at about $25. One company often has several that are nearly the same. Small savers own most of them,
so one can fall for no reason while its twin does not. We buy the one that fell and bet against index funds for the rest.
The engine is round 31's (closed_round31.py), with its judge, its late line and its line on beating "own everything". New here: twins, and a second old stretch that must earn too.

Usage:  python backtests/preferred_data.py --zip /tmp/long/funds.zip --out /tmp/pref
        python backtests/preferred_round33.py --futures /tmp/pref --bot /tmp/s1/bot_1.npz --test | --search | --luck 0 40 | --check
        add --refined for the one refining round
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

REFINED = "--refined" in sys.argv                                      # taken out before round 31's engine reads it
sys.argv = [x for x in sys.argv if x != "--refined"]

import closed_round31 as C  # noqa: E402
import futures_round14 as G  # noqa: E402

HEDGE = C.HEDGE = "SPY TLT LQD HYG PFF".split()
G.PLAN = "results/plans/2026-12-26_Search_Round33_plan.md"
G.FOUND, G.CHECKED = G.RESULTS / "2026-12-26_Search_Round33_practice.json", G.RESULTS / "2026-12-26_Search_Round33_check.json"
G.OLD, G.NEW, G.OPENED = ("2017-01-01", "2020-12-31"), ("2021-01-01", "2025-12-31"), "2026-12-26"
SECOND, EARLIER = ("2012-01-01", "2016-12-31"), .3                      # the second old stretch, and the gain for the risk it must show
G.PLAYERS = dict(twin=("fell behind the other papers of the same company in the past weeks", HEDGE, (21, 10, 42)), rebound=("fell behind its ten nearest neighbours in the past weeks", HEDGE, (21, 10, 42)),
                 cheap=("fell behind its neighbours over the past year or so", HEDGE, (250, 125, 375)), january=("the year's losers, sold for tax in December", HEDGE, (10, 5, 15)))
if REFINED:                                            # the one refining round, plan part 2
    G.PLAYERS = dict(steady=("fell behind its neighbours over 10, 21 and 42 days together, calm papers get more money", HEDGE, (20, 10, 33)))
    G.PLAN = "results/plans/2026-12-26_Search_Round33b_plan.md"
    G.FOUND, G.CHECKED = (f.with_name(f.name.replace("Round33", "Round33b")) for f in (G.FOUND, G.CHECKED))
UNTIL = .7                                                             # sold once it is among the best 30%, which saves trades
C.COST, C.LEAST = .0015, 1e5                                           # per dollar traded; dollars traded a day


class Papers(C.Boxes):
    def __init__(self, folder, span, hide=None):
        end = pd.Timestamp(hide or span[1])
        kind = "old" if span == SECOND else "new"
        c, m = (pd.read_pickle(folder / f"{kind}_{k}.pkl").sort_index()[:end] for k in ("close", "money"))
        c = c[c.SPY.notna()]
        self.days, m = pd.DatetimeIndex(c.index), m.reindex(c.index)
        papers = [s for s in c if s not in HEDGE + ["BIL"]]
        # quiet days without a trade: the last price stays, for at most a week. The move then falls on the day it trades again
        r = c.ffill(limit=5).pct_change(fill_method=None)
        self.idx, self.f, self.rf = r[HEDGE].fillna(0), r[papers].clip(-.6, 1.5), r.BIL.fillna(0)
        self.r = pd.DataFrame({"SP500": self.idx.SPY - self.rf})
        self.lo = int(self.days.searchsorted(pd.Timestamp(span[0])))
        self.live = c[papers].notna() & (c[papers].notna().rolling(250, min_periods=1).sum() >= 200) & (m[papers].fillna(0).rolling(60, min_periods=20).median() >= C.LEAST)
        self.month = pd.Series(self.days.month, self.days).diff() != 0
        who = pd.read_csv(folder / "names.csv", index_col=0).issuer.reindex(papers).to_numpy()
        self.same = (who[:, None] == who[None, :]) & ~np.eye(len(papers), dtype=bool)
        self.beta, self.gap = self.prepare()
        C.NOW["S"] = self

    def kept(self, s, when):
        return super().kept(s, when, UNTIL)

    def steady(self, share):
        """Three windows averaged, and money by calmness: a paper that swings twice as much gets half the money. At most 5% in one."""
        sd = self.gap.rolling(250, min_periods=150).std()
        g = sum(self.gap.rolling(n, min_periods=int(n * .8)).sum() / sd / n ** .5 for n in (10, 21, 42))
        q, calm = g.where(self.live).rank(axis=1, pct=True).to_numpy(), (1 / sd.clip(lower=.002)).fillna(0).to_numpy()
        out, own, last = np.full(q.shape, np.nan), np.zeros(q.shape[1], bool), np.zeros(q.shape[1])
        for i in np.flatnonzero(np.r_[np.diff(self.days.isocalendar().week.to_numpy()) != 0, False]):
            own = (q[i] <= share) | (own & (q[i] <= UNTIL))
            w = own * calm[i]
            out[i] = np.minimum(w / max(w.sum(), 1e-9), C.SLOT)
            last = out[i] = np.where((out[i] > 0) & (last > 0) & (np.abs(out[i] - last) < .2 * out[i]), last, out[i])      # sizes are left alone until a fifth off
        return pd.DataFrame(out, self.days, self.gap.columns).ffill()

    def wanted(self, player, n):
        if player == "steady":
            return self.steady(n / 100)
        if player != "twin":
            return super().wanted(player, n)
        day, live = self.f.fillna(0).to_numpy(), self.live.to_numpy().astype(float)
        others = live @ self.same                                      # how many papers of the same company can be bought that day
        gap = pd.DataFrame(np.where(others > 0, day - (day * live) @ self.same / np.maximum(others, 1), np.nan), self.days, self.f.columns)
        g = gap.rolling(n, min_periods=int(n * .8)).sum() / gap.rolling(250, min_periods=150).std()
        week = np.r_[self.days.isocalendar().week.to_numpy()[1:] != self.days.isocalendar().week.to_numpy()[:-1], False]
        return self.kept(g, week)


G.Markets, base = Papers, C.base


def judge(L, L2, sp):
    """Round 31's judge, and each locked team must also have earned in the second old stretch, 2012 to 2016."""
    earns, rows, locked = C.judge(L, L2, sp)
    if locked and L2[next(iter(L2))] is C.NOW.get("L2"):
        now = C.NOW["S"]
        early = Papers(FOLDER, SECOND)
        for r in locked:
            r["earlier"] = early.team(r["team"])
        C.NOW["S"], locked = now, [r for r in locked if r["earlier"] >= EARLIER]
    return earns, rows, locked


G.judge = judge
FOLDER = Path(sys.argv[sys.argv.index("--futures") + 1]) if "--futures" in sys.argv else None

if __name__ == "__main__":
    if "--test" in sys.argv:                                           # hides the future and works out the costs; shows no results
        S, H = Papers(FOLDER, G.OLD), Papers(FOLDER, G.OLD, "2019-06-13")
        for p in [*G.PLAYERS, "all"]:
            n = G.PLAYERS[p][2][0] if p in G.PLAYERS else 0
            (x, turn), y, w = S.line(p, n), H.line(p, n)[0], S.wanted(p, n).iloc[S.lo:].fillna(0)
            paid = 100 * G.YEAR * (S.line(p, n, 0)[0] - x).mean()
            print(p, "hiding the future changes the past by at most %.1e" % float((x.reindex(y.index) - y).abs().max()), "; days in %.0f%%, papers held then %.0f" % (100 * (w.sum(axis=1) > 0).mean(), (w > 0).sum(axis=1)[w.sum(axis=1) > 0].mean()),
                  "; largest day %.3f" % x.abs().max(), "; usual swing a year %.1f%%, costs a year %.2f%%, traded %.1fx" % (100 * x.std() * G.YEAR ** .5, paid, turn))
        for M in (S, Papers(FOLDER, SECOND)):
            print("papers that can be bought, by year:", M.live.sum(axis=1).groupby(M.days.year).median().to_dict(), "; with a twin:", (M.live & (M.live.to_numpy().astype(float) @ M.same > 0)).sum(axis=1).groupby(M.days.year).median().to_dict())
    else:
        G.main()
