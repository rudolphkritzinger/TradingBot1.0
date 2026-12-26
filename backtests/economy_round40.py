"""Search round 40: hold US shares, unless the economy AND the price turn down together. Plan: results/plans/2026-12-26_Search_Round40_plan.md

Plain English: shares fall often, but the long, deep falls mostly come with a recession. Selling on every dip costs money each time it is a false alarm. So we only leave when the price is
below its long average and the news about jobs, building or lending has turned bad too.
Judging comes from round 14, with one more line: beat the plain price rule, because that one is in our teams already.

Sources (Kaggle copies of the FRED series of the St. Louis Fed): madhur321/trend-fred-sahmrealtime, -icsa, -permit, -dgs10, and madhur321/fred-us-macro-dashboard. Shares: market.pkl of long_data.py.
Usage:  python backtests/economy_round40.py --futures /tmp/econ --bot /tmp/s1/bot_1.npz --get | --test | --search | --luck 0 40 | --check
"""
import subprocess
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

import futures_round14 as G

base, plain = G.judge, G.lines
G.PLAN = "results/plans/2026-12-26_Search_Round40_plan.md"
G.FOUND, G.CHECKED = G.RESULTS / "2026-12-26_Search_Round40_practice.json", G.RESULTS / "2026-12-26_Search_Round40_check.json"
G.OLD, G.NEW, G.OPENED = ("1968-01-02", "2004-12-31"), ("2005-01-03", "2025-08-29"), "2026-12-26"
G.YEAR, G.TOP = 252, 1.0
G.STAR, G.PARTNER, G.CHECK = .7, (1.0, .7, .8), (.7, .5)
G.PLAYERS = dict(jobs=("out when unemployment is n hundredths above its lowest of the past year", ["US"], (30, 20, 50)), claims=("out when new requests for unemployment money are n% above their lowest of the past year", ["US"], (15, 10, 25)),
                 building=("out when building permits are n% below their highest of the past year", ["US"], (15, 10, 20)), lending=("out when short loans cost more than long ones at some time in the past n months", ["US"], (12, 6, 18)))
AVERAGE, COST, LEAD, LATE = 200, .0005, 1.1, .5                       # days of the price average; cost of one switch, as a share of the money moved; growth against the plain price rule; one day late, share of growth kept
SETS = "sahmrealtime icsa permit dgs10".split()
NOW = {}


def get(folder):
    folder.mkdir(parents=True, exist_ok=True)
    for s, f in [(f"trend-fred-{s}", f"{s}.zip") for s in SETS] + [("fred-us-macro-dashboard", "dash.zip")]:
        subprocess.run(["curl", "-sfL", "-o", str(folder / f), "https://www.kaggle.com/api/v1/datasets/download/madhur321/" + s], check=True)


