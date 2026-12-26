"""Search round 31: closed-end funds that sell too cheaply next to funds like them. Plan: results/plans/2026-12-26_Search_Round31_plan.md

Plain English: a closed-end fund is a box of shares or bonds that itself trades on the exchange. Mostly small savers own them, and in a hurry they sell the box for less than what is
inside. We buy the boxes that fell without their neighbours and bet against index funds for the rest, so that the market's own direction matters little.
Judging comes from round 14, with the bar of round 21, the late line of round 30, and one more: beat owning all of these funds.

Usage:  python backtests/closed_data.py --zip /tmp/long/funds.zip --out /tmp/cef
        python backtests/closed_round31.py --futures /tmp/cef --bot /tmp/s1/bot_1.npz --test | --search | --luck 0 40 | --check
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

import futures_round14 as G

HEDGE = "SPY TLT LQD HYG MUB EEM XLE".split()
G.PLAN = "results/plans/2026-12-26_Search_Round31_plan.md"
G.FOUND, G.CHECKED = G.RESULTS / "2026-12-26_Search_Round31_practice.json", G.RESULTS / "2026-12-26_Search_Round31_check.json"
G.OLD, G.NEW, G.OPENED = ("2006-07-01", "2016-12-31"), ("2017-01-01", "2025-12-31"), "2026-12-26"
G.PLAYERS = dict(rebound=("fell behind its neighbours in the past weeks", HEDGE, (21, 10, 42)), cheap=("fell behind its neighbours over the past year or so", HEDGE, (250, 125, 375)),
                 january=("the year's losers, sold for tax in December", HEDGE, (10, 5, 15)), panic=("own them all after savers fled", HEDGE, (60, 30, 120)))
if "--refined" in sys.argv:                                            # the one refining round, plan part 2
    G.PLAYERS = dict(taxloss=("only real losers of the year, bought in three parts in December", HEDGE, (20, 10, 33)))
    G.FOUND, G.CHECKED = (f.with_name(f.name.replace("Round31", "Round31b")) for f in (G.FOUND, G.CHECKED))
    sys.argv.remove("--refined")
G.TOP = 3.0
G.STAR, G.PARTNER, G.CHECK = .7, (1.0, .7, .8), (.7, .5)
COST, COST_INDEX, BORROW = .0010, .0002, .005 / 252                    # per dollar traded: funds, index funds; a day's fee for selling index funds short
LEAST, SLOT, NEAR = 3e5, .05, 10                                       # dollars traded a day; most money in one fund; neighbours
LATE, AHEAD = (.5, .35), .2                                            # gain for the risk one day late: search, check; lead over owning all funds
NOW = {}


class Boxes(G.Markets):
    def __init__(self, folder, span, hide=None):
        end = pd.Timestamp(hide or span[1])
        kind = "old" if span == G.OLD else "new"
        c, m = (pd.read_pickle(folder / f"{kind}_{k}.pkl").sort_index()[:end] for k in ("close", "money"))
        self.days = pd.DatetimeIndex(c.index[c.SPY.notna()])           # trading days only
        c, m = c.reindex(self.days), m.reindex(self.days)
        funds = [s for s in c if s not in HEDGE + ["IEF", "BIL"] and not (s == "BTX" and kind == "old")]      # BTX was another company until 2014
        r = c.pct_change(fill_method=None)
        self.idx, self.f = r[HEDGE].fillna(0), r[funds].clip(-.6, 1.5)
        rf = r.BIL if "BIL" in r else pd.Series(0.0, self.days)
        self.rf = rf.fillna(pd.Series(np.where(self.days < "2007-06-01", .048 / 252, 0), self.days))       # BIL starts in May 2007; bills paid about 4.8% before
        self.r = pd.DataFrame({"SP500": self.idx.SPY - self.rf})       # holding, above cash, for the judge
        self.lo = int(self.days.searchsorted(pd.Timestamp(span[0])))
        age = c[funds].notna().rolling(250, min_periods=1).sum()
        self.live = c[funds].notna() & (age >= 200) & (m[funds].rolling(60, min_periods=20).median() >= LEAST)
        self.month = pd.Series(self.days.month, self.days).diff() != 0
        self.beta, self.gap = self.prepare()
        NOW["S"] = self

    def prepare(self):
        """Once a month, from the past 250 days of 5-day returns: how each fund moves with the index funds, and its ten nearest neighbours. Gives the betas and each day's move against the neighbours."""
        F, X = self.f.fillna(0).rolling(5).sum().fillna(0).to_numpy(), self.idx.rolling(5).sum().fillna(0).to_numpy()
        day, live = self.f.fillna(0).to_numpy(), self.live.to_numpy()
        n, k = F.shape
        beta, gap = np.zeros((n, k, len(HEDGE)), np.float32), np.full((n, k), np.nan)
        b, W = np.zeros((k, len(HEDGE))), None
        for i in range(250, n):
            if W is None or self.month.iloc[i]:
                x, y = X[i - 250:i], F[i - 250:i]
                x, y = x - x.mean(0), y - y.mean(0)
                V = x.T @ x
                b = np.linalg.solve(V + np.diag(.05 * np.diag(V) + 1e-9), x.T @ y).T
                s = y.std(0)
                q = (y.T @ y) / 250 / np.maximum(np.outer(s, s), 1e-12)
                q[:, ~live[i - 1]] = -9
                np.fill_diagonal(q, -9)
                top = np.argsort(-q, axis=1)[:, :NEAR]
                W = np.zeros((k, k))
                np.put_along_axis(W, top, 1 / NEAR, axis=1)
            beta[i], gap[i] = b, day[i] - day[i] @ W.T
        return beta, pd.DataFrame(gap, self.days, self.f.columns)

    def lowest(self, s, share=.2, below=np.inf):
        """Equal money in the lowest fifth, and only in funds below `below`. With fewer than 20 left, part of the money stays idle."""
        s = s.where(self.live)
        k = (s.notna().sum(axis=1) * share).round()
        w = (s.rank(axis=1, method="first").le(k, axis=0) & (s < below)).astype(float)
        return w.div(w.sum(axis=1).clip(lower=1 / SLOT), axis=0)

    def kept(self, s, when, until=.5):
        """Bought in the lowest fifth, sold only once it has left the lowest half (`until`): saves about half the trades. Equal money."""
        q = s.where(self.live).rank(axis=1, pct=True).to_numpy()
        out, own = np.full(q.shape, np.nan), np.zeros(q.shape[1], bool)
        for i in np.flatnonzero(when):
            own = (q[i] <= .2) | (own & (q[i] <= until))
            out[i] = own / max(own.sum(), 1 / SLOT)
        return pd.DataFrame(out, self.days, s.columns).ffill()

    def wanted(self, player, n):
        """Share of the money per fund, known at the close."""
        week = pd.Series(np.r_[self.days.isocalendar().week.to_numpy()[1:] != self.days.isocalendar().week.to_numpy()[:-1], False], self.days)     # the last trading day of the week
        everything = self.live.astype(float).div(self.live.sum(axis=1).clip(lower=1 / SLOT), axis=0)
        if player == "all":
            return everything.where(self.month).ffill()
        if player in ("rebound", "cheap"):
            g = self.gap.rolling(n, min_periods=int(n * .8)).sum() / self.gap.rolling(250, min_periods=150).std()
            return self.kept(g, (week if player == "rebound" else self.month).to_numpy())
        if player == "taxloss":
            return sum(self.december(d, n / 100, 0) for d in (5, 10, 15)) / 3
        if player == "january":
            return self.december(n)
        a = self.alone(everything.where(self.month).ffill())
        g = a.rolling(n).sum()
        z = (-g / g.rolling(1000, min_periods=125).std()).clip(0, 2) / 2
        return everything.where(self.month).ffill().mul((z * 4).round() / 4, axis=0).where(week).ffill()

    def december(self, n, share=.2, below=np.inf):
        """The year's losers, bought n weekdays before the end of the year and held until the end of January."""
        year = pd.Series(self.days.year, self.days)
        left = (pd.Series([np.busday_count(d.date(), f"{d.year}-12-31") for d in self.days], self.days) + 1)      # weekdays left, from the calendar
        so_far = np.log1p(self.f.fillna(0)).groupby(year.to_numpy()).cumsum()
        buy = (left <= n) & (left.shift().fillna(999) > n)
        w = self.lowest(so_far, share, below).where(buy)
        w.loc[(self.days.month == 1) & (self.days.day >= 29) | (self.days.month == 2) & (self.days.day <= 5)] = 0.0
        return w.ffill()

    def alone(self, w):
        """What the funds in `w` made each day beyond the index funds that move with them, without costs."""
        h = w.shift(1).fillna(0).to_numpy()
        b = np.einsum("ij,ijk->ik", h, self.beta)
        return pd.Series((h * self.f.fillna(0).to_numpy()).sum(1) - (b * self.idx.to_numpy()).sum(1), self.days)

    def line(self, player, n, times=1, wait=2):
        h = self.wanted(player, n).fillna(0).shift(wait).fillna(0).to_numpy()      # decided at one close, traded at the next, earning from the day after
        b = np.einsum("ij,ijk->ik", h, self.beta)
        month = self.month.to_numpy() | (np.abs(np.diff(h, axis=0, prepend=0)).sum(1) > 0)
        b = pd.DataFrame(b).where(pd.Series(month), np.nan).ffill().fillna(0).to_numpy()     # the hedge is renewed when we trade, and monthly
        rf = self.rf.to_numpy()
        x = (h * (self.f.fillna(0).to_numpy() - rf[:, None])).sum(1) - (b * (self.idx.to_numpy() - rf[:, None])).sum(1) - np.clip(b, 0, None).sum(1) * BORROW
        t, u = np.abs(np.diff(h, axis=0, prepend=0)).sum(1), np.abs(np.diff(b, axis=0, prepend=0)).sum(1)
        x = pd.Series(x - (t * COST + u * COST_INDEX) * times, self.days)
        return x.iloc[self.lo:], float(t[self.lo:].mean() * G.YEAR)

    def team(self, t, wait=2):
        return G.pay(G.team({(p, G.PLAYERS[p][2][0]): self.line(p, G.PLAYERS[p][2][0], 1, wait)[0] for p in t}, [(p, G.PLAYERS[p][2][0]) for p in t]))


