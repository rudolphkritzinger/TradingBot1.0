"""Search round 37: bet against funds with built-in leverage, both sides of a pair at once. Plan: results/plans/2026-12-26_Search_Round37_plan.md

Plain English: a 3x fund has to buy after every rise and sell after every fall, each day anew. In a market that goes up and down without getting anywhere, it bleeds. We borrow and
sell both the up fund and the down fund of the same index. Their moves cancel, and what they bleed is ours. A long one-way market hurts, and borrowing these funds isn't free.
Judging comes from round 14, with the bar of round 21, the late line of round 30 and the picking line of round 31.

Usage:  python backtests/leverage_data.py --zip /tmp/long/funds.zip --out /tmp/lev
        python backtests/leverage_round37.py --futures /tmp/lev --bot /tmp/s1/bot_1.npz --test | --search | --luck 0 40 | --check
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

import closed_round31 as C
import futures_round14 as G

G.PLAN = "results/plans/2026-12-26_Search_Round37_plan.md"
G.FOUND, G.CHECKED = G.RESULTS / "2026-12-26_Search_Round37_practice.json", G.RESULTS / "2026-12-26_Search_Round37_check.json"
G.OLD, G.NEW, G.OPENED = ("2009-07-01", "2016-12-31"), ("2017-01-01", "2025-12-31"), "2026-12-26"
G.PLAYERS = dict(both=("both sides of every pair, made equal again every n days", ["SPY"], (5, 1, 21)), wild=("only the third of the pairs that swings most", ["SPY"], (60, 20, 120)),
                 aimless=("only the half that went up and down without getting anywhere", ["SPY"], (20, 10, 60)), leaky=("only the third whose two sides together lost most over the past year", ["SPY"], (250, 125, 375)))
G.TOP = 1.0                                                            # brokers ask about 90% of the value as security for a borrowed 3x fund, so no sizing up
COST, BORROW, LEAST, MOST = .0005, .05 / 252, 1e6, .10                 # per dollar traded; a day's fee for borrowing; dollars traded a day in each fund; most money in one pair


class Pairs(C.Boxes):
    def __init__(self, folder, span, hide=None):
        end = pd.Timestamp(hide or span[1])
        kind = "old" if span == G.OLD else "new"
        c, m = (pd.read_pickle(folder / f"{kind}_{k}.pkl").sort_index()[:end] for k in ("close", "money"))
        c = c[c.SPY.notna()]
        self.days, m = pd.DatetimeIndex(c.index), m.reindex(c.index)
        P = [p for p in pd.read_csv(folder / "pairs.csv").itertuples(index=False) if p.up in c and p.down in c]
        r = c.pct_change(fill_method=None)
        self.up, self.down = (r[[p[k] for p in P]].set_axis([p.up for p in P], axis=1) for k in (0, 1))
        odd = ((self.up + self.down).abs() > 1.5).cumsum() > 0          # a share split that the prices missed: out from that day on
        far = lambda k: m[[p[k] for p in P]].fillna(0).rolling(60, min_periods=40).median().set_axis(self.up.columns, axis=1) >= LEAST  # noqa: E731
        self.live = self.up.notna() & self.down.notna() & far(0) & far(1) & ~odd
        self.up, self.down = (x.fillna(0).where(~odd, 0) for x in (self.up, self.down))
        self.rf = r.BIL.fillna(0)
        self.r = pd.DataFrame({"SP500": r.SPY.fillna(0) - self.rf})
        self.lo = int(self.days.searchsorted(pd.Timestamp(span[0])))
        C.NOW["S"] = self

    def wanted(self, player, n):
        """Dollars sold short per pair, both sides together, as a share of the money. Wild pairs get fewer dollars, so that each carries about the same risk."""
        swing = self.up.rolling(60, min_periods=40).std()
        ok = self.live & (swing > 0)
        if player == "wild":
            ok &= self.up.rolling(n, min_periods=int(n * .7)).std().where(self.live).rank(axis=1, pct=True) > 2 / 3
        elif player == "aimless":
            ok &= (self.up.rolling(n).sum().abs() / self.up.abs().rolling(n).sum()).where(self.live).rank(axis=1, pct=True) <= .5
        elif player == "leaky":
            ok &= (self.up + self.down).rolling(n, min_periods=int(n * .7)).sum().where(self.live).rank(axis=1, pct=True) <= 1 / 3
        w = (1 / swing).where(ok).fillna(0)
        return w.div(w.sum(axis=1).replace(0, 1), axis=0).clip(upper=MOST)

    def line(self, player, n, times=1, wait=2):
        every = n if player == "both" else 5
        w = self.wanted(player, n).shift(wait - 1).fillna(0).to_numpy()    # decided at one close, traded at the next (wait 2)
        u, d, rf = self.up.to_numpy(), self.down.to_numpy(), self.rf.to_numpy()
        a, b, x, t = np.zeros(u.shape[1]), np.zeros(u.shape[1]), np.zeros(len(u)), np.zeros(len(u))
        for i in range(len(u)):
            x[i] = -(a * (u[i] - rf[i]) + b * (d[i] - rf[i])).sum() - (a + b).sum() * BORROW * times
            a, b = a * (1 + u[i]), b * (1 + d[i])
            if (i - self.lo) % every == 0:                             # made equal again at the close
                t[i] = np.abs(a - w[i] / 2).sum() + np.abs(b - w[i] / 2).sum()
                x[i] -= t[i] * COST * times
                a, b = w[i] / 2, w[i] / 2
        return pd.Series(x, self.days).iloc[self.lo:], float(t[self.lo:].mean() * G.YEAR)


G.Markets, base = Pairs, C.base


def judge(L, L2, sp):
    """Round 14's judge, plus: still fine one day late, and for teams that pick pairs, clearly better than taking all pairs."""
    earns, rows, _ = base(L, L2, sp)
    locked, real, everything = [], L2[next(iter(L2))] is C.NOW.get("L2"), G.pay(C.NOW["S"].line("both", 5)[0])
    for r in [r for r in rows if r["star"]] + [r for r in rows if r["partner"] and not r["star"]]:
        if len(locked) == 3 or any(len(set(r["team"]) ^ set(q["team"])) < 2 for q in locked):
            continue
        if real:
            r["late"], r["all"] = C.NOW["S"].team(r["team"], 3), everything
            if r["late"] < C.LATE[0] or ("both" not in r["team"] and r["pay"] < everything + C.AHEAD):
                continue
        locked.append(r)
    return earns, rows, locked


