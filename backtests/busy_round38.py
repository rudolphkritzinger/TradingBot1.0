"""Search round 38: US companies that are suddenly busy, in and out on the same day. Plan: results/plans/2026-12-26_Search_Round38_plan.md

Plain English: on some mornings a company trades many times more than usual, mostly because of news. Big investors can't finish buying or selling in five minutes, so the first move may go on.
We follow that move with a stop and are out before the closing bell. One player does the opposite: it bets against a jump that hardly anybody traded on.
Judging comes from round 14, with the bar of round 21. The one-day-late line becomes "one minute late", because every trade ends the same day.

Usage:  python backtests/busy_data.py (see there), then
        python backtests/busy_round38.py --futures /tmp/busy --bot /tmp/s1/bot_1.npz --test | --search | --luck 0 40 | --check
"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

import busy_data as D
import futures_round14 as G

base = G.judge
G.PLAN = "results/plans/2026-12-26_Search_Round38_plan.md"
G.FOUND, G.CHECKED = G.RESULTS / "2026-12-26_Search_Round38_practice.json", G.RESULTS / "2026-12-26_Search_Round38_check.json"
G.OLD, G.NEW, G.OPENED = ("2016-02-01", "2020-12-31"), ("2021-01-01", "2025-12-31"), "2026-12-26"
G.YEAR, G.TOP = 252, 1.0
G.STAR, G.PARTNER, G.CHECK = .7, (1.0, .7, .8), (.7, .5)
G.PLAYERS = dict(busy=("the 20 busiest, follow the break of the first five minutes, stop at n% of a usual day's range", ["SPY"], (10, 5, 20)), roomy=("the same with a wide stop", ["SPY"], (50, 30, 100)),
                 quiet=("bet against a jump of n% of a usual day's range that few traded on", ["SPY"], (50, 30, 80)), late=("the 20 busiest, follow the day's move for the last n minutes", ["SPY"], (30, 15, 60)))
STOCKS, RISK, MOST, LATE = 20, .01, 4.0, (.5, .35)                     # a day; money lost if every stop is hit; dollars in stocks per dollar of ours; bar when one minute late
FEE, SPREAD = .005, .045                                            # dollars per share and side; gap between buying and selling price as a share of a usual day's range (measured)
AFTER = "2024-02-17"                                                  # the study was published in February 2024: years after it nobody could have fitted
HALF = {"2016-11-25", "2017-07-03", "2017-11-24", "2018-07-03", "2018-11-23", "2018-12-24", "2019-07-03", "2019-11-29", "2019-12-24", "2020-11-27", "2020-12-24", "2021-11-26", "2022-11-25",
        "2023-07-03", "2023-11-24", "2024-07-03", "2024-11-29", "2024-12-24", "2025-07-03", "2025-11-28", "2025-12-24"}
NOW = {}


def trade(p, side, start, level, room, wait, kind):
    """One trade inside one day. p: minutes x (open, high, low, close). A stop order is filled at its level, or at the open of a minute that starts beyond it.
    kind "harsh": if the minute of entry also touched our stop, we count it as stopped out. "kind": only if that minute ended beyond the stop. Returns entry, exit, stopped."""
    o, h, l, c = p.T
    if side < 0:                                                       # a short trade is a long trade in a mirror
        o, h, l, c, level = -o, -l, -h, -c, None if level is None else -level
    n = len(o)
    if level is None:
        m, sure = start + wait, True
        if m >= n:
            return None
        e = o[m]
    else:
        hit = np.flatnonzero(h[start:] >= level)
        if not len(hit) or start + hit[0] + wait >= n:
            return None
        m = start + hit[0] + wait
        sure = wait > 0 or o[m] >= level
        e = o[m] if sure else level
    stop = e - room
    if (l[m] if sure or kind == "harsh" else c[m]) <= stop:
        return side * e, side * stop, True
    hit = np.flatnonzero(l[m + 1:] <= stop)
    if len(hit):
        return side * e, side * min(stop, o[m + 1 + hit[0]]), True
    return side * e, side * c[-1], False


def month(args):
    """All trades of one month: every player, setting, on time and one minute late, harsh and kind."""
    f, M = args
    x = pd.read_parquet(f).sort_values(["date", "ticker", "minute"], kind="stable")
    x = x[x.minute < 390]
    v, minute, date, ticker = x[list("ohlc")].to_numpy(float), x.minute.to_numpy(), x.date.to_numpy(), x.ticker.to_numpy()
    cut = np.flatnonzero(np.r_[True, (date[1:] != date[:-1]) | (ticker[1:] != ticker[:-1]), True])
    P = {}
    for i, j in zip(cut[:-1], cut[1:]):
        n = 210 if date[i] in HALF else 390
        j = i + np.searchsorted(minute[i:j], n)
        if j - i <= 30 or minute[i] != 0:
            continue
        at = np.searchsorted(minute[i:j], np.arange(n), side="right") - 1      # the latest minute that traded
        p = v[i:j][at]
        gone = minute[i:j][at] != np.arange(n)
        p[gone] = p[gone, 3][:, None]                                  # nothing traded in that minute: the last price stands
        P[date[i], ticker[i]] = p
    out = []
    for day, g in M.groupby("date"):
        d = day.strftime("%Y-%m-%d")
        busy = g[g.ok & (g.busy >= 1)].sort_values("busy", ascending=False).head(STOCKS)
        jobs = [(p, n, r) for p in ("busy", "roomy", "late") for n in G.PLAYERS[p][2] for r in busy.itertuples()]
        for n in G.PLAYERS["quiet"][2]:
            jobs += [("quiet", n, r) for r in g[g.ok & (g.gap.abs() >= n / 100)].sort_values("busy").head(STOCKS).itertuples()]
        for p, n, r in jobs:
            a = P.get((d, r.ticker))
            if a is None:
                continue
            size, start, level = r.usual_range * r.before, 5, None    # a usual day's range in dollars
            if p in ("busy", "roomy"):
                side, room = np.sign(r.c - r.o), n / 100 * size
                level = r.h if side > 0 else r.l
            elif p == "quiet":
                side, room = -np.sign(r.gap), .5 * size
            else:
                start, room = len(a) - n, .2 * size
                side = np.sign(a[start - 1, 3] - r.o)
            if side == 0 or (side < 0 and (r.no_short or min(r.o, np.min(a[:start, 2])) <= .9 * r.before)):
                continue
            for wait in (0, 1):                                        # orders at the market always get a minute to work out what to trade
                for kind in ("harsh", "kind"):
                    t = trade(a, side, start + (level is None), level, room, wait, kind)
                    if t:
                        out.append((day, p, n, wait, kind, r.ticker, side, *t, room, size))
    return pd.DataFrame(out, columns="date player n wait kind ticker side entry exit stopped room size".split())


class Busy:
    def __init__(self, folder, span, hide=None):
        years = (int(span[0][:4]), int(span[1][:4]))
        kept = folder / f"trades_{years[0]}.parquet"                    # working them out takes minutes, so they are kept
        if kept.exists() and not hide:
            self.t = pd.read_parquet(kept)
        else:
            M = D.morning(folder, years)
            if hide:
                M = M[M.date <= hide]
            files = [(f, M[M.date.dt.strftime("%Y-%m") == f.stem[4:]]) for f in sorted(folder.glob("day_*.parquet")) if years[0] <= int(f.stem[4:8]) <= years[1] and f.stem[4:] <= (hide or span[1])[:7]]
            with ProcessPoolExecutor(4) as pool:
                self.t = pd.concat(pool.map(month, files), ignore_index=True)
            if not hide:
                self.t.to_parquet(kept)
        self.t = dict(list(self.t[self.t.date >= span[0]].groupby(["player", "n", "wait", "kind"])))
        F = pd.read_pickle(folder / "holding.pkl")[span[0]:hide or span[1]]
        self.days, self.lo, self.r = F.index, 0, pd.DataFrame({"SP500": F.SPY - F.BIL})
        NOW["S"] = self

    def trades(self, player, n, times=1, wait=0, kind="harsh"):
        """Each trade with its share of our money and what it made of that share. Every order costs half the gap between the prices, on top of its level."""
        t = self.t[player, n, wait, kind].copy()
        t["share"] = np.minimum(RISK / STOCKS / (t.room / t.entry), MOST / STOCKS)
        half = SPREAD * t["size"] / t.entry / 2
        t["cost"] = 2 * (half + FEE / t.entry) * times
        t["made"] = t.side * (t.exit / t.entry - 1) - t.cost
        return t

    def line(self, player, n, times=1, wait=0, kind="harsh"):
        t = self.trades(player, n, times, wait, kind)
        return (t.share * t.made).groupby(t.date).sum().reindex(self.days).fillna(0), float(2 * t.share.sum() / len(self.days) * G.YEAR)

    def team(self, t, wait=0, since=None):
        main = [(p, G.PLAYERS[p][2][0]) for p in t]
        return G.pay(G.team({k: self.line(*k, 1, wait)[0][since:] for k in main}, main))


G.Markets = Busy


def judge(L, L2, sp):
    """Round 14's judge, plus: still fine one minute late."""
    earns, rows, _ = base(L, L2, sp)
    locked, real = [], L2[next(iter(L2))] is NOW.get("L2")
    for r in [r for r in rows if r["star"]] + [r for r in rows if r["partner"] and not r["star"]]:
        if len(locked) == 3 or any(len(set(r["team"]) ^ set(q["team"])) < 2 for q in locked):
            continue
        if real:                                                       # fakes skip this line, so the luck count is on the strict side
            r["late"] = NOW["S"].team(r["team"], 1)
            if r["late"] < LATE[0]:
                continue
        locked.append(r)
    return earns, rows, locked