G.YEAR = 252
G.Markets, base = Boxes, G.judge


def judge(L, L2, sp):
    """Round 14's judge, plus: still fine one day late, and clearly better than owning every fund the same way."""
    earns, rows, _ = base(L, L2, sp)
    locked, real, everything = [], L2[next(iter(L2))] is NOW.get("L2"), NOW["S"].line("all", 0)[0]
    for r in [r for r in rows if r["star"]] + [r for r in rows if r["partner"] and not r["star"]]:
        if len(locked) == 3 or any(len(set(r["team"]) ^ set(q["team"])) < 2 for q in locked):
            continue
        if real:                                                     # fakes skip these lines, so the luck count is on the strict side
            r["late"], r["all"] = NOW["S"].team(r["team"], 3), G.pay(everything)
            if r["late"] < LATE[0] or r["pay"] < r["all"] + AHEAD:
                continue
        locked.append(r)
    return earns, rows, locked


def lines(M, how=G.lines):
    out = how(M)
    NOW["L2"] = out[1][next(iter(out[1]))]
    return out


def extra(M, t):
    late, everything, now = M.team(t, 3), G.pay(M.line("all", 0)[0]), M.team(t)
    return dict(late=late, all=everything), dict(late=late >= LATE[1], beats_all=now > everything)


