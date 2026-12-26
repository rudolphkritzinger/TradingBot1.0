"""Search round 39: do markets repeat what they did in the same weeks of earlier years? Plan: results/plans/2026-12-26_Search_Round39_plan.md

Plain English: harvests, heating, holidays and tax dates come back every year. If a market usually rises in these weeks, we own it now; if it usually falls, we sell it.
Prices, sizes and the six groups come from round 28, judging from round 14, with the bar of round 21, the late line of round 30 and the owning-everything line of round 31.

Usage:  python backtests/season_round39.py --futures <pysystemtrade>/data/futures --bot /tmp/s1/bot_1.npz --test | --search | --luck 0 40 | --check
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

import futures_round14 as G

base, plain = G.judge, G.lines
import paid_round28 as P  # noqa: E402

NAMES, GROUPS = P.NAMES, P.GROUPS
G.PLAN = "results/plans/2026-12-26_Search_Round39_plan.md"
G.FOUND, G.CHECKED = G.RESULTS / "2026-12-26_Search_Round39_practice.json", G.RESULTS / "2026-12-26_Search_Round39_check.json"
G.OLD, G.NEW, G.OPENED = ("1990-01-01", "2014-12-31"), ("2015-01-01", "2024-03-28"), "2026-12-26"
G.PLAYERS = dict(repeat=("own what usually rises in the coming four weeks, sell what usually falls, past n years", NAMES, (10, 5, 20)), against=("the same, but only compared with the other markets of its group", NAMES, (10, 5, 20)),
                 agree=("the same with 10 years, only if the trend of the past n days agrees", NAMES, (120, 60, 250)), winter=("shares, metals and energy for six months from month n, bonds in the other six", NAMES, (11, 10, 12)))
FOUR_WEEKS, YEAR = 21, 261                                # trading days
LATE, LEAD, NOW = (.5, .35), .2, {}


class Seasons(P.Paid):
    def __init__(self, *a):
        super().__init__(*a)
        self.z = (self.r[NAMES] / self.v.shift()).clip(-8, 8).where(self.on)      # each day's move in usual days
        NOW["S"] = self

    def usual(self, k):
        """How the coming four weeks went in each of the past k years, against that market's average for the whole of those years. In usual errors: 2 is rarely luck."""
        ahead = self.z.fillna(0).rolling(FOUR_WEEKS).sum().shift(-(FOUR_WEEKS + 1))      # the four weeks we would hold: they start two days after the decision
        known = self.z.notna().rolling(FOUR_WEEKS).sum().shift(-(FOUR_WEEKS + 1)) >= 15
        ahead = ahead.where(known)
        past = [ahead.shift(YEAR * j) for j in range(1, k + 1)]        # a year ago and longer, so all of it lies behind us
        n = sum(p.notna().astype(float) for p in past)
        mean = sum(p.fillna(0) for p in past) / n.where(n >= max(4, k // 2))
        always = self.z.rolling(YEAR * k, min_periods=YEAR * max(4, k // 2)).mean() * FOUR_WEEKS
        return (mean - always) / FOUR_WEEKS ** .5 * n ** .5

    def wanted(self, player, n):
        if player == "all":
            return super().wanted("all", n)
        if player == "winter":
            six = (pd.Series(self.days, self.days) + pd.offsets.BDay(2)).dt.month.sub(n).mod(12) < 6
            w = pd.DataFrame(0.0, self.days, NAMES)
            for g, ms in GROUPS.items():
                w[ms] = np.repeat((six if g in ("shares", "metals", "energy") else ~six if g == "bonds" else six & False).to_numpy(float)[:, None], len(ms), 1)
            return w
        s = self.usual(10 if player == "agree" else n)
        if player == "against":
            s = pd.concat([s[ms].where(self.on[ms]).sub(s[ms].where(self.on[ms]).mean(axis=1), axis=0) for ms in GROUPS.values()], axis=1)[NAMES]
        w = (s / 2).clip(-1, 1)
        if player == "agree":
            t = self.z.rolling(n, min_periods=int(n * .8)).sum()
            w = w.where(np.sign(w) == np.sign(t), 0).where(t.notna())
        return w

    def line(self, player, n, times=1, late=0):
        h = self.held(player, n).shift(late).fillna(0)
        trade = h.diff().abs().fillna(0) + 2 * self.roll[NAMES] * h.abs()
        x = (h * self.r[NAMES].fillna(0)).sum(axis=1) - (trade * self.cost[NAMES].fillna(0)).sum(axis=1) * times
        return x.iloc[self.lo:], float(trade.iloc[self.lo:].sum(axis=1).mean() * G.YEAR)

    def team(self, t, late=0):
        main = [(p, G.PLAYERS[p][2][0]) for p in t]
        return G.pay(G.team({k: self.line(*k, 1, late)[0] for k in main}, main))


G.Markets = Seasons


def judge(L, L2, sp):
    """Round 14's judge, plus: still fine one day late, and clearly better than owning all markets the same way."""
    earns, rows, _ = base(L, L2, sp)
    locked, real = [], L2[next(iter(L2))] is NOW.get("L2")
    everything = G.pay(NOW["S"].line("all", 120)[0]) if real else 0
    for r in [r for r in rows if r["star"]] + [r for r in rows if r["partner"] and not r["star"]]:
        if len(locked) == 3 or any(len(set(r["team"]) ^ set(q["team"])) < 2 for q in locked):
            continue
        if real:                                                       # fakes skip these lines, so the luck count is on the strict side
            r["late"], r["all"] = NOW["S"].team(r["team"], 1), everything
            if r["late"] < LATE[0] or r["pay"] < everything + LEAD:
                continue
        locked.append(r)
    return earns, rows, locked


def lines(M):
    out = plain(M)
    NOW["L2"] = out[1][next(iter(out[1]))]
    return out


def extra(M, t):
    late, everything = M.team(t, 1), G.pay(M.line("all", 120)[0])
    return dict(late=late, all=everything), dict(late=late >= LATE[1], beats_all=M.team(t) > everything)


G.judge, G.lines, G.EXTRA = judge, lines, extra

if __name__ == "__main__":
    if "--test" in sys.argv:                                          # hides the future and works out the costs; shows no results
        folder = Path(sys.argv[sys.argv.index("--futures") + 1])
        S, H = Seasons(folder, G.OLD), Seasons(folder, G.OLD, "2005-06-30")
        for p in G.PLAYERS:
            n = G.PLAYERS[p][2][0]
            (x, turn), y, h = S.line(p, n), H.line(p, n)[0], S.held(p, n).iloc[S.lo:]
            paid = 100 * G.YEAR * (S.line(p, n, 0)[0] - x).mean()
            print(p, "hiding the future changes the past by at most %.1e" % float((x.reindex(y.index) - y).abs().max()), "; markets %.1f, dollars held %.2f" % ((h != 0).sum(axis=1).mean(), h.abs().sum(axis=1).mean()), "; largest day %.3f" % x.abs().max(),
                  "; usual swing a year %.1f%%, costs a year %.2f%%, traded %.0fx" % (100 * x.std() * G.YEAR ** .5, paid, turn))
        u = S.usual(10)
        print("markets with a known season, by year:", (u.notna() & S.on).sum(axis=1).groupby(S.days.year).median().astype(int).loc[1990::4].to_dict())
        print("usual size of the season score:", u.loc["1990":].stack().std().round(2))
        i, m = S.days.get_loc("2010-05-05"), "CORN"                   # by hand: one score, with plain loops
        z = S.z[m].fillna(0).to_numpy()
        parts = [z[i - 261 * j + 2:i - 261 * j + 23].sum() for j in range(1, 11)]
        print("by hand %.4f, program %.4f" % ((np.mean(parts) - S.z[m].iloc[i - 2609:i + 1].mean() * 21) / 21 ** .5 * 10 ** .5, u[m].iloc[i]))
    else:
        G.main()
