"""Search round 3: teams of ideas, and earning Bitcoin funding fees. Plan: results/plans/2026-12-25_Search_Round3_plan.md

Plain English: every idea becomes a line of daily profits and losses. Teams mix those lines by a fixed rule: each member gets the same amount of risk, measured only from
its own past. Then each team, the Bitcoin bot alone and simply holding are all sized to the same worst drop, 20%, and we ask which one grows fastest.

Usage:  data first: see backtests/team_data.py. Then, with the folder that holds the Exness Bitcoin export:
        python backtests/team_round3.py --data /tmp/s1 --coins /tmp/coins --exness /mnt/project-files --test | --search | --check
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numba as nb
import numpy as np
import pandas as pd

RESULTS = Path(__file__).resolve().parents[1] / "results"
FOUND, CHECKED = RESULTS / "2026-12-25_Search_Round3_practice.json", RESULTS / "2026-12-25_Search_Round3_check.json"
START, CUT, END = "2018-07-01", "2023-01-01", "2026-01-01"
DROP, RUNS, BLOCK = .20, 2000, 60
CAP_CARRY, CAP_CARRY_ALONE, CAP_REST = .60, .75, 2.0              # most money at work, as a share of the account
COST = {"nasdaq": .0005, "carry": .0015}                           # per change of size, per side. The others carry their costs inside
TEAMS = {"bot + Nasdaq": ("bot", "nasdaq"), "bot + Nasdaq + bonds + gold": ("bot", "nasdaq", "bonds", "gold"), "bot + funding fees": ("bot", "carry"),
         "all five": ("bot", "nasdaq", "bonds", "gold", "carry")}
WEIGHTS = ("equal risk", "half bot")
ALONE = [(c, w) for c in ("Bitcoin", "Bitcoin and ETH") for w in ("always", "only when paid")]
# with two members both weightings are the same thing, so those teams have one version each (corrected after the first practice run)
VERSIONS = [("team", t, w) for t in TEAMS for w in WEIGHTS if len(TEAMS[t]) > 2 or w == "equal risk"] + [("fees", c, w) for c, w in ALONE]
day = lambda s: int(pd.Timestamp(s).timestamp()) // 86400  # noqa: E731


def load(folder, name):
    z = np.load(folder / f"{name}.npz")
    return pd.DataFrame({k: z[k] for k in "ohlc"}, index=z["t"])


def close(d, days):
    """Last price of each UTC day."""
    return d.c.groupby(d.index // 86400).last().reindex(days).ffill()


def bot(a, days, times):
    """Daily returns of the frozen demo bot at 0.25% risk, open trades valued every day (engine of the holding test, checked against the demo rules)."""
    f = a.data / f"bot_{times}.npz"
    if not f.exists():
        import btc_hold_switch_v1 as B
        z = np.load(a.coins / "BTC.npz")
        ex = B.L.load_m1("BTC", a.exness / B.N.FILES["BTC"])
        k = ex.t < B.L.to_min(B.L.HOLDOUT)
        mk = B.Market(B.L.M1("BTC", *(q[k] for q in (ex.t, ex.o, ex.h, ex.l, ex.c, ex.spr))), B.daily(z["t"], z["c"]))
        mk.fee = mk.fee * times
        v, facts = B.yardsticks(mk, False)["bot"]
        np.savez(f, d=mk.days[mk.j0:], v=v, trades=np.array([mk.days[x[0]] for x in facts["bot"]]))
    z = np.load(f)
    v = pd.Series(z["v"], index=z["d"]).groupby(level=0).last().reindex(days).ffill()
    return v.pct_change().fillna(0), z["trades"]


def parts(a, folder, end, times=1, fee_share=1.0):
    """Daily returns per unit of size, and the size each member wants (1 or 0), on the UTC calendar."""
    days = pd.RangeIndex(day("2018-03-23"), day(end))
    cash = close(load(folder, "BIL"), days).pct_change().fillna(0)
    out, on, entries = {}, {}, {}
    out["bot"], entries["bot"] = bot(a, days, times)
    on["bot"] = pd.Series(1., days)
    # Nasdaq fund above its 200-day average. Known at the close, traded at the next close. Borrowed money costs what cash earns.
    q = load(folder, "QQQ")
    q.index //= 86400
    up = (q.c > q.c.rolling(200).mean()).astype(float).shift(2)      # today's return belongs to the decision of two closes ago
    r = q.c.pct_change()
    out["nasdaq"] = r.reindex(days).fillna(0) - cash
    on["nasdaq"] = up.reindex(days).ffill().fillna(0)
    entries["nasdaq"] = on["nasdaq"].index[on["nasdaq"].diff() > 0]
    # US bonds, last 3 trading days of the month, stop at 4 average daily moves
    b = load(folder, "TLT")
    b.index //= 86400
    m = pd.to_datetime(b.index, unit="D").month.to_numpy()
    ends = [i for i in range(len(m) - 1) if m[i] != m[i + 1]]
    x, ret, tr = np.zeros(len(b)), b.c.pct_change().to_numpy(), []
    for e in ends:
        i = e - 3
        if i < 20:
            continue
        stop = b.c.iloc[i] * (1 - 4 * np.abs(ret[i - 19:i + 1]).mean())
        tr.append(b.index[i])
        x[i + 1] -= .0002 * times
        last = b.c.iloc[i]
        for j in range(i + 1, e + 1):
            hit = b.l.iloc[j] <= stop
            px = min(b.o.iloc[j], stop) if hit else b.c.iloc[j]
            x[j] += px / last - 1
            last = px
            if hit or j == e:
                x[j] -= .0002 * times
                break
    out["bonds"] = pd.Series(x, b.index).reindex(days).fillna(0)
    out["bonds"] -= cash.where(out["bonds"] != 0, 0)
    on["bonds"], entries["bonds"] = pd.Series(1., days), np.array(tr)
    # Gold from Thursday 20:00 to Friday 19:00 UTC, stop at one average daily range
    g = load(folder, "XAUUSD")
    d = g.index // 86400
    wd = (d + 3) % 7
    k = g[wd < 5]
    rng = k.groupby(k.index // 86400).agg(h=("h", "max"), l=("l", "min"))
    atr = (rng.h - rng.l).rolling(20).mean().shift(1)
    x, tr = {}, []
    t = g.index.to_numpy()
    for thu in np.unique(d[wd == 3]):
        i, j = np.searchsorted(t, thu * 86400 + 20 * 3600), np.searchsorted(t, thu * 86400 + 43 * 3600)
        if j >= len(t) or t[i] != thu * 86400 + 20 * 3600 or t[j] != thu * 86400 + 43 * 3600 or not atr.get(thu, 0) > 0:
            continue
        e = g.o.iloc[i]
        stop, px = e - atr[thu], g.o.iloc[j]
        low = np.flatnonzero(g.l.iloc[i:j].to_numpy() <= stop)
        if len(low):
            px = min(stop, g.o.iloc[i + low[0]]) if low[0] else stop
        x[thu + 1] = px / e - 1 - .0003 * times
        tr.append(thu)
    out["gold"] = pd.Series(x).reindex(days).fillna(0)
    out["gold"] -= cash.where(out["gold"] != 0, 0)
    on["gold"], entries["gold"] = pd.Series(1., days), np.array(tr)
    # Own the coin, sell the never-ending future against it, collect the fee
    legs = {}
    for coin in ("BTC", "ETH"):
        spot, z = close(load(folder, coin), days), np.load(folder / "extra" / f"PERP_{coin}.npz")
        perp = pd.Series(z["v"], z["t"] // 86400).reindex(days)
        z = np.load(folder / "extra" / f"FUND_{coin}.npz")
        fee = pd.Series(z["v"], (z["t"] - 3600) // 86400).groupby(level=0).sum().reindex(days)
        fee = fee.where(perp.notna())
        legs[coin] = (spot.pct_change() - perp.pct_change() + fee.where(fee < 0, fee * fee_share)).fillna(0), fee, perp.notna() & perp.shift().notna()
    for name, coins in (("Bitcoin", ("BTC",)), ("Bitcoin and ETH", ("BTC", "ETH"))):
        r, fee = sum(legs[c][0] for c in coins) / len(coins), sum(legs[c][1].fillna(0) for c in coins) / len(coins)
        there = legs["BTC"][2]
        for rule in ("always", "only when paid"):
            key = "carry" if (name, rule) == ("Bitcoin and ETH", "always") else (name, rule)
            want = there if rule == "always" else there & (fee.rolling(7).mean().shift(1) > 0)
            out[key], on[key] = r, want.astype(float)
            entries[key] = on[key].index[on[key].diff() > 0]
    return days, pd.DataFrame(out), pd.DataFrame(on), entries


def sizes(R, on, members, how):
    """Equal risk: size = share / own past volatility, set on the first day of each month from days before it. Returns sizes per day (before scaling)."""
    live = R[list(members)] * on[list(members)]
    vol = live.where(on[list(members)].cummax() > 0).rolling(365, min_periods=60).std().shift(1)
    ok = vol.notna() & (vol > 0)
    share = pd.DataFrame(1.0, vol.index, vol.columns)
    if how == "half bot":
        others = ok.drop(columns="bot").sum(axis=1).clip(lower=1)
        share = share.div(others, axis=0)
        share["bot"] = 1.0
    share = share.where(ok, 0)
    share = share.div(share.sum(axis=1).replace(0, np.nan), axis=0)
    w = (share / vol).where(ok, 0).fillna(0)
    first = pd.to_datetime(w.index, unit="D").day == 1
    return w.where(pd.Series(first, w.index), np.nan).ffill().fillna(0)


@nb.njit(cache=True)
def walk(k, w, r, cost, cap_c, cap_r, carry, isbot):
    """Growth factor and worst drop of the account with every size multiplied by k, limits applied. The bot has its own hard stops, so it only counts through its risk."""
    v, top, dd = 1.0, 1.0, 0.0
    n, m = r.shape
    was = np.zeros(m)
    out = np.empty(n)
    for i in range(n):
        rest = 0.0
        for j in range(m):
            if not carry[j] and not isbot[j]:
                rest += k * w[i, j]
        f = 1.0 if rest <= cap_r else cap_r / rest
        x = 0.0
        for j in range(m):
            s = k * w[i, j]
            if carry[j]:
                s = min(s, cap_c)
            elif not isbot[j]:
                s *= f
            x += s * r[i, j] - abs(s - was[j]) * cost[j]
            was[j] = s
        v *= max(1 + x, 1e-9)
        out[i] = v
        top = max(top, v)
        dd = max(dd, 1 - v / top)
    return dd, out


def fit(w, r, cost, cap_c, carry, isbot):
    """Largest scale with a worst drop of 20% or less."""
    lo, hi = 0.0, 1.0
    while walk(hi, w, r, cost, cap_c, CAP_REST, carry, isbot)[0] < DROP and hi < 1e5:
        lo, hi = hi, hi * 2
    if hi >= 1e5:
        return hi
    for _ in range(30):
        mid = (lo + hi) / 2
        if walk(mid, w, r, cost, cap_c, CAP_REST, carry, isbot)[0] < DROP:
            lo = mid
        else:
            hi = mid
    return lo


class Line:
    """One way to run the account: sizes per day times returns per day."""

    def __init__(self, w, r, cost, carry, isbot, cap=CAP_CARRY):
        self.w, self.r, self.cost, self.carry, self.isbot, self.cap = np.ascontiguousarray(w, float), np.ascontiguousarray(r, float), np.array(cost, float), np.array(carry), np.array(isbot), cap

    def cut(self, k):
        return Line(self.w[k], self.r[k], self.cost, self.carry, self.isbot, self.cap)

    def result(self, dates=None):
        k = fit(self.w, self.r, self.cost, self.cap, self.carry, self.isbot)
        dd, v = walk(k, self.w, self.r, self.cost, self.cap, CAP_REST, self.carry, self.isbot)
        out = dict(growth_pct=100 * (v[-1] ** (365.25 / len(v)) - 1), drop_pct=100 * dd, scale=k)
        if dates is not None:
            y = pd.Series(v, dates).groupby(dates.year).last()
            out["years"] = {int(a): round(100 * float(b), 1) for a, b in (y / y.shift().fillna(1) - 1).items()}
        return out


def lines(a, folder, end, times=1, fee_share=1.0):
    days, R, on, entries = parts(a, folder, end, times, fee_share)
    out = {}
    for v in VERSIONS:
        kind, x, how = v
        if kind == "team":
            mem = TEAMS[x]
            w = sizes(R, on, mem, how) * on[list(mem)]
            out[v] = Line(w, R[list(mem)], [COST.get(m, 0) * times for m in mem], [m == "carry" for m in mem], [m == "bot" for m in mem])
        else:
            key = "carry" if (x, how) == ("Bitcoin and ETH", "always") else (x, how)
            out[v] = Line(on[[key]] * CAP_CARRY_ALONE, R[[key]], [COST["carry"] * times], [True], [False], CAP_CARRY_ALONE)
    one = lambda s, b=False: Line(np.ones((len(days), 1)), s.to_numpy()[:, None], [0], [False], [b])  # noqa: E731
    out["bot"] = one(R["bot"], True)
    out["hold Bitcoin"] = one(close(load(folder, "BTC"), days).pct_change().fillna(0))
    out["hold Nasdaq"] = one(close(load(folder, "QQQ"), days).pct_change().fillna(0))
    return days, out, entries


def boot(A, B, seed=1):
    """Share of resampled histories (blocks of 60 days, the same days for both) in which A grows more than B at the same worst drop."""
    rng, n, win = np.random.default_rng(seed), len(A.r), 0
    for _ in range(RUNS):
        k = (rng.integers(0, n, n // BLOCK + 1)[:, None] + np.arange(BLOCK)).ravel()[:n] % n
        win += A.cut(k).result()["growth_pct"] > B.cut(k).result()["growth_pct"]
    return 100 * win / RUNS


def near(v):
    return [w for w in VERSIONS if w[0] == v[0] and sum(p != q for p, q in zip(v, w)) == 1]


def study(a, folder, start, end):
    sets = {k: lines(a, folder, end, *arg) for k, arg in dict(main=(1, 1.), double=(2, 1.), half_fee=(1, .5)).items()}
    days, main, entries = sets["main"]
    rows = {}
    for v in VERSIONS + ["bot", "hold Bitcoin", "hold Nasdaq"]:
        s = max(day(start), day("2020-02-01")) if v[0] == "fees" else day(start)
        k = np.asarray(days >= s)
        dates = pd.to_datetime(days[k], unit="D")
        row = main[v].cut(k).result(dates)
        for name in ("double", "half_fee"):
            row[name] = sets[name][1][v].cut(k).result()["growth_pct"]
        if isinstance(v, tuple):
            row["bot"] = {name: sets[name][1]["bot"].cut(k).result()["growth_pct"] for name in sets}
            row["hold"] = {h: main[h].cut(k).result()["growth_pct"] for h in ("hold Bitcoin", "hold Nasdaq")}
            row["beats_bot_pct"] = boot(main[v].cut(k), main["bot"].cut(k))
            mem = TEAMS[v[1]] if v[0] == "team" else ("carry" if v[1:] == ("Bitcoin and ETH", "always") else v[1:],)
            row["entries_per_year"] = sum(int(((np.asarray(entries[m]) >= s) & (np.asarray(entries[m]) < day(end))).sum()) for m in mem) / (k.sum() / 365.25)
        rows[v] = row
    return rows


def gates(rows, v, need):
    x = rows[v]
    out = dict(better_than_bot=x["growth_pct"] >= 1.1 * x["bot"]["main"], better_than_holding=x["growth_pct"] > max(x["hold"].values()), double_costs=x["double"] > x["bot"]["double"],
               half_the_fee=x["half_fee"] > x["bot"]["half_fee"], resampled=x["beats_bot_pct"] >= need)
    if need < 90:
        out["neighbours"] = np.mean([rows[w]["growth_pct"] > rows[w]["bot"]["main"] for w in near(v)]) >= .5
        out["trades_50"] = v[0] == "fees" or x["entries_per_year"] >= 50
    else:
        out["all_years"] = min(x["years"].values()) > 0
    return {k: bool(q) for k, q in out.items()}


def tidy(x):
    if isinstance(x, dict):
        return {str(k): tidy(v) for k, v in x.items()}
    return round(float(x), 2) if isinstance(x, (float, np.floating)) else x


def show(name, x, ok=None):
    print(f"{name:62s} growth {x['growth_pct']:6.1f}% drop {x['drop_pct']:4.1f}% scale {x['scale']:7.2f} 2x {x['double']:6.1f} half fee {x['half_fee']:6.1f}", end="")
    if ok is not None:
        print(f" | bot {x['bot']['main']:.1f} hold {max(x['hold'].values()):.1f} resampled {x['beats_bot_pct']:.0f}% entries/y {x['entries_per_year']:.0f}", "PASS" if all(ok.values()) else "miss: " + ", ".join(k for k, q in ok.items() if not q), end="")
    print("  ", x["years"])


def main():
    ap = argparse.ArgumentParser()
    for k in ("data", "coins", "exness"):
        ap.add_argument(f"--{k}", type=Path, required=True)
    for k in ("test", "search", "check"):
        ap.add_argument(f"--{k}", action="store_true")
    a = ap.parse_args()
    if a.test:
        test(a)
    if a.search:
        rows = study(a, a.data / "practice", START, CUT)
        ok = {v: gates(rows, v, 80) for v in VERSIONS}
        for v, x in rows.items():
            show(" / ".join(v) if isinstance(v, tuple) else v, x, ok.get(v))
        good = [v for v in VERSIONS if all(ok[v].values())]
        mid = {v: float(np.median([rows[w]["growth_pct"] - rows[w]["bot"]["main"] for w in [v] + near(v)])) for v in VERSIONS}
        lock = [max((v for v in good if v[0] == kind), key=mid.get) for kind in ("team", "fees") if any(v[0] == kind for v in good)]
        FOUND.write_text(json.dumps(dict(plan="results/plans/2026-12-25_Search_Round3_plan.md", years=f"{START} to 2022", rows=[dict(version=" / ".join(v) if isinstance(v, tuple) else v, **tidy(x), checks=ok.get(v)) for v, x in rows.items()],
                                         locked=[list(v) for v in lock]), indent=1) + "\n")
        print("LOCKED", lock)
    if a.check:
        if CHECKED.exists():
            raise SystemExit("The kept-aside years were already opened. No second look.")
        rows = study(a, a.data / "sealed", CUT, END)
        out = []
        for v in [tuple(x) for x in json.loads(FOUND.read_text())["locked"]] + ["bot", "hold Bitcoin", "hold Nasdaq"]:
            ok = gates(rows, v, 90) if isinstance(v, tuple) else None
            show(" / ".join(v) if ok else v, rows[v], ok)
            out.append(dict(version=" / ".join(v) if ok else v, **tidy(rows[v]), checks=ok))
        CHECKED.write_text(json.dumps(dict(years="2023 to 2025", opened="2026-12-25", rows=out), indent=1) + "\n")


def test(a):
    """Checks that print no team result: nothing looks ahead, the sums are right, and the members match the earlier reports."""
    r = np.full((400, 1), .001)
    dd, v = walk(1.0, np.ones((400, 1)), r, np.zeros(1), 1., 2., np.array([False]), np.array([True]))
    assert dd == 0 and abs(v[-1] - 1.001 ** 400) < 1e-9
    r[200] = -.5
    L = Line(np.ones((400, 1)), r, [0], [False], [True])
    assert abs(L.result()["scale"] - .4) < .01, "a 50% loss is scaled to a 20% drop"
    full, cut = parts(a, a.data / "practice", CUT), parts(a, a.data / "practice", "2021-06-01")
    n = len(cut[0]) - 10
    for x, y in ((full[1], cut[1]), (full[2], cut[2])):
        assert np.allclose(x.iloc[:n], y.iloc[:n]), "daily lines change when the future is hidden"
    for t in TEAMS.values():
        assert np.allclose(sizes(full[1], full[2], t, WEIGHTS[0]).iloc[:n], sizes(cut[1], cut[2], t, WEIGHTS[0]).iloc[:n]), "sizes look ahead"
    print("no look-ahead. Entries up to 2022:", {str(k): len(v) for k, v in full[3].items()})


if __name__ == "__main__":
    main()