class Economy:
    def __init__(self, folder, span, hide=None):
        end = pd.Timestamp(hide or span[1])
        m = pd.read_pickle(folder.parent / "long" / "market.pkl")[:end]
        self.days, self.r = m.index, pd.DataFrame({"SP500": m["Mkt-RF"]})       # all US shares above cash
        level = (1 + m["Mkt-RF"] + m.RF).cumprod()
        self.weak = level < level.rolling(AVERAGE).mean()
        self.lo = int(self.days.searchsorted(pd.Timestamp(span[0])))

        def series(f, name="series.csv", col="value"):
            d = pd.read_csv(zipfile.ZipFile(folder / f).open(name), parse_dates=["date"]).set_index("date")[col].dropna()
            return d[d.index <= "2025-12-31"]

        def known(s, wait):
            """A monthly figure carries the first day of its month. It counts from `wait` days after that month's end."""
            s = s.copy()
            s.index = s.index + pd.offsets.MonthEnd(1) + pd.Timedelta(days=wait)
            return s

        permits = series("permit.zip").rolling(3).mean()
        weekly = series("icsa.zip").rolling(4).mean()
        fed = series("dash.zip", "us_macro_monthly.csv", "fed_funds_rate")
        ten = series("dgs10.zip").groupby(pd.Grouper(freq="MS")).mean()
        self.news = dict(jobs=known(100 * series("sahmrealtime.zip"), 10),       # as first published each month: average of 3 months against the lowest of the 12 months before
                         claims=100 * (weekly / weekly.rolling(52).min() - 1), building=known(100 * (1 - permits / permits.rolling(12).max()), 25), lending=known((fed - ten).dropna(), 3))
        self.news["claims"].index += pd.Timedelta(days=7)              # a week ends on Saturday, its figure comes out the Thursday after
        self.news = {k: v[v.index <= end] for k, v in self.news.items()}
        NOW["S"] = self

    def bad(self, player, n):
        s = self.news[player]
        b = (s.rolling(n).max() > 0) if player == "lending" else s >= n
        return b.astype(float).reindex(self.days, method="ffill").fillna(0) > 0

    def out(self, player, n):
        """Days on which we want to be out, decided once a week."""
        o = self.weak if player == "price" else self.weak & self.bad(player, n) if player != "alone" else self.bad(*n)
        last = pd.Series(np.r_[self.days.isocalendar().week.to_numpy()[1:] != self.days.isocalendar().week.to_numpy()[:-1], False], self.days)
        return o.astype(float).where(last).ffill().fillna(0)

    def line(self, player, n, times=1, late=0):
        h = (1 - self.out(player, n)).shift(2 + late).fillna(1)        # decided at the last close of the week, traded at the next, counting from the day after
        t = h.diff().abs().fillna(0)
        x = h * self.r.SP500 - t * COST * times
        return x.iloc[self.lo:], float(t.iloc[self.lo:].mean() * G.YEAR)

    def team(self, t, late=0):
        main = [(p, G.PLAYERS[p][2][0]) for p in t]
        return G.team({k: self.line(*k, 1, late)[0] for k in main}, main)


G.Markets = Economy


def more(M, t):
    rule, late, now = G.fit(M.line("price", 0)[0])[0], G.fit(M.team(t, 1))[0], G.fit(M.team(t))[0]
    return dict(plain_rule=rule, late=late), dict(beats_the_plain_rule=bool(now >= LEAD * rule), late=bool(late >= LATE * now))


def judge(L, L2, sp):
    """Round 14's judge, plus: clearly better than the plain price rule, and not much worse one day late."""
    earns, rows, _ = base(L, L2, sp)
    locked, real = [], L2[next(iter(L2))] is NOW.get("L2")
    for r in [r for r in rows if r["star"]]:
        if len(locked) == 3 or any(len(set(r["team"]) ^ set(q["team"])) < 2 for q in locked):
            continue
        if real:                                                       # fakes skip these lines, so the luck count is on the strict side
            r["more"], ok = more(NOW["S"], r["team"])
            if not all(ok.values()):
                continue
        locked.append(dict(r, partner=False))
    return earns, rows, locked


def lines(M):
    out = plain(M)
    NOW["L2"] = out[1][next(iter(out[1]))]
    return out


G.judge, G.lines = judge, lines

if __name__ == "__main__":
    folder = Path(sys.argv[sys.argv.index("--futures") + 1])
    if "--get" in sys.argv:
        get(folder)
    elif "--test" in sys.argv:                                         # hides the future and counts the switches; shows no results
        S, H = Economy(folder, G.OLD), Economy(folder, G.OLD, "1990-10-17")
        for p in [*G.PLAYERS, "price"]:
            for n in G.PLAYERS[p][2] if p in G.PLAYERS else (0,):
                x, y, o = S.line(p, n), H.line(p, n)[0], S.out(p, n).iloc[S.lo:]
                print(p, n, "hiding the future changes the past by at most %.1e" % float((x[0].reindex(y.index) - y).abs().max()), "; out of shares %.0f%% of the days, in %d separate periods" % (100 * o.mean(), (o.diff() > 0).sum()), "; costs a year %.3f%%" % (100 * x[1] * COST))
        print({k: (str(v.index[0].date()), str(v.index[-1].date())) for k, v in S.news.items()})
    else:
        G.main()
        if "--check" in sys.argv:
            M = Economy(folder, G.NEW)
            import json
            c = json.loads(G.CHECKED.read_text())
            for r in c["rows"]:
                r["more"], ok = more(M, r["team"])
                r["checks"].update(ok)
                r["passed"] = all(r["checks"].values())
                print(r["team"], r["more"], r["checks"], "PASS" if r["passed"] else "miss")
            G.CHECKED.write_text(json.dumps(c, indent=1, default=float) + "\n")
