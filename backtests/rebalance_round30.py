"""Search round 30: trade ahead of, and after, the big funds that must rebalance. Plan: results/plans/2026-12-26_Search_Round30_plan.md

Plain English: pension funds keep a fixed mix, such as 60% shares and 40% bonds. When shares run ahead they must sell shares and buy bonds, whether they like it or not. We bet on
those forced trades in the US, the UK and Germany, on the currency trades that come with them, and on funds that cut their shares when markets get wild.
Prices and judging come from round 14, with the bar of round 21 and three more lines.

Usage:  git clone --depth 1 https://github.com/robcarver17/pysystemtrade   (commit bbf5cf8)
        python backtests/rebalance_round30.py --futures <pysystemtrade>/data/futures --bot /tmp/s1/bot_1.npz --test | --search | --luck 0 40 | --check
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

import futures_round14 as G

US, ABROAD = [("SP500", "US10")], [("FTSE100", "GILT"), ("DAX", "BUND")]
FX = "EUR GBP CHF JPY CAD AUD".split()
NAMES = [m for p in US + ABROAD for m in p] + FX
G.PLAN = "results/plans/2026-12-26_Search_Round30_plan.md"
G.FOUND, G.CHECKED = G.RESULTS / "2026-12-26_Search_Round30_practice.json", G.RESULTS / "2026-12-26_Search_Round30_check.json"
G.OLD, G.NEW, G.OPENED = ("1997-01-01", "2014-12-31"), ("2015-01-01", "2024-03-28"), "2026-12-26"
G.RAW, G.MONEY = [m for m in NAMES if m != "SP500"], []
G.PLAYERS = dict(drift=("funds that rebalance once their mix is off", NAMES, (25, 15, 40)), abroad=("the same in the UK and Germany", NAMES, (25, 15, 40)), monthend=("funds that rebalance at month end", NAMES, (5, 3, 7)),
                 after=("the pressure is gone in the new month", NAMES, (5, 3, 8)), hedge=("foreign owners sell dollars after a good month for US shares", NAMES, (4, 2, 6)), wild=("funds that cut their shares when markets get wild", NAMES, (20, 10, 40)))
G.TOP = 3.0
G.STAR, G.PARTNER, G.CHECK = .7, (1.0, .7, .8), (.7, .5)
HOME = dict(GBP="FTSE100", EUR="DAX")                                  # currencies whose own share market is in the files
if "--refined" in sys.argv:                                            # the one refining round, plan part 2
    G.PLAYERS = dict(monthend2=("funds that rebalance at month end, three countries", NAMES, (5, 4, 7)), after2=("the pressure is gone in the new month, three countries", NAMES, (5, 4, 7)), hedge2=("owners on both sides hedge their currency", NAMES, (4, 3, 6)))
    G.FOUND, G.CHECKED = (f.with_name(f.name.replace("Round30", "Round30b")) for f in (G.FOUND, G.CHECKED))
    sys.argv.remove("--refined")
RISK, FLOOR, MOST, STEP = .10 / G.YEAR ** .5, .33, 3.0, .25           # a day's usual swing at a full bet; vol never below a third of its 5-year middle; dollars per market; traded when the wish is this much of a full bet away
LATE = (.5, .35)                                                       # gain for the risk when everything is traded one day later: search, check
NOW = {}


class Funds(G.Markets):
    def __init__(self, folder, span, hide=None):
        super().__init__(folder, span, hide)
        self.r = self.r.where(self.r.abs() < .4)
        self.on = self.live[NAMES]
        v = self.r[NAMES].rolling(60, min_periods=40).std()
        self.v = v.clip(lower=FLOOR * v.rolling(1250, min_periods=60).median())
        m = pd.Series(self.days.year * 12 + self.days.month, self.days)
        end = pd.Series(pd.bdate_range(self.days[0], self.days[-1] + pd.Timedelta(days=45)))      # the calendar is known in advance
        k = end.groupby([end.dt.year, end.dt.month])
        self.left = pd.Series((k.transform("size") - 1 - k.cumcount()).to_numpy(), end).reindex(self.days)      # weekdays left in the month after today
        self.gone, self.month = m.groupby(m).cumcount() + 1, m
        NOW["S"] = self

    def score(self, x):
        """A signal in units of its own usual size over the past five years, from -1 to 1."""
        return (x / x.rolling(1250, min_periods=250).std()).clip(-1, 1)

    def mix(self, share, bond, limit):
        """How far a 60/40 mix has run away from 60, averaged over funds that let it run up to 0.5%, 1.0%, ... `limit`/10 % before they act."""
        a, b = self.r[share].fillna(0).to_numpy(), self.r[bond].fillna(0).to_numpy()
        lim = np.arange(5, limit + 1, 5) / 1000
        w, out = np.full(len(lim), .6), np.zeros(len(a))
        for i in range(len(a)):
            w = np.where(np.abs(w - .6) > lim, .6, w)                 # rebalanced at yesterday's close
            w = w * (1 + a[i]) / (1 + w * a[i] + (1 - w) * b[i])
            out[i] = (w - .6).mean()
        return pd.Series(out, self.days).where(self.on[share] & self.on[bond])

    def since(self, x):
        """Sum since the last month end."""
        return x.fillna(0).groupby(self.month).cumsum()

    def wanted(self, player, n):
        """Bets per market, from -1 to 1, known at the close."""
        w = pd.DataFrame(0.0, self.days, NAMES)
        if player in ("drift", "abroad"):
            pairs = US if player == "drift" else ABROAD
            for s, b in pairs:
                z = self.score(self.mix(s, b, n)).fillna(0) / (2 * len(pairs)) ** .5
                w[s], w[b] = -z, z
            return w
        if player in ("monthend2", "after2", "hedge2"):
            return self.refined(player, n)
        gap = self.since(self.r.SP500 - self.r.US10)
        z = self.score(gap)
        if player == "monthend":                                       # from the close with n trading days left
            w.SP500 = -z.where((self.left <= n) & (self.left >= 1), 0) / 2 ** .5
            w.US10 = -w.SP500
        elif player == "after":
            e = z.where(self.left == 0).ffill(limit=n)
            w.SP500 = e.where((self.left == 0) | (self.gone < n), 0) / 2 ** .5
            w.US10 = -w.SP500
        elif player == "hedge":
            s = self.score(self.since(self.r.SP500)).where((self.left <= n) & (self.left >= 1), 0)
            live = self.on[FX]
            for c in FX:
                w[c] = s.where(live[c], 0) / live.sum(axis=1).clip(lower=1) / .7      # these currencies move together about halfway
        else:
            hold = (.10 / G.YEAR ** .5 / self.r.SP500.rolling(n, min_periods=n // 2).std()).clip(upper=1.5)
            w.SP500 = self.score(hold - hold.rolling(5).mean())
        return w

    def refined(self, player, n):
        """The refining round: the same forced trades in every market we have, with the bet averaged over a window of n-2, n and n+2 days instead of one guess."""
        w = pd.DataFrame(0.0, self.days, NAMES)
        for d in (n - 2, n, n + 2):
            last = (self.left <= d) & (self.left >= 1)
            if player == "hedge2":                                     # owners on both sides hedge, so the winner's currency is sold
                for c in FX:
                    own = self.since(self.r[HOME[c]]).where(self.on[HOME[c]], 0) if c in HOME else 0
                    w[c] += self.score(self.since(self.r.SP500) - own).where(last, 0).where(self.on[c], 0) / self.on[FX].sum(axis=1).clip(lower=1) / .7 / 3
                continue
            count = sum((self.on[a] & self.on[b]).astype(int) for a, b in US + ABROAD).clip(lower=1)
            for a, b in US + ABROAD:
                z = self.score(self.since(self.r[a] - self.r[b]).where(self.on[a] & self.on[b])).fillna(0) / (2 * count) ** .5 / 3
                bet = -z.where(last, 0) if player == "monthend2" else z.where(self.left == 0).ffill(limit=d).where((self.left == 0) | (self.gone < d), 0)
                w[a] += bet
                w[b] -= bet
        return w

    def held(self, player, n, wait=1):
        full = (RISK / self.v).clip(upper=MOST).where(self.on & (self.v > 0)).fillna(0)
        w = self.wanted(player, n).fillna(0)
        a, f = (w * full).to_numpy(), (w.abs().cummax() * full).to_numpy()     # the band is a share of this player's own full bet
        h, now = np.zeros(a.shape), np.zeros(a.shape[1])
        for i in range(len(a)):
            now = np.where((a[i] == 0) | (np.abs(a[i] - now) > STEP * f[i]), a[i], now)
            h[i] = now
        return pd.DataFrame(h, self.days, NAMES).shift(wait).fillna(0)     # decided and traded at the same close, earning from the next day on

    def line(self, player, n, times=1, wait=1):
        h = self.held(player, n, wait)
        trade = h.diff().abs().fillna(0) + 2 * self.roll[NAMES] * h.abs()
        x = (h * self.r[NAMES].fillna(0)).sum(axis=1) - (trade * self.cost[NAMES].fillna(0)).sum(axis=1) * times
        return x.iloc[self.lo:], float(trade.iloc[self.lo:].sum(axis=1).mean() * G.YEAR)

    def late(self, t):
        """The team when every trade is one day late."""
        return G.pay(G.team({(p, G.PLAYERS[p][2][0]): self.line(p, G.PLAYERS[p][2][0], 1, 2)[0] for p in t}, [(p, G.PLAYERS[p][2][0]) for p in t]))


G.Markets, base = Funds, G.judge


def judge(L, L2, sp):
    """Round 14's judge, plus: still fine one day late, and never the month-end player alone, because its check years were already seen on 24 December."""
    earns, rows, _ = base(L, L2, sp)
    locked, real = [], L2[next(iter(L2))] is NOW.get("L2")
    for r in [r for r in rows if r["star"]] + [r for r in rows if r["partner"] and not r["star"]]:
        if r["team"] in (["monthend"], ["monthend2"]) or len(locked) == 3 or any(len(set(r["team"]) ^ set(q["team"])) < 2 for q in locked):
            continue
        if real:                                                     # fakes skip this line, so the luck count is on the strict side
            r["late"] = NOW["S"].late(r["team"])
            if r["late"] < LATE[0]:
                continue
        locked.append(r)
    return earns, rows, locked


