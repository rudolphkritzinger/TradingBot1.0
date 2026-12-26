"""Search round 32: own blank-cheque companies for less than the cash they hold. Plan: results/plans/2026-12-26_Search_Round32_plan.md

Plain English: such a company collects about $10 a share, locks it up in government bills, and has a year or two to buy a business. If it finds none, holders get the cash back. So a
share below its cash is like a banknote sold at a discount, with a free lottery ticket stapled to it.
Judging comes from round 14, with the bar of round 21, the late line of round 30 and the picking line of round 31.

Usage:  python backtests/shell_data.py --raw /tmp/spac/raw/raw --out /tmp/spac
        python backtests/shell_round32.py --futures /tmp/spac --bot /tmp/s1/bot_1.npz --test | --search | --luck 0 40 | --check
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

import futures_round14 as G

G.PLAN = "results/plans/2026-12-26_Search_Round32_plan.md"
G.FOUND, G.CHECKED = G.RESULTS / "2026-12-26_Search_Round32_practice.json", G.RESULTS / "2026-12-26_Search_Round32_check.json"
G.OLD, G.NEW, G.OPENED, G.YEAR = ("2017-07-01", "2020-12-31"), ("2021-01-01", "2025-12-31"), "2026-12-26", 252
# floor, old, ticket: the discount needed to buy, in 0.1%; widest: the share of all companies, in %
G.PLAYERS = dict(floor=("below the cash, first year", ["SPY"], (5, 0, 10)), old=("below the cash, second year, when the deadline nears", ["SPY"], (5, 0, 10)),
                 widest=("the widest discounts", ["SPY"], (20, 10, 33)), ticket=("below the cash, but kept until 5% above it, for the lottery ticket", ["SPY"], (5, 0, 10)))
G.TOP = 3.0
G.STAR, G.PARTNER, G.CHECK = .7, (1.0, .7, .8), (.7, .5)
COST, LEAST, SLOT, FIRST = .0010, 1e5, .05, 20                         # per dollar traded; dollars traded a day; most money in one; days of the fingerprint
BROKEN = .85                                                           # hard stop: 15% below its cash
LATE, AHEAD = (.5, .35), .2                                            # gain for the risk one day late: search, check; lead over owning all of them
NOW = {}


class Shells(G.Markets):
    def __init__(self, folder, span, hide=None):
        end = pd.Timestamp(hide or span[1])
        i = pd.read_pickle(folder / "index.pkl").sort_index()[:end]
        self.days = pd.DatetimeIndex(i.index)
        rf = i.BIL.pct_change().fillna(0)
        self.rf, self.r = rf, pd.DataFrame({"SP500": i.SPY.pct_change().fillna(0) - rf})
        q = pd.read_csv(folder / "list.csv", index_col=0, parse_dates=["first"])
        q = q[q["first"] <= end]
        c, r, m = (pd.read_pickle(folder / f"{k}.pkl")[q.index].reindex(self.days) for k in ("close", "r", "money"))
        self.c, self.f = c.ffill(limit=10), r.fillna(0)
        since = pd.DataFrame({k: (self.days - f).days for k, f in q["first"].items()}, self.days)
        self.age = since.where((since >= 0) & (c.notna().cumsum() >= FIRST))          # known only once the fingerprint is complete
        bills = (1 + rf).cumprod()
        start = pd.Series({k: bills.asof(f) for k, f in q["first"].items()})
        cash = pd.DataFrame(bills.to_numpy()[:, None] / start.to_numpy()[None, :] * 10, self.days, q.index)      # $10 plus the interest on bills since the first day
        self.gap = (cash / self.c - 1).where(self.age.notna())                         # above 0: sold below its cash
        self.broken = (self.c < BROKEN * cash).cummax()                                # it bought a business and fell: no cash behind it any more, so out for good
        self.live = self.gap.notna() & ~self.broken & (m.fillna(0).rolling(20).median() >= LEAST)
        self.week = np.r_[self.days.isocalendar().week.to_numpy()[1:] != self.days.isocalendar().week.to_numpy()[:-1], False]
        self.lo = int(self.days.searchsorted(pd.Timestamp(span[0])))
        NOW["S"] = self

    def wanted(self, player, n):
        """Share of the money per company, decided at the last close of each week. Equal money, at most 5% in one, the rest stays in cash."""
        g, age, live = self.gap.to_numpy(), self.age.to_numpy(), self.live.to_numpy()
        lo, hi, out = dict(floor=(0, 365, -.01), old=(365, 730, -.01), widest=(0, 730, 0), ticket=(0, 365, -.05), all=(0, 730, -9))[player]
        w, own = np.full(g.shape, np.nan), np.zeros(g.shape[1], bool)
        broken = self.broken.to_numpy()
        rank = self.gap.where(self.live & (self.age <= hi)).rank(axis=1, pct=True, ascending=False).to_numpy() if player == "widest" else None
        with np.errstate(invalid="ignore"):
            for i in np.flatnonzero(self.week):
                ok = (age[i] >= lo) & (age[i] < hi)
                if player == "widest":
                    own = live[i] & ok & (rank[i] <= n / 100) & (g[i] > 0) | (own & ok & (rank[i] <= .5) & (g[i] > 0))
                elif player == "all":
                    own = live[i] & ok | (own & ok)
                else:
                    own = live[i] & ok & (g[i] >= n / 1000) | (own & ok & (g[i] > out))
                own = own & ~broken[i]
                w[i] = own / max(own.sum(), 1 / SLOT)
        return pd.DataFrame(w, self.days, self.gap.columns).ffill().fillna(0).where(~self.broken, 0)   # the hard stop looks every day

    def line(self, player, n, times=1, wait=2):
        w = self.wanted(player, n).to_numpy().copy()
        for i in range(1, len(w)):                                    # sizes are left alone until they are a fifth off
            keep = (w[i] > 0) & (w[i - 1] > 0) & (np.abs(w[i] - w[i - 1]) < .2 * w[i])
            w[i] = np.where(keep, w[i - 1], w[i])
        h = pd.DataFrame(w).shift(wait).fillna(0).to_numpy()           # decided at one close, traded at the next, earning from the day after
        t = np.abs(np.diff(h, axis=0, prepend=0)).sum(1)
        x = pd.Series((h * (self.f.to_numpy() - self.rf.to_numpy()[:, None])).sum(1) - t * COST * times, self.days)
        return x.iloc[self.lo:], float(t[self.lo:].mean() * G.YEAR)

    def team(self, t, wait=2):
        return G.pay(G.team({(p, G.PLAYERS[p][2][0]): self.line(p, G.PLAYERS[p][2][0], 1, wait)[0] for p in t}, [(p, G.PLAYERS[p][2][0]) for p in t]))


G.Markets, base = Shells, G.judge


def judge(L, L2, sp):
    """Round 14's judge, plus: still fine one day late, and clearly better than owning all of these companies."""
    earns, rows, _ = base(L, L2, sp)
    locked, real, everything = [], L2[next(iter(L2))] is NOW.get("L2"), G.pay(NOW["S"].line("all", 0)[0])
    for r in [r for r in rows if r["star"]] + [r for r in rows if r["partner"] and not r["star"]]:
        if len(locked) == 3 or any(len(set(r["team"]) ^ set(q["team"])) < 2 for q in locked):
            continue
        if real:                                                     # fakes skip these lines, so the luck count is on the strict side
            r["late"], r["all"] = NOW["S"].team(r["team"], 3), everything
            if r["late"] < LATE[0] or r["pay"] < everything + AHEAD:
                continue
        locked.append(r)
    return earns, rows, locked


