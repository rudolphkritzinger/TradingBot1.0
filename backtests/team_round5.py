"""Search round 5: teams without the Bitcoin and ETH bots. Plan: results/plans/2026-12-25_Search_Round5_plan.md

Plain English: rounds 3 and 4 found teams that all lean on the Bitcoin bot. This round leaves both coin bots out, adds seven players from the US fund market, and
tries every team of 3 to 6. A team, the bot and holding are always compared at the same worst drop: 20%, or less if the team can't get there within the limits.

Usage:  data first: round 4's, plus: python backtests/team_data5.py --out /tmp/s1
        python backtests/team_round5.py --data /tmp/s1 --coins /tmp/coins --exness /mnt/project-files --test | --search | --luck 0 40 | --check
"""
from __future__ import annotations

import argparse
import itertools
import json
from pathlib import Path

import numba as nb
import numpy as np
import pandas as pd

import team_round3 as T
import team_round4 as U

RESULTS = Path(__file__).resolve().parents[1] / "results"
FOUND, CHECKED = RESULTS / "2026-12-25_Search_Round5_practice.json", RESULTS / "2026-12-25_Search_Round5_check.json"
OLD = "nasdaq bonds goldtrend bondtrend rotation dips carry altfees coinhold".split()
NEW = "volprem sectors fivefunds credit lowbeta overnight balanced".split()
NAMES = {**U.NAMES, "volprem": "fear premium", "sectors": "strongest sectors", "fivefunds": "five funds in uptrends", "credit": "company bonds in uptrends", "lowbeta": "calm against wild stocks",
         "overnight": "S&P 500 overnight", "balanced": "balanced holding"}
SECTORS = "XLK XLF XLE XLV XLI XLY XLP XLU XLB".split()
TEAMS_BEFORE = [U.FIVE, ("bot", "eth", "nasdaq", "carry", "coinhold"), ("bot", "eth", "altfees", "coinhold", "goldtrend"), ("bot", "eth", "carry", "altfees", "dips")]
FUND, LEAN, COINS, ALIKE, MOST, RUNS, BLOCK = .0002, .30, .60, .80, 5, 1000, 60
GRID = np.r_[np.arange(.25, 5, .25), np.arange(5, 20.1, .5)]        # worst drops at which the bot and holding are sized, in %


