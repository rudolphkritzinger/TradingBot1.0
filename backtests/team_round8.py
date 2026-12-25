"""Search round 8: groups of strong companies, and teams without coins, on 35 years of prices. Plan: results/plans/2026-12-25_Search_Round8_plan.md

Plain English: which kind of company did best (fastest growing, most profitable, strongest price)? Does a simple trend rule on such a group beat just holding? And do teams
of these ideas, with bonds and gold but no coins, beat holding? Old prices up to 2012 pick, 2013 to August 2025 checks once.

Usage:  data first: python backtests/team_data.py --out /tmp/s1 ; python backtests/long_data.py --out /tmp/long
        python backtests/team_round8.py --data /tmp/s1 --long /tmp/long --coins /tmp/coins --exness /mnt/project-files --test | --search | --luck 0 40 | --check
"""
from __future__ import annotations

import argparse
import itertools
import json
from pathlib import Path

import numpy as np
import pandas as pd

import team_round3 as T
import team_round4 as U
import team_round5 as V

RESULTS = Path(__file__).resolve().parents[1] / "results"
PLAN = "results/plans/2026-12-25_Search_Round8_plan.md"
FOUND, CHECKED = RESULTS / "2026-12-25_Search_Round8_practice.json", RESULTS / "2026-12-25_Search_Round8_check.json"
EARLY, START, CUT, END = "1970-01-01", "1990-01-01", "2013-01-01", "2025-09-01"
# group of companies: (file, column, yearly cost of trading and fund fee)
GROUPS = dict(growing=("growing", "Hi 20", .003), dear=("value", "Lo 20", .003), profitable=("profit", "Hi 20", .003), bigstrong=("strength", "BIG HiPRIOR", .010), smallstrong=("strength", "SMALL HiPRIOR", .020))
NEW = list(GROUPS) + ["industries", "strongweak", "goodbad", "fedday"]
SEEN = ["monthend", "bonds", "bondtrend", "goldtrend"]              # scored before, on parts of these years
PLAYERS = NEW + SEEN
NAMES = dict(growing="fastest-growing companies in uptrends", dear="popular growth stocks in uptrends", profitable="most profitable companies in uptrends", bigstrong="strongest big stocks in uptrends",
             smallstrong="strongest small stocks in uptrends", industries="5 strongest of 49 industries", strongweak="strong against weak big stocks", goodbad="profitable against unprofitable companies", fedday="the day of a Fed decision",
             monthend="US stocks around month end", bonds="month-end bonds", bondtrend="bond trend", goldtrend="gold trend")
SWITCH, MOST, ALIKE, LEAN = .0005, 5, .80, .60
nice = lambda t: " + ".join(NAMES[m] for m in t)  # noqa: E731


def prices(a, end):
    """All raw material, cut at `end`. Everything is a daily return on US trading days."""
    P = {k: pd.read_pickle(a.long / f"{k}.pkl")[:pd.Timestamp(end) - pd.Timedelta(days=1)] for k in ("market", "industries", "strength", "growing", "profit", "value")}
    P["fed"] = pd.DatetimeIndex(np.load(a.long / "fed_days.npy"))
    for s in ("tlt", "gld", "qqq"):
        old = pd.read_pickle(a.long / f"{s}.pkl")[:"2015-12-31"].pct_change().dropna()
        z = np.load(a.data / "sealed" / f"{s.upper()}.npz")
        new = pd.Series(z["c"], pd.to_datetime(z["t"], unit="s").normalize())[:"2025-12-31"].pct_change().dropna()
        P[s] = pd.concat([old, new[new.index > old.index[-1]]])[:pd.Timestamp(end) - pd.Timedelta(days=1)]
    return P