def lines(M, how=G.lines):
    out = how(M)
    NOW["L2"] = out[1][next(iter(out[1]))]
    return out


def extra(M, t):
    late, everything = M.team(t, 3), G.pay(M.line("all", 0)[0])
    return dict(late=late, all=everything), dict(late=late >= LATE[1], beats_all=M.team(t) > everything)


G.judge, G.lines, G.EXTRA = judge, lines, extra

if __name__ == "__main__":
    if "--test" in sys.argv:                                          # hides the future and works out the costs; shows no results
        folder = Path(sys.argv[sys.argv.index("--futures") + 1])
        S, H = Shells(folder, G.OLD), Shells(folder, G.OLD, "2019-06-14")
        for p in [*G.PLAYERS, "all"]:
            n = G.PLAYERS[p][2][0] if p in G.PLAYERS else 0
            (x, turn), y, w = S.line(p, n), H.line(p, n)[0], S.wanted(p, n).iloc[S.lo:]
            paid = 100 * G.YEAR * (S.line(p, n, 0)[0] - x).mean()
            print(p, "hiding the future changes the past by at most %.1e" % float((x.reindex(y.index) - y).abs().max()), "; companies held by year", (w > 0).sum(axis=1).groupby(w.index.year).mean().round(0).to_dict(), "; money at work %.0f%%" % (100 * w.sum(axis=1).mean()),
                  "; largest day %.3f" % x.abs().max(), "; usual swing a year %.1f%%, costs a year %.2f%%, traded %.1fx" % (100 * x.std() * G.YEAR ** .5, paid, turn))
    else:
        G.main()