def extra(M, t):
    late, everything = M.team(t, 3), G.pay(M.line("both", 5)[0])
    return dict(late=late, all=everything), dict(late=late >= C.LATE[1], beats_all="both" in t or M.team(t) > everything)


G.judge, G.EXTRA = judge, extra

if __name__ == "__main__":
    if "--test" in sys.argv:                                           # hides the future and works out the costs; shows no results
        folder = Path(sys.argv[sys.argv.index("--futures") + 1])
        S, H = Pairs(folder, G.OLD), Pairs(folder, G.OLD, "2013-06-13")
        for p in G.PLAYERS:
            n = G.PLAYERS[p][2][0]
            (x, turn), y, w = S.line(p, n), H.line(p, n)[0], S.wanted(p, n).iloc[S.lo:]
            paid = 100 * G.YEAR * (S.line(p, n, 0)[0] - x).mean()
            print(p, "hiding the future changes the past by at most %.1e" % float((x.reindex(y.index) - y).abs().max()), "; pairs held %.0f, dollars short %.2f" % ((w > 0).sum(axis=1).mean(), w.sum(axis=1).mean()),
                  "; largest day %.3f" % x.abs().max(), "; usual swing a year %.1f%%, costs a year %.2f%%, traded %.1fx" % (100 * x.std() * G.YEAR ** .5, paid, turn))
        print("pairs that can be used, by year:", S.live.sum(axis=1).groupby(S.days.year).median().to_dict())
    else:
        G.main()
