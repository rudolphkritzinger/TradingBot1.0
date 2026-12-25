"""Search round 7: eight players from new sources. Plan: results/plans/2026-12-25_Search_Round7_plan.md

Plain English: the new players earn (or lose) from things no earlier player used: how fear and oil futures are priced over time, twin funds that drift apart, the days
around a month end, countries against each other, takeovers, and professional trend funds. At most one coin bot may join, under round 6's rules on leaning.

Usage:  data first: round 5's, plus: python backtests/team_data7.py --out /tmp/s1
        python backtests/team_round7.py --data /tmp/s1 --coins /tmp/coins --exness /mnt/project-files --test | --search | --luck 0 40 | --check
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

import team_round3 as T
import team_round4 as U
import team_round5 as V
import team_round6 as W
from team_data7 import COUNTRIES

RESULTS = Path(__file__).resolve().parents[1] / "results"
PLAN = "results/plans/2026-12-25_Search_Round7_plan.md"
FOUND, CHECKED = RESULTS / "2026-12-25_Search_Round7_practice.json", RESULTS / "2026-12-25_Search_Round7_check.json"
NEW = "fearcurve oilcurve twins monthturn calmsp countries mergers trendfunds".split()
V.NAMES.update(fearcurve="near against far fear", oilcurve="near against far oil", twins="twin funds", monthturn="S&P 500 around month end", calmsp="S&P 500, less when wild", countries="strong against weak countries",
               mergers="takeover fund", trendfunds="professional trend funds")
PLAYERS = list(W.BOTS) + V.OLD + V.NEW + NEW
TWINS = [("EWA", "EWC"), ("EWG", "EWQ"), ("KRE", "KBE"), ("ITB", "XHB"), ("XOP", "XLE"), ("IYR", "VNQ")]
THIN = {"USL", "VIXM", "WTMF", "FMF", "DBMF", "MNA"}               # quiet funds: five times the trading cost
BORROW = {"VIXY": .05, "USO": .03, "USL": .03}                     # yearly fee for selling short; 1% for the rest
LEFT = .50                                                        # share of the growth a team must keep without its bot
OLD_POOL = V.pool


def pool(a, folder, end, times=1, fee_share=1.0):
    days, R, on, ent = OLD_POOL(a, folder, end, times, fee_share)
    R, on = {k: R[k] for k in R}, {k: on[k] for k in on}
    wide = range(T.day("2016-01-04"), T.day(end))
    px = lambda s: T.close(T.load(folder, s), wide)  # noqa: E731
    raw = lambda s: (lambda d: d.set_axis(d.index // 86400).c)(T.load(folder, s))  # noqa: E731   trading days only
    bil = px("BIL").pct_change().fillna(0)
    dates = pd.to_datetime(pd.RangeIndex(wide.start, wide.stop), unit="D")
    monthend = pd.Series(np.r_[dates.month[1:] != dates.month[:-1], False], wide)
    hold = lambda w: w.where(monthend, np.nan).ffill().fillna(0)  # noqa: E731   decide once a month
    starts = lambda s: s.index[(s != 0) & (np.sign(s) != np.sign(s.shift().fillna(0)))]  # noqa: E731

    def book(w, name, late=2):
        """Weights known at a close and traded at the next close. Money put in costs the cash rate, money from selling short earns nothing extra."""
        c = pd.concat({s: px(s) for s in w}, axis=1).pct_change().fillna(0)
        w = w.shift(late).fillna(0)
        side = pd.Series({s: V.FUND * (5 if s in THIN else 1) * times for s in w})
        fee = pd.Series({s: BORROW.get(s, .01) / 365 for s in w})
        r = (w * c).sum(axis=1) - w.sum(axis=1).clip(lower=0) * bil - (w.diff().abs().fillna(0) * side).sum(axis=1) - (w.clip(upper=0).abs() * fee).sum(axis=1)
        R[name], on[name] = r.reindex(days).fillna(0), (w.abs().sum(axis=1) > 0).astype(float).reindex(days).fillna(0)
        ent[name] = np.concatenate([starts(w[s]) for s in w])

    # own futures on far-away fear, sell futures on next month's fear, sized so that a jump in fear cancels out; monthly
    x = pd.concat({s: raw(s).pct_change() for s in ("VIXM", "VIXY")}, axis=1)
    b = (x.VIXM.rolling(60).cov(x.VIXY) / x.VIXY.rolling(60).var()).clip(0, 1).reindex(wide).ffill()
    book(hold(pd.DataFrame(dict(VIXM=1 / (1 + b), VIXY=-b / (1 + b)))), "fearcurve")
    # far oil futures against near ones, on the side that won the past 60 trading days; monthly
    x = pd.concat({s: raw(s) for s in ("USL", "USO")}, axis=1).pct_change(60)
    s = np.sign(x.USL - x.USO).reindex(wide).ffill()
    book(hold(pd.DataFrame(dict(USL=s / 2, USO=-s / 2))), "oilcurve")
    # six pairs of near-identical funds: when the gap is 2 of its usual 60-day swings wide, bet on it closing; out when closed or after 60 trading days
    w = {}
    for p, q in TWINS:
        g = np.log(raw(p) / raw(q))
        z = ((g - g.rolling(60).mean()) / g.rolling(60).std()).to_numpy()
        pos, at, y = 0, 0, np.zeros(len(z))
        for i in range(len(z)):
            if pos and (z[i] * pos >= 0 or i - at >= 60):
                pos = 0
            elif not pos and abs(z[i]) > 2:
                pos, at = -np.sign(z[i]), i
            y[i] = pos
        y = pd.Series(y, g.index).reindex(wide).ffill().fillna(0) / 12
        w[p], w[q] = y, -y
    book(pd.DataFrame(w), "twins")
    # S&P 500 from the close before the last trading day of a month to the close of the third trading day of the next (the calendar is known in advance)
    t = raw("SPY").index.to_numpy()
    m = pd.to_datetime(t, unit="D").month.to_numpy()
    last = np.flatnonzero(m[1:] != m[:-1])
    inside = np.zeros(len(t))
    for i in last:
        inside[i:i + 4] = 1                                       # the days whose return is earned
    book(pd.Series(inside, t).reindex(wide).ffill().fillna(0).to_frame("SPY"), "monthturn", late=0)
    # S&P 500, smaller when its last 20 trading days were wild: 10% yearly swings at most; monthly
    v = raw("SPY").pct_change().rolling(20).std() * 252 ** .5
    book(hold((.10 / v).clip(upper=1).reindex(wide).ffill().to_frame("SPY")), "calmsp")
    # the 5 countries that did best over 12 months (last month left out) against the 5 worst; monthly
    c = pd.concat({s: px(s) for s in COUNTRIES}, axis=1)
    k = (c.shift(30) / c.shift(365) - 1).rank(axis=1)
    book(hold(((k > len(COUNTRIES) - 5).astype(float) - (k <= 5).astype(float)).where(k.notna(), 0) * .1), "countries")
    book(px("MNA").notna().astype(float).to_frame("MNA"), "mergers")
    # equal money in every professional trend fund with 60 days of prices; monthly
    w = pd.concat({s: px(s).notna().rolling(90).sum().ge(90).astype(float) for s in ("WTMF", "FMF", "DBMF")}, axis=1)
    book(hold(w.div(w.sum(axis=1).clip(lower=1), axis=0)), "trendfunds")
    return days, pd.DataFrame(R), pd.DataFrame(on), ent


V.pool = pool                                                     # round 5's machinery with the bigger pool


def fits(t):
    return len(set(t) & set(W.BOTS)) <= 1 and len(set(t) & set(NEW)) >= 2


def stands_alone(b, t, line):
    if np.corrcoef(line, b.curve(("eth",))[1])[0, 1] > W.LEAN:
        return False
    if not set(t) & set(W.BOTS):
        return True
    x = W.without(b, t)
    return x["growth_pct"] > W.hold_at(b, x["drop_pct"]) and x["growth_pct"] >= LEFT * b.curve(t)[0]["growth_pct"]


def run(B, earlier, five):
    return V.search(B, earlier, five, players=PLAYERS, sizes=range(3, 7), fits=fits, lean=W.LEAN, groups=(1,), also=stands_alone)


def search(a):
    F = a.data / "practice"
    earlier, five = V.before(a, F, T.START, T.CUT)
    B = V.books(a, F, T.START, T.CUT)
    solo, D, locked, yard = run(B, earlier, five)
    b, players = B["main"], {}
    bot = b.curve(("BOT",))[1]
    for m in PLAYERS:
        x, y = b.curve((m,))
        players[m] = dict(total=100 * np.expm1(solo[m]["main"]), total_double_costs=100 * np.expm1(solo[m]["double"]), entries=b.entries(m), growth_at_limit=x["growth_pct"], drop_at_limit=x["drop_pct"], with_bot=np.corrcoef(bot, y)[0, 1])
        if m in NEW:
            print(f"{V.NAMES[m]:32s}", {k: round(float(v), 2) for k, v in players[m].items()})
    free = D[[not set(t) & set(W.BOTS) for t in D.team]]
    print(f"team of five {five:.1f}; {len(D)} teams, {len(free)} without a coin bot; as strong as the first team: {int((D.group == 1).sum())}, without a bot {int((free.group == 1).sum())}; over the bar before leaning, difference and reshuffles: {int((D.good & (D.group == 1)).sum())}, without a bot {int((free.good & (free.group == 1)).sum())}")
    for d, s in ((D, "any"), (free, "no bot")):
        print("fastest,", s, [("+".join(x.team), round(x.growth, 1), round(x.bot, 1), round(x.near, 2), bool(x.good)) for x in d.sort_values("growth", ascending=False).head(4).itertuples()])
    for x in locked:
        t = tuple(x["team"])
        d = D[D.team == t].iloc[0]
        x.update(b.curve(t)[0], bot=d.bot, hold=d.hold, double=d.double, half_fee=d.half_fee, near=d.near, entries=d.entries, **W.tell(b, t, None))
        print("LOCKED", x["name"], {k: (round(float(v), 2) if isinstance(v, (float, np.floating)) else v) for k, v in x.items() if k not in ("team", "name", "group")})
    top = pd.concat([D.sort_values("growth", ascending=False).head(200), free.sort_values("growth", ascending=False).head(100)])
    FOUND.write_text(json.dumps(dict(plan=PLAN, years=f"{T.START} to 2022", team_of_five=five, teams=len(D), teams_without_bot=len(free), as_strong=int((D.group == 1).sum()), over_the_bar=int((D.good & (D.group == 1)).sum()), players=players, locked=locked,
                                     fastest_200_and_100_without_bot=[["+".join(t), round(g, 1), round(q, 1), round(h, 1), round(e), bool(k)] for t, g, q, h, e, k in zip(top.team, top.growth, top["drop"], top.bot, top.entries, top.good)]), indent=1, default=float) + "\n")


def test(a):
    F = a.data / "practice"
    full, cut = pool(a, F, T.CUT), pool(a, F, "2021-06-01")
    n = len(cut[0]) - 10
    for x, y in ((full[1], cut[1]), (full[2], cut[2])):
        for m in x:
            assert np.allclose(x[m].iloc[:n], y[m].iloc[:n]), f"{m} changes when the future is hidden"
    five = V.before(a, F, T.START, T.CUT)[1]
    assert abs(five - 44.63) < .02
    print("no look-ahead; team of five as before. Biggest one-day moves and days with a position:", {m: f"{100 * full[1][m].min():.1f}/{100 * full[1][m].max():.1f}% {100 * full[2][m].mean():.0f}%" for m in NEW})


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    for k in ("data", "coins", "exness"):
        ap.add_argument(f"--{k}", type=Path, required=True)
    for k in ("test", "search", "check"):
        ap.add_argument(f"--{k}", action="store_true")
    ap.add_argument("--luck", type=int, nargs=2)
    a = ap.parse_args()
    if a.test:
        test(a)
    if a.search:
        search(a)
    if a.luck:
        V.luck(a, range(*a.luck), run, PLAYERS)
    if a.check:
        W.FOUND, W.CHECKED = FOUND, CHECKED
        W.check(a)