def pool(a, folder, end, times=1, fee_share=1.0):
    days, R4, on4, ent = U_POOL(a, folder, end, times, fee_share)
    R, on = {k: R4[k] for k in ["bot", "eth"] + OLD}, {k: on4[k] for k in ["bot", "eth"] + OLD}
    for k in ("bonds", "dips", "rotation", "coinhold"):               # the money limit counts only the days with an open position
        on[k] = (R[k] != 0).astype(float)
    ent = {k: ent[k] for k in R}
    ones = pd.Series(1.0, days)
    wide = range(T.day("2016-01-04"), T.day(end))
    px = lambda s: T.close(T.load(folder, s), wide)  # noqa: E731
    starts = lambda s: s.index[(s > 0) & ~(s.shift().fillna(0) > 0)]  # noqa: E731
    bil = px("BIL").pct_change().fillna(0)
    raw = lambda s: (lambda d: d.set_axis(d.index // 86400))(T.load(folder, s))  # noqa: E731   trading days only
    up200 = lambda s: (raw(s).c > raw(s).c.rolling(200).mean()).astype(float)  # noqa: E731
    dates = pd.to_datetime(pd.RangeIndex(wide.start, wide.stop), unit="D")
    monthend = pd.Series(np.r_[dates.month[1:] != dates.month[:-1], False], wide)

    def funds(w, names, name):
        """Weights known at a close and used from the next close on; borrowed or idle money at the cash rate."""
        c = pd.concat({s: px(s) for s in names}, axis=1).pct_change().fillna(0)
        w = w.shift(2).fillna(0)
        r = (w * c.sub(bil, axis=0)).sum(axis=1) - U.turnover(w) * FUND * times
        R[name], on[name] = r.reindex(days).fillna(0), (w.abs().sum(axis=1) > 0).astype(float).reindex(days).fillna(0)
        ent[name] = np.concatenate([starts(w[s].abs()) for s in w])

    # short VIX futures through a fund, while the fear gauge stands above the ups and downs of the past 20 days
    z = np.load(folder / "extra" / "VIX.npz")
    vix = pd.Series(z["v"], (z["t"].astype("datetime64[s]").astype(np.int64)) // 86400)
    real = raw("SPY").c.pct_change().rolling(20).std() * 252 ** .5 * 100
    w = (vix.reindex(real.index).ffill(limit=3) > real).astype(float).reindex(wide).ffill().fillna(0)
    funds(w.to_frame("SVXY"), ["SVXY"], "volprem")
    # the 3 strongest of 9 US sectors over 12 months, each only if it beat cash, monthly
    y = pd.concat({s: px(s).pct_change(365) for s in SECTORS}, axis=1)
    hurdle = px("BIL").pct_change(365)
    w = ((y.rank(axis=1, ascending=False) <= 3) & y.gt(hurdle, axis=0)).astype(float) / 3
    funds(w.where(monthend, np.nan).ffill().fillna(0), SECTORS, "sectors")
    # US stocks, foreign stocks, government bonds, property and raw materials: a fifth each, only above the 200-day average, monthly
    five = ["SPY", "EFA", "IEF", "VNQ", "DBC"]
    w = pd.concat({s: up200(s).reindex(wide).ffill() for s in five}, axis=1) / 5
    funds(w.where(monthend, np.nan).ffill().fillna(0), five, "fivefunds")
    funds(up200("HYG").reindex(wide).ffill().fillna(0).to_frame("HYG"), ["HYG"], "credit")
    # buy the calmest S&P 500 stocks, sell the wildest, sized so that the market's own move cancels out, monthly
    r = pd.concat({s: raw(s).c.pct_change() for s in ("SPLV", "SPHB", "SPY")}, axis=1)
    beta = pd.concat({s: r[s].rolling(252).cov(r.SPY) / r.SPY.rolling(252).var() for s in ("SPLV", "SPHB")}, axis=1)
    w = 1 / beta
    w = w.div(w.sum(axis=1), axis=0) * [1, -1]
    funds(w.reindex(wide).ffill().where(monthend, np.nan).ffill().fillna(0), ["SPLV", "SPHB"], "lowbeta")
    R["lowbeta"] = R["lowbeta"] - on["lowbeta"] * .005 / 365        # borrowing the shares
    # own the S&P 500 only from the close to the next open
    d = raw("SPY")
    R["overnight"] = (d.o / d.c.shift() - 1 - .0001 * times).reindex(days).fillna(0) - bil.reindex(days).fillna(0)
    on["overnight"], ent["overnight"] = ones, d.index.to_numpy()[1:]
    # S&P 500, long US bonds and gold, quiet ones get more, monthly
    three = ["SPY", "TLT", "GLD"]
    w = 1 / pd.concat({s: raw(s).c.pct_change().rolling(60).std() for s in three}, axis=1)
    w = w.div(w.sum(axis=1), axis=0).reindex(wide).ffill()
    funds(w.where(monthend, np.nan).ffill().fillna(0), three, "balanced")
    return days, pd.DataFrame(R), pd.DataFrame(on), ent


U_POOL = U.pool


@nb.njit(cache=True)
def fit(idx, arr, rows, target, out):
    """Largest size with a worst drop of `target` or less, within the limits. Leaves the account in `out`. Returns growth per year and worst drop in %."""
    iv, have, on, r, cost, kind, caps = arr
    lo, hi = 0.0, .0005
    while U.run(hi, idx, iv, have, on, r, cost, kind, caps, rows, out) < target:
        lo, hi = hi, hi * 2
        if hi > 1e4:
            lo = hi
            break
    if hi <= 1e4:
        for _ in range(22):
            mid = (lo + hi) / 2
            if U.run(mid, idx, iv, have, on, r, cost, kind, caps, rows, out) < target:
                lo = mid
            else:
                hi = mid
    dd = U.run(lo, idx, iv, have, on, r, cost, kind, caps, rows, out)
    return 100 * (out[-1] ** (365.25 / len(rows)) - 1), 100 * dd


@nb.njit(parallel=True, cache=True)
def fit_all(teams, n, arr, rows):
    g = np.empty((len(teams), 2))
    for t in nb.prange(len(teams)):
        g[t] = fit(teams[t, :n[t]], arr, rows, .20, np.empty(len(rows)))
    return g


@nb.njit(parallel=True, cache=True)
def boot(idx, bot, arr, draws):
    """Share of reshuffled histories in which the team grows more than the bot at the team's own worst drop."""
    win = np.zeros(len(draws))
    for d in nb.prange(len(draws)):
        out = np.empty(draws.shape[1])
        g, dd = fit(idx, arr, draws[d], .20, out)
        win[d] = g > fit(bot, arr, draws[d], max(dd, .01) / 100, out)[0]
    return 100 * win.mean()


class Book(U.Book):
    def growth(self, teams):
        n = np.array([len(t) for t in teams])
        m = np.zeros((len(teams), n.max()), np.int64)
        for i, t in enumerate(teams):
            m[i, :n[i]] = self.idx(t)
        return fit_all(m, n, self.arr, self.rows)

    def curve(self, team, drop=.20):
        out = np.empty(len(self.rows))
        g, dd = fit(self.idx(team), self.arr, self.rows, drop, out)
        y = pd.Series(out, self.dates).groupby(self.dates.year).last()
        return dict(growth_pct=g, drop_pct=dd, total_pct=100 * (out[-1] - 1), years={int(k): round(100 * float(x), 1) for k, x in (y / y.shift().fillna(1) - 1).items()}), np.diff(np.log(np.r_[1, out]))

    def yardsticks(self):
        """Growth of the bot and of holding at each worst drop on the grid."""
        return {n: np.array([fit(self.idx((c,)), self.arr, self.rows, g / 100, np.empty(len(self.rows)))[0] for g in GRID]) for n, c in (("bot", "BOT"), ("hold Bitcoin", "BTC"), ("hold Nasdaq", "QQQ"))}

    def reshuffled(self, team, seed=1):
        rng, n = np.random.default_rng(seed), len(self.rows)
        d = (rng.integers(0, n, (RUNS, n // BLOCK + 1))[:, :, None] + np.arange(BLOCK)).reshape(RUNS, -1)[:, :n] % n
        return boot(self.idx(team), self.idx(("BOT",)), self.arr, self.rows[d])


CASES = dict(main=(1, 1.), double=(2, 1.), half_fee=(1, .5))


def books(a, folder, start, end, fake=None):
    keep, U.pool = U.pool, pool if fake is None else fake
    try:
        return {k: Book(a, folder, start, end, *x) for k, x in CASES.items()}
    finally:
        U.pool = keep


def before(a, folder, start, end):
    """Daily results of the four teams found earlier, with round 4's own rules."""
    b = U.Book(a, folder, start, end)
    return [(t, b.line(t)[1]) for t in TEAMS_BEFORE], b.growth([U.FIVE])[0]


def search(B, earlier, five, players=None, sizes=range(3, 7), fits=lambda t: len(set(t) & set(NEW)) >= 2, lean=LEAN, groups=(1, 2), also=None):
    """`also`: one more test for a team, on top of the plan's bar (round 6 uses it for the team without its bot)."""
    PLAYERS = players or OLD + NEW
    solo = {m: {k: float(np.log1p(b.arr[3][b.rows, b.cols.index(m)] * b.arr[2][b.rows, b.cols.index(m)]).sum()) for k, b in B.items()} for m in PLAYERS}
    earns = [m for m in PLAYERS if solo[m]["double"] > 0]
    teams = [t for n in sizes for t in itertools.combinations(earns, n) if fits(t)]
    if not teams:
        return solo, pd.DataFrame(), [], {}
    yard = {k: b.yardsticks() for k, b in B.items()}
    at = lambda k, n, d: np.interp(d, GRID, yard[k][n])  # noqa: E731
    b, G = B["main"], B["main"].growth(teams)
    D = pd.DataFrame(dict(team=teams, growth=G[:, 0], drop=G[:, 1]))
    D["bot"], D["hold"] = at("main", "bot", D["drop"]), np.maximum(at("main", "hold Bitcoin", D["drop"]), at("main", "hold Nasdaq", D["drop"]))
    edge = (D.growth / D.bot.clip(lower=.1)).to_numpy()
    where = {frozenset(t): i for i, t in enumerate(teams)}
    per = {m: b.entries(m) for m in earns}
    D["entries"] = [sum(per[m] for m in t) for t in teams]
    D["group"] = np.where(D.growth >= .9 * five, 1, np.where(D.growth >= 20, 2, 0))
    ok = np.flatnonzero((D.group > 0) & (D.growth >= 1.1 * D.bot) & (D.growth > D.hold) & (D.entries >= 50))
    D["near"], D["mid"], D["good"], D["double"], D["half_fee"] = 0.0, 0.0, False, np.nan, np.nan
    if len(ok):
        for k in ("double", "half_fee"):
            g = B[k].growth([teams[i] for i in ok])
            D.loc[ok, k], D.loc[ok, k + "_wins"] = g[:, 0], g[:, 0] > at(k, "bot", g[:, 1])
        for i in ok:
            s = frozenset(teams[i])
            near = [s - {x} for x in s] + [s | {y} for y in earns if y not in s] + [(s - {x}) | {y} for x in s for y in earns if y not in s]
            q = np.array([where[z] for z in near if z in where])
            D.loc[i, "near"], D.loc[i, "mid"] = (edge[q] > 1).mean(), np.median(np.r_[D.growth[i], D.growth[q]])
        D["good"] = D.index.isin(ok) & (D.near >= .5) & (D.double_wins == True) & (D.half_fee_wins == True)  # noqa: E712
    bot, btc = b.curve(("BOT",))[1], b.curve(("BTC",))[1]
    locked, lines = [], list(earlier)
    for group in groups:
        n = 0
        for i in D[D.good & (D.group == group)].sort_values(["mid", "growth"], ascending=False).index:
            t, x = teams[i], b.curve(teams[i])[1]
            c = lambda y: np.corrcoef(x, y)[0, 1]  # noqa: E731
            if (also and not also(b, t, x)) or c(bot) > lean or c(btc) > COINS or any(len(set(t) - set(u)) < 2 or c(y) > ALIKE for u, y in lines):
                continue
            p = b.reshuffled(t)
            if p < 80:
                continue
            locked.append(dict(team=list(t), name=nice(t), group=group, reshuffled=p, with_bot=c(bot), with_bitcoin=c(btc), most_alike=max(c(y) for _, y in lines)))
            lines.append((t, x))
            n += 1
            if n == MOST:
                break
    return solo, D, locked, yard


def nice(t):
    return " + ".join(NAMES[m] for m in t)


def main():
    ap = argparse.ArgumentParser()
    for k in ("data", "coins", "exness"):
        ap.add_argument(f"--{k}", type=Path, required=True)
    for k in ("test", "search", "check"):
        ap.add_argument(f"--{k}", action="store_true")
    ap.add_argument("--luck", type=int, nargs=2, help="first seed and last seed + 1; the plan uses 0 40, in parts if you like")
    a = ap.parse_args()
    if a.test:
        test(a)
    if a.search:
        F = a.data / "practice"
        earlier, five = before(a, F, T.START, T.CUT)
        B = books(a, F, T.START, T.CUT)
        solo, D, locked, yard = search(B, earlier, five)
        b = B["main"]
        bot = b.curve(("BOT",))[1]
        players = {}
        for m in OLD + NEW:
            x, y = b.curve((m,))
            players[m] = dict(total=100 * np.expm1(solo[m]["main"]), total_double_costs=100 * np.expm1(solo[m]["double"]), entries=b.entries(m), growth_at_limit=x["growth_pct"], drop_at_limit=x["drop_pct"], with_bot=np.corrcoef(bot, y)[0, 1])
            print(f"{NAMES[m]:28s}", {k: round(v, 2) for k, v in players[m].items()})
        print(f"team of five {five:.1f}; {len(D)} teams; grow 1.1 times the bot at the same drop: {int((D.growth >= 1.1 * D.bot).sum())}; group 1 size of growth: {int((D.group == 1).sum())}, group 2: {int((D.group == 2).sum())}; over the bar: {D[D.good].group.value_counts().to_dict()}; fastest: {D.growth.max():.1f}%")
        for x in locked:
            d = D[D.team == tuple(x["team"])].iloc[0]
            x.update(b.curve(tuple(x["team"]))[0], bot=d.bot, hold=d.hold, double=d.double, half_fee=d.half_fee, near=d.near, entries=d.entries)
            print("LOCKED", x["group"], x["name"], {k: (round(v, 2) if isinstance(v, float) else v) for k, v in x.items() if k not in ("team", "name", "group")})
        top = D.sort_values("growth", ascending=False).head(300)
        FOUND.write_text(json.dumps(dict(plan="results/plans/2026-12-25_Search_Round5_plan.md", years=f"{T.START} to 2022", team_of_five=five, teams=len(D), over_the_bar={int(k): int(v) for k, v in D[D.good].group.value_counts().items()}, players=players, locked=locked,
                                         fastest_300=[["+".join(x.team), round(x.growth, 1), round(x.drop, 1), round(x.bot, 1), round(x.hold, 1), round(x.entries), bool(x.good)] for x in top[["team", "growth", "drop", "bot", "hold", "entries", "good"]].rename(columns={"drop": "drop"}).itertuples()]), indent=1, default=float) + "\n")
    if a.luck:
        luck(a, range(*a.luck))
    if a.check:
        if CHECKED.exists():
            raise SystemExit("The kept-aside years were already opened. No second look.")
        locked = json.loads(FOUND.read_text())["locked"]
        F = a.data / "sealed"
        earlier, five = before(a, F, T.CUT, T.END)
        B, old = books(a, F, T.CUT, T.END), books(a, F, T.START, T.CUT)["main"]
        b = B["main"]
        yard, bot, rows = {k: x.yardsticks() for k, x in B.items()}, b.curve(("BOT",))[1], []
        for x in locked:
            t = tuple(x["team"])
            r, line = b.curve(t)
            other = {k: B[k].growth([t])[0] for k in ("double", "half_fee")}
            at = lambda k, n, d: float(np.interp(d, GRID, yard[k][n]))  # noqa: E731
            p, d = b.reshuffled(t), r["drop_pct"]
            hold = max(at("main", "hold Bitcoin", d), at("main", "hold Nasdaq", d))
            ok = dict(better_than_bot=r["growth_pct"] >= 1.1 * at("main", "bot", d), better_than_holding=r["growth_pct"] > hold, double_costs=other["double"][0] > at("double", "bot", other["double"][1]),
                      half_the_fee=other["half_fee"][0] > at("half_fee", "bot", other["half_fee"][1]), reshuffled=p >= 90, all_years=min(r["years"].values()) > 0, leans_little=np.corrcoef(line, bot)[0, 1] <= LEAN)
            ok = {k: bool(v) for k, v in ok.items()}
            fixed = fixed_size(b, old, t, x["drop_pct"])
            rows.append(dict(name=x["name"], team=x["team"], group=x["group"], **r, bot=at("main", "bot", d), hold=hold, double=other["double"][0], half_fee=other["half_fee"][0], reshuffled=p, with_bot=np.corrcoef(line, bot)[0, 1], size_fixed_before=fixed, checks=ok,
                             passed=all(ok.values()), as_good_as_five=bool(r["growth_pct"] >= .9 * five)))
            print("PASS" if all(ok.values()) else "miss", {k: (round(v, 2) if isinstance(v, float) else v) for k, v in rows[-1].items() if k not in ("team", "checks")}, [k for k, v in ok.items() if not v])
        print("team of five in these years:", round(five, 1))
        CHECKED.write_text(json.dumps(dict(years="2023 to 2025", opened="2026-12-25", team_of_five=five, rows=rows), indent=1, default=float) + "\n")


def fixed_size(b, old, team, drop):
    """The result in the new years with the size that gave `drop` on the old prices."""
    lo, hi, out = 0.0, 2e4, np.empty(len(old.rows))
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if 100 * U.run(mid, old.idx(team), *old.arr, old.rows, out) < min(drop, 19.999) - 1e-9 else (lo, mid)
    out = np.empty(len(b.rows))
    dd = U.run(lo, b.idx(team), *b.arr, b.rows, out)
    return dict(growth_pct=100 * (out[-1] ** (365.25 / len(out)) - 1), drop_pct=100 * dd, total_pct=100 * (out[-1] - 1))


def luck(a, seeds, how=search, players=None):
    """The same search with players that earn nothing: each line but the Bitcoin bot loses its average gain and is shifted in time."""
    F, PL = a.data / "practice", [m for m in players or OLD + NEW if m != "bot"]
    earlier, five = before(a, F, T.START, T.CUT)
    real, n = {x: pool(a, F, T.CUT, *x) for x in CASES.values()}, []
    for s in seeds:
        rng = np.random.default_rng(s)
        shift = {m: int(rng.integers(100, 1200)) for m in PL}

        def fake(a, folder, end, times=1, fee_share=1.0):
            days, R, on, ent = real[times, fee_share]
            R = R.copy()
            for m in PL:
                x = (R[m] * on[m]).to_numpy().copy()
                k = np.flatnonzero(x != 0)
                x[k] -= x[k].mean()
                R[m] = np.roll(x, shift[m])
            o = on.copy()
            o[PL] = (R[PL] != 0).astype(float)
            return days, R, o, ent
        got = how(books(a, F, T.START, T.CUT, fake), earlier, five)
        n.append((len(got[1]), int(got[1].good.sum()) if len(got[1]) else 0, len(got[2])))
        print("luck seed", s, *n[-1], flush=True)


def test(a):
    F = a.data / "practice"
    full, cut = pool(a, F, T.CUT), pool(a, F, "2021-06-01")
    n = len(cut[0]) - 10
    for x, y in ((full[1], cut[1]), (full[2], cut[2])):
        for m in x:
            assert np.allclose(x[m].iloc[:n], y[m].iloc[:n]), f"{m} changes when the future is hidden"
    earlier, five = before(a, F, T.START, T.CUT)
    b = books(a, F, T.START, T.CUT)["main"]
    assert abs(five - 44.63) < .02 and abs(b.curve(("BOT",))[0]["growth_pct"] - 32.51) < .1
    print("no look-ahead; bot and team of five as before. Biggest one-day moves and days with a position:", {m: f"{100 * full[1][m].min():.1f}/{100 * full[1][m].max():.1f}% {100 * full[2][m].mean():.0f}%" for m in OLD + NEW})


if __name__ == "__main__":
    main()