G.judge, G.lines, G.EXTRA = judge, lines, extra

if __name__ == "__main__":
    if "--test" in sys.argv:                                          # hides the future and works out the costs; shows no results
        folder = Path(sys.argv[sys.argv.index("--futures") + 1])
        S, H = Boxes(folder, G.OLD), Boxes(folder, G.OLD, "2012-06-13")
        for p in [*G.PLAYERS, "all"]:
            n = G.PLAYERS[p][2][0] if p in G.PLAYERS else 0
            (x, turn), y, w = S.line(p, n), H.line(p, n)[0], S.wanted(p, n).iloc[S.lo:].fillna(0)
            paid = 100 * G.YEAR * (S.line(p, n, 0)[0] - x).mean()
            print(p, "hiding the future changes the past by at most %.1e" % float((x.reindex(y.index) - y).abs().max()), "; days in %.0f%%, funds held then %.0f" % (100 * (w.sum(axis=1) > 0).mean(), (w > 0).sum(axis=1)[w.sum(axis=1) > 0].mean()),
                  "; largest day %.3f" % x.abs().max(), "; usual swing a year %.1f%%, costs a year %.2f%%, traded %.1fx" % (100 * x.std() * G.YEAR ** .5, paid, turn))
        print("funds that can be bought, by year:", S.live.sum(axis=1).groupby(S.days.year).median().to_dict())
        b = S.f.where(S.live).stack()
        print("largest days outside 2008:", b[(b.abs() > .3) & (b.index.get_level_values(0).year != 2008)].round(2).to_dict())
        w = S.december(10).sum(axis=1)["2012-12-01":"2013-02-15"]
        print("January bet:", w.index[w > 0][0].date(), "to", w.index[w > 0][-1].date())
    else:
        G.main()