def lines(a, end, times=1):
    """Daily result above the cash rate per unit of size, and the days with a position, for every player and for holding."""
    P = prices(a, end)
    cash = P["market"].RF
    td = cash.index
    R, on, hold = {}, {}, {}
    year = 252

    def trend(r):
        """Above the 200-day average: known at one close, traded at the next, so it earns from the day after that."""
        v = (1 + r.fillna(0)).cumprod()
        v = v.where(r.notna().cumsum() > 0)
        up = (v > v.rolling(200).mean()).astype(float).shift(2)
        return up.fillna(0)

    def put(name, r, w, yearly=0.0):
        """r: result above cash of the full position, w: share held that day."""
        w = w.reindex(td).fillna(0)
        R[name] = w * (r.reindex(td).fillna(0) - yearly * times / year) - w.diff().abs().fillna(0) * SWITCH * times
        on[name] = ((w != 0) | (R[name] != 0)).astype(float)

    for m, (f, c, fee) in GROUPS.items():
        r = P[f][c]
        put(m, r - cash, trend(r), fee)
        hold[m] = r - cash - fee / year
    # each month the 5 industries that rose most over 12 months, last month left out, each only if it beat cash
    ind = P["industries"].reindex(td)
    lv = np.log1p(ind.fillna(0)).cumsum().where(ind.notna())
    safe = np.log1p(cash).cumsum()
    y, hurdle = lv.shift(21) - lv.shift(252), safe.shift(21) - safe.shift(252)
    last = pd.Series(np.r_[td.month[1:] != td.month[:-1], False], td)
    pick = ((y.rank(axis=1, ascending=False) <= 5) & y.gt(hurdle, axis=0)).astype(float) / 5
    w = pick.where(last, np.nan).ffill().shift(2).fillna(0)
    R["industries"] = (w * ind.sub(cash, axis=0).fillna(0)).sum(axis=1) - w.diff().abs().sum(axis=1) * SWITCH * times - w.sum(axis=1) * .002 * times / year
    on["industries"] = (w.sum(axis=1) > 0).astype(float)
    one = pd.Series(1.0, td)
    s, o = P["strength"], P["profit"]
    put("strongweak", (s["BIG HiPRIOR"] - s["BIG LoPRIOR"]) / 2, one, .015)       # trading both sides and borrowing the weak ones
    put("goodbad", (o["Hi 20"] - o["Lo 20"]) / 2, one.where(o["Hi 20"].reindex(td).notna(), 0), .008)
    mkt = P["market"]["Mkt-RF"]
    put("fedday", mkt, pd.Series(td.isin(P["fed"]).astype(float), td))             # bought at the close before, sold at the close of the day
    n = np.zeros(len(td))
    for i in np.flatnonzero(last):
        n[i:i + 4] = 1                                                          # last trading day and the first 3 of the next month
    put("monthend", mkt, pd.Series(n, td))
    r = P["tlt"]
    t = r.index
    e = np.flatnonzero(np.r_[t.month[1:] != t.month[:-1], False])
    n = np.zeros(len(t))
    for i in e:
        n[i - 4:i + 1] = 1                                                      # the last 5 trading days
    put("bonds", r - cash.reindex(t).fillna(0), pd.Series(n, t))
    put("bondtrend", r - cash.reindex(t).fillna(0), trend(r))
    put("goldtrend", P["gld"] - cash.reindex(P["gld"].index).fillna(0), trend(P["gld"]))
    hold["MKT"], hold["QQQ"] = mkt, (P["qqq"] - cash.reindex(P["qqq"].index).fillna(0)).reindex(td).fillna(0)
    days = pd.RangeIndex(T.day(EARLY), T.day(end))
    flat = lambda d, fill: pd.DataFrame(d).set_axis(td.values.astype("datetime64[D]").astype(int)).reindex(days).pipe(lambda x: x.ffill() if fill else x).fillna(0)  # noqa: E731
    on = flat(on, True)
    return days, flat(R, False), on, flat(hold, False)