def lines(M, how=G.lines):
    out = how(M)
    NOW["L2"] = out[1][next(iter(out[1]))]
    return out


def extra(M, t):
    late, after = M.team(t, 1), M.team(t, 0, AFTER)
    return dict(late=late, after_the_study=after), dict(late=late >= LATE[1], after_the_study=after >= .5)


G.judge, G.lines, G.EXTRA = judge, lines, extra

if __name__ == "__main__":
    if "--test" in sys.argv:                                           # hides the future and works out the costs; shows no results
        folder = Path(sys.argv[sys.argv.index("--futures") + 1])
        S, H = Busy(folder, G.OLD), Busy(folder, G.OLD, "2017-02-13")
        for p in G.PLAYERS:
            for n in G.PLAYERS[p][2]:
                x, y = S.line(p, n), H.line(p, n)[0]
                t, k = S.trades(p, n), S.trades(p, n, 1, 0, "kind")
                print(p, n, "hiding the future changes the past by at most %.1e" % float((x[0].reindex(y.index) - y).abs().max()), "; trades a day %.1f, short %.0f%%, stopped %.0f%% (kind %.0f%%)" % (len(t) / len(S.days), 100 * (t.side < 0).mean(), 100 * t.stopped.mean(), 100 * k.stopped.mean()),
                      "; dollars in stocks %.2f" % (t.share.sum() / len(S.days)), "; costs a year %.1f%%, per trade %.3f%% or %.2f of the money at risk" % (100 * G.YEAR * (t.share * t.cost).sum() / len(S.days), 100 * t.cost.mean(), (t.cost * t.entry / t.room).mean()), "; largest day %.3f" % x[0].abs().max())
    else:
        G.main()