def lines(M, how=G.lines):
    out = how(M)
    NOW["L2"] = out[1][next(iter(out[1]))]
    return out


def extra(M, t):
    rest = [p for p in t if not p.startswith("monthend")]
    x = G.pay(G.team({(p, G.PLAYERS[p][2][0]): M.line(p, G.PLAYERS[p][2][0])[0] for p in rest}, [(p, G.PLAYERS[p][2][0]) for p in rest]))
    late = M.late(t)
    return dict(late=late, without_monthend=x), dict(late=late >= LATE[1], without_monthend=x >= LATE[1])


G.judge, G.lines, G.EXTRA = judge, lines, extra

if __name__ == "__main__":
    if "--test" in sys.argv:                                          # hides the future and works out the costs; shows no results
        folder = Path(sys.argv[sys.argv.index("--futures") + 1])
        S, H = Funds(folder, G.OLD), Funds(folder, G.OLD, "2010-06-16")
        for p in G.PLAYERS:
            n = G.PLAYERS[p][2][0]
            (x, turn), y, h = S.line(p, n), H.line(p, n)[0], S.held(p, n).iloc[S.lo:]
            paid = 100 * G.YEAR * (S.line(p, n, 0)[0] - x).mean()
            print(p, "hiding the future changes the past by at most %.1e" % float((x.reindex(y.index) - y).abs().max()), "; days with a bet %.0f%%, dollars held then %.2f" % (100 * (h != 0).any(axis=1).mean(), h.abs().sum(axis=1)[(h != 0).any(axis=1)].mean()),
                  "; largest day %.3f" % x.abs().max(), "; usual swing a year %.1f%%, costs a year %.2f%%, traded %.0fx" % (100 * x.std() * G.YEAR ** .5, paid, turn))
        print("cost, 0.01%:", (1e4 * S.cost[NAMES].loc["1997":].median()).round(2).to_dict(), "first day:", {m: str(S.on[m].idxmax().date()) for m in NAMES})
        z = S.r[NAMES].loc["1997":].div(S.v.shift()).stack()
        print("largest days, in usual days:", z[z.abs() > 9].round(0).to_dict())
        if "monthend" not in G.PLAYERS:
            raise SystemExit
        h = S.held("monthend", 5).SP500["2005-03-20":"2005-04-05"]
        print("month-end bet earns on:", [str(d.date()) for d in h.index[h != 0]], "; after:", [str(d.date()) for d in (lambda q: q.index[q != 0])(S.held("after", 5).SP500["2005-03-20":"2005-04-12"])])
    else:
        G.main()