class Book:
    """Players from column 0, then the yardsticks at a constant size. Same sizing machine as rounds 4 to 7."""

    def __init__(self, a, start, end, times=1, given=None):
        self.days, R, on, hold = given or lines(a, end, times)
        R, on = R[PLAYERS].copy(), on[PLAYERS].copy()
        seen = (R != 0).cumsum() > 0
        vol = R.where(seen).rolling(365, min_periods=60).std().shift(1)
        first = pd.Series(pd.to_datetime(self.days, unit="D").day == 1, self.days)
        iv = (1 / vol.where(vol > 0)).where(first, np.nan).ffill().fillna(0)
        for c in hold:
            k = c if c in ("MKT", "QQQ") else "hold_" + c
            R[k], on[k], iv[k] = hold[c], 1.0, 1.0
        self.cols = list(R)
        self.rows = np.flatnonzero((np.asarray(self.days) >= T.day(start)) & (np.asarray(self.days) < T.day(end)))
        self.dates = pd.to_datetime(self.days[self.rows], unit="D")
        self.R, self.on = R, on
        # R already holds only the days with a position, so `on` is 1 where there is one
        self.arr = (iv.to_numpy(), (iv.to_numpy() > 0).astype(np.int64), on.to_numpy(float), R.to_numpy(float), np.zeros(len(self.cols)), np.full(len(self.cols), 2), U.CAPS)

    def idx(self, team):
        return np.array([self.cols.index(m) for m in team])

    def growth(self, teams):
        n = np.array([len(t) for t in teams])
        m = np.zeros((len(teams), n.max()), np.int64)
        for i, t in enumerate(teams):
            m[i, :n[i]] = self.idx(t)
        return V.fit_all(m, n, self.arr, self.rows)

    def curve(self, team, drop=.20, rows=None):
        rows = self.rows if rows is None else rows
        out = np.empty(len(rows))
        g, dd = V.fit(self.idx(team), self.arr, rows, drop, out)
        y = pd.Series(out, pd.to_datetime(self.days[rows], unit="D"))
        y = y.groupby(y.index.year).last()
        return dict(growth_pct=g, drop_pct=dd, total_pct=100 * (out[-1] - 1), years={int(k): round(100 * float(x), 1) for k, x in (y / y.shift().fillna(1) - 1).items()}), np.diff(np.log(np.r_[1, out]))

    def yard(self):
        return {n: np.array([V.fit(self.idx((n,)), self.arr, self.rows, g / 100, np.empty(len(self.rows)))[0] for g in V.GRID]) for n in ("MKT", "QQQ")}

    def reshuffled(self, team, other, seed=1):
        rng, n = np.random.default_rng(seed), len(self.rows)
        d = (rng.integers(0, n, (V.RUNS, n // V.BLOCK + 1))[:, :, None] + np.arange(V.BLOCK)).reshape(V.RUNS, -1)[:, :n] % n
        return V.boot(self.idx(team), self.idx((other,)), self.arr, self.rows[d])

    def total(self, m, start, end):
        k = (np.asarray(self.days) >= T.day(start)) & (np.asarray(self.days) < T.day(end))
        return float(np.log1p(self.R[m][k]).sum())

    def entries(self, m):
        x = (self.on[m] > 0).astype(int)
        return int(((x == 1) & (x.shift().fillna(0) == 0)).iloc[self.rows].sum()) / (len(self.rows) / 365.25)


def best_hold(yard, drop):
    return max(float(np.interp(drop, V.GRID, y)) for y in yard.values())


def search(B, reshuffle=True):
    b = B["main"]
    earns = [m for m in PLAYERS if B["double"].total(m, START, CUT) > 0 and B["double"].total(m, EARLY, START) >= 0]
    teams = [t for n in range(1, 6) for t in itertools.combinations(earns, n) if set(t) & set(NEW)]
    if not teams:
        return earns, pd.DataFrame(), []
    G, yard = {k: x.growth(teams) for k, x in B.items()}, {k: x.yard() for k, x in B.items()}
    D = pd.DataFrame(dict(team=teams, growth=G["main"][:, 0], drop=G["main"][:, 1]))
    D["hold"] = [best_hold(yard["main"], d) for d in D["drop"]]
    D["double"] = G["double"][:, 0]
    D["double_wins"] = [g > best_hold(yard["double"], d) for g, d in G["double"]]
    where, ahead = {frozenset(t): i for i, t in enumerate(teams)}, (D.growth > D.hold).to_numpy()
    near, mid = [], []
    for i, t in enumerate(teams):
        s = frozenset(t)
        q = [where[z] for z in [s - {x} for x in s] + [s | {y} for y in earns if y not in s] + [(s - {x}) | {y} for x in s for y in earns if y not in s] if z in where]
        near.append(ahead[q].mean() if q else 0)
        mid.append(np.median(np.r_[D.growth[i], D.growth[q]]))
    D["near"], D["mid"] = near, mid
    per = {m: b.entries(m) for m in earns}
    D["entries"] = [sum(per[m] for m in t) for t in teams]
    D["good"] = (D.growth >= 1.1 * D.hold) & (D.growth >= 10) & D.double_wins & (D.near >= .5) & (D.entries >= 12)
    locked, kept = [], []
    for i in D[D.good].sort_values(["mid", "growth"], ascending=False).index:
        t, (r, x) = teams[i], b.curve(teams[i])
        if any(len(set(t) ^ set(u)) < 2 or np.corrcoef(x, y)[0, 1] > ALIKE for u, y in kept):
            continue
        p = min(b.reshuffled(t, h) for h in ("MKT", "QQQ")) if reshuffle else 100
        if p < 80:
            continue
        kept.append((t, x))
        locked.append(dict(team=list(t), name=nice(t), **r, hold=D.hold[i], double=D.double[i], near=D.near[i], entries=D.entries[i], reshuffled=p, risk_pay=float(x.mean() / x.std() * 365.25 ** .5)))
        if len(locked) == MOST:
            break
    return earns, D, locked


def pay(x):
    return float(x.mean() / x.std() * 365.25 ** .5)


def show(d):
    return {k: (round(float(v), 2) if isinstance(v, (float, np.floating)) else v) for k, v in d.items() if k not in ("team", "name", "years", "checks")}


def run_search(a):
    given = {k: lines(a, CUT, n) for k, n in (("main", 1), ("double", 2))}
    B = {k: Book(a, START, CUT, given=g) for k, g in given.items()}
    earns, D, locked = search(B)
    b, players, groups = B["main"], {}, {}
    for m in PLAYERS:
        r, x = b.curve((m,))
        players[m] = dict(yearly_1970_1989=100 * np.expm1(b.total(m, EARLY, START) / 20), yearly_1990_2012=100 * np.expm1(b.total(m, START, CUT) / 23), growth=r["growth_pct"], drop=r["drop_pct"], entries=b.entries(m), risk_pay=pay(b.R[m].to_numpy()[b.rows]), in_pool=m in earns)
        print(f"{NAMES[m]:42s}", show(players[m]))
    print("Just holding, no rule, 1990 to 2012, at 20% drop at most:")
    for m in list(GROUPS) + ["MKT", "QQQ"]:
        k = m if m in ("MKT", "QQQ") else "hold_" + m
        v = np.cumprod(1 + b.R[k].to_numpy()[b.rows])
        groups[m] = dict(yearly_unscaled=100 * (v[-1] ** (365.25 / len(v)) - 1), worst_drop_unscaled=100 * (1 - v / np.maximum.accumulate(v)).max(), growth=b.curve((k,))[0]["growth_pct"], with_trend=None if m in ("MKT", "QQQ") else players[m]["growth"])
        print(f"  {m:14s}", show(groups[m]))
    print(f"{len(D)} teams, {int((D.growth > D.hold).sum())} ahead of holding, {int(D.good.sum())} over the bar before difference and reshuffles; fastest:", [("+".join(x.team), round(x.growth, 1), round(x.hold, 1)) for x in D.sort_values("growth", ascending=False).head(4).itertuples()])
    for x in locked:
        print("LOCKED", x["name"], show(x))
    top = D.sort_values("growth", ascending=False).head(200)
    FOUND.write_text(json.dumps(dict(plan=PLAN, years="1990 to 2012", teams=len(D), ahead_of_holding=int((D.growth > D.hold).sum()), over_the_bar=int(D.good.sum()), players=players, holding=groups, locked=locked,
                                     fastest_200=[["+".join(x.team), round(x.growth, 1), round(x.hold, 1), round(x.near, 2), round(x.entries), bool(x.good)] for x in top.itertuples()]), indent=1, default=float) + "\n")


def run_check(a):
    if CHECKED.exists():
        raise SystemExit("The kept-aside years were already opened. No second look.")
    B = {k: Book(a, CUT, END, n) for k, n in (("main", 1), ("double", 2))}
    b, old = B["main"], Book(a, START, CUT, given=lines(a, CUT))
    yard, rows = {k: x.yard() for k, x in B.items()}, []
    since = b.rows[b.days[b.rows] >= T.day(T.START)]                 # the years shared with the Bitcoin bot
    bd = pd.RangeIndex(T.day("2018-03-23"), T.day(T.END))
    bot = T.bot(a, bd, 1)[0].reindex(b.days[since]).fillna(0).to_numpy()
    z = np.ones((len(bot), 1))
    barr = (z, z.astype(np.int64), z, bot[:, None], np.zeros(1), np.zeros(1, np.int64), U.CAPS)
    for x in json.loads(FOUND.read_text())["locked"]:
        t = tuple(x["team"])
        r, line = b.curve(t)
        g2 = B["double"].growth([t])[0]
        p = min(b.reshuffled(t, h) for h in ("MKT", "QQQ"))
        years = [v for v in r["years"].values()]
        ok = dict(better_than_holding=r["growth_pct"] >= 1.1 * best_hold(yard["main"], r["drop_pct"]), double_costs=g2[0] > best_hold(yard["double"], g2[1]), reshuffled=p >= 90, years=sum(v > 0 for v in years) >= 10)
        s, sl = b.curve(t, rows=since)
        out = np.empty(len(bot))
        bg = V.fit(np.array([0]), barr, np.arange(len(bot)), max(s["drop_pct"], .01) / 100, out)[0]
        c = float(np.corrcoef(sl, np.diff(np.log(np.r_[1, out])))[0, 1])
        bots = dict(growth=s["growth_pct"], drop=s["drop_pct"], bot_at_same_drop=bg, with_bot=c, better_than_bot=bool(s["growth_pct"] >= 1.1 * bg and c <= LEAN), risk_pay=pay(sl), bot_risk_pay=pay(bot))
        ok = {k: bool(v) for k, v in ok.items()}
        rows.append(dict(name=x["name"], team=x["team"], **r, hold=best_hold(yard["main"], r["drop_pct"]), double=g2[0], reshuffled=p, good_years=sum(v > 0 for v in years), risk_pay=pay(line), size_fixed_before=V.fixed_size(b, old, t, x["drop_pct"]), since_2018=bots, checks=ok, passed=all(ok.values()), counts_as_one_of_the_teams=bool(all(ok.values()) and bots["better_than_bot"])))
        print("PASS" if all(ok.values()) else "miss", x["name"], show(rows[-1]), r["years"], [k for k, v in ok.items() if not v])
    hold = {m: b.curve(("hold_" + m if m in GROUPS else m,))[0] for m in list(GROUPS) + ["MKT", "QQQ"]}
    print("holding at 20% drop:", {k: round(v["growth_pct"], 1) for k, v in hold.items()})
    CHECKED.write_text(json.dumps(dict(years="2013 to August 2025", opened="2026-12-25", rows=rows, holding=hold), indent=1, default=float) + "\n")


def run_luck(a, seeds):
    """The same search with players that earn nothing: average gain removed over 1990 to 2012 and before, and each line shifted in time."""
    given, hits = {k: lines(a, CUT, n) for k, n in (("main", 1), ("double", 2))}, []
    for s in seeds:
        rng, B = np.random.default_rng(s), {}
        shift = {m: int(rng.integers(100, 6000)) for m in PLAYERS}
        for k, (days, R, on, hold) in given.items():
            R, on = R.copy(), on.copy()
            for m in PLAYERS:
                x = R[m].to_numpy().copy()
                q = np.flatnonzero(x)
                x[q] -= x[q].mean()
                f = q[0]                                            # only the stretch in which the player exists is turned around
                x[f:] = np.roll(x[f:], shift[m] % (len(x) - f))
                o = on[m].to_numpy().copy()
                o[f:] = np.roll(o[f:], shift[m] % (len(o) - f))
                R[m], on[m] = x, o
            B[k] = Book(a, START, CUT, given=(days, R, on, hold))
        _, D, locked = search(B)
        hits.append(len(locked))
        print("luck seed", s, len(D), int(D.good.sum()) if len(D) else 0, len(locked), flush=True)


def test(a):
    full, cut = lines(a, CUT), lines(a, "2008-06-01")
    n = len(cut[0]) - 10
    for x, y in ((full[1], cut[1]), (full[2], cut[2]), (full[3], cut[3])):
        for m in x:
            assert np.allclose(x[m].iloc[:n], y[m].iloc[:n]), f"{m} changes when the future is hidden"
    print("no look-ahead. Biggest one-day moves and share of days with a position, up to 2012:", {m: f"{100 * full[1][m].min():.1f}/{100 * full[1][m].max():.1f}% {100 * full[2][m].mean():.0f}%" for m in PLAYERS})


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    for k in ("data", "long", "coins", "exness"):
        ap.add_argument(f"--{k}", type=Path, required=True)
    for k in ("test", "search", "check"):
        ap.add_argument(f"--{k}", action="store_true")
    ap.add_argument("--luck", type=int, nargs=2)
    a = ap.parse_args()
    if a.test:
        test(a)
    if a.search:
        run_search(a)
    if a.luck:
        run_luck(a, range(*a.luck))
    if a.check:
        run_check(a)
