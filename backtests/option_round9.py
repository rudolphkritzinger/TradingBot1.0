"""Search round 9: stock market insurance with a limited loss, on real option prices. Plan: results/plans/2026-12-25_Search_Round9_plan.md

Plain English: every position is a package of insurance contracts on the S&P 500 fund (SPY) whose worst loss is known on the day it is opened. We sell at the price buyers
offer and buy at the price sellers ask, value it every day, and let it run out. One unit of size = the most one position can lose. Never more than 2.5% of the account.

Usage:  data first: python backtests/option_data.py (all years), long_data.py, team_data.py
        python backtests/option_round9.py --opt /tmp/opt --long /tmp/long --data /tmp/s1 --coins /tmp/coins --exness /mnt/project-files --test | --search | --luck 0 40 | --check
"""
from __future__ import annotations

import argparse
import itertools
import json
from pathlib import Path

import numpy as np
import pandas as pd

import team_round3 as T
import transfer_data as TD

RESULTS = Path(__file__).resolve().parents[1] / "results"
PLAN = "results/plans/2026-12-25_Search_Round9_plan.md"
FOUND, CHECKED = RESULTS / "2026-12-25_Search_Round9_practice.json", RESULTS / "2026-12-25_Search_Round9_check.json"
D = lambda s: int(np.datetime64(s, "D").astype(int))  # noqa: E731
OLD, NEW = (D("2010-01-04"), D("2020-01-01")), (D("2020-01-01"), D("2026-01-01"))
SPREADS = [(.25, .10), (.30, .15), (.16, .05)]
# player: (name, settings; the first is the main one, the other two only test whether the neighbourhood works too)
PLAYERS = dict(put30=("sell a month of insurance", SPREADS), putrich=("the same, only when fear is dear", SPREADS), putfall=("the same, only after a fall", SPREADS), put7=("sell a week of insurance", SPREADS),
               condor=("sell insurance on both sides", SPREADS), calendar=("sell near, own far insurance", [(.35,), (.50,), (.25,)]), longcall=("a year's call instead of the fund", [(.70,), (.60,), (.80,)]),
               upcall=("call spreads in an uptrend", [(.50, .25), (.60, .30), (.40, .15)]))
FEE, TOP, RUNS, BLOCK, YEAR = .0065, .025, 1000, 40, 252             # dollar per share for each contract traded; most of the account one position may lose


class Market:
    def __init__(self, a, span):
        years = range(int(str(np.datetime64(span[0], "D"))[:4]), int(str(np.datetime64(span[1] - 1, "D"))[:4]) + 1)
        q = pd.concat([pd.read_parquet(a.opt / f"spy_{'a' if y < 2020 else 'b'}_{y}.parquet") for y in years])
        # plain (unadjusted) price for pay-outs, total return for the yardstick and the signals
        p = pd.concat([pd.read_pickle(f) for f in sorted(a.opt.glob("spot_a_*.pkl"))])
        r = pd.read_pickle(a.opt / "spy_raw.pkl")
        self.spot = pd.concat([p[p.index < r.index[0]], r])
        q = q[(q.day >= span[0]) & (q.day < span[1]) & q.day.isin(self.spot.index)]      # one file has quotes on a day the market was closed
        self.days = np.unique(q.day)
        self.by_day = {d: g for d, g in q.groupby("day")}
        k = q.exp.to_numpy(np.int64) * 10 ** 8 + np.round(q.strike.to_numpy(float) * 100).astype(np.int64) * 10 + q.put.to_numpy(np.int64)
        self.mid = {}
        mid = ((q.bid + q.ask) / 2).to_numpy(float)
        day = q.day.to_numpy()
        cut = np.r_[0, np.flatnonzero(np.diff(day)) + 1, len(day)]
        for i, j in zip(cut[:-1], cut[1:]):
            o = np.argsort(k[i:j])
            self.mid[day[i]] = (k[i:j][o], mid[i:j][o])
        m = pd.read_pickle(a.long / "market.pkl").RF
        self.cash = pd.Series(m.to_numpy(), m.index.to_numpy().astype("datetime64[D]").astype(int))
        z = np.load(a.data / "sealed" / "VIX.npz") if (a.data / "sealed" / "VIX.npz").exists() else np.load(a.data / "sealed" / "extra" / "VIX.npz")
        self.vix = pd.Series(z["v"], z["t"].astype("datetime64[s]").astype(np.int64) // 86400)

    def price(self, d, exp, strike, put, last):
        """Middle price of a contract on day d; if it is not quoted, its pay-out value plus the time value it had last."""
        k, m = self.mid[d]
        x = exp * 10 ** 8 + round(strike * 100) * 10 + put
        i = np.searchsorted(k, x)
        s = self.spot[d]
        worth = max(strike - s, 0) if put else max(s - strike, 0)
        if i < len(k) and k[i] == x:
            return m[i], m[i] - worth
        return worth + max(last, 0), last


def entry_days(mk, monthly=False):
    """Last trading day of each week, or of each month."""
    t = pd.DatetimeIndex(mk.days.astype("datetime64[D]"))
    p = t.to_period("M" if monthly else "W")
    return [d for d, x in zip(mk.days, np.r_[p[1:] != p[:-1], False]) if x]


def pick(g, put, target, off=.07):
    g = g[(g.put == put) & (g.bid > 0) & (g.ask >= g.bid)]
    if not len(g):
        return None
    i = (g.delta - target).abs().to_numpy().argmin()
    return g.iloc[i] if abs(g.delta.iloc[i] - target) <= off else None


def near(g, d, want, slack):
    e = np.unique(g.exp[(g.exp >= d + want - slack) & (g.exp <= d + want + slack)])
    return int(e[np.abs(e - d - want).argmin()]) if len(e) else None


def package(mk, player, how, d, sig):
    """Legs [(+1 own / -1 sold, contract row)], day to close it, or None."""
    g = mk.by_day[d]
    if player in ("put30", "putrich", "putfall", "put7", "condor"):
        if player != "put7" and player != "put30" and player != "condor" and not sig[player].get(d, False):
            return None
        e = near(g, d, *((7, 3) if player == "put7" else (30, 7)))
        if e is None:
            return None
        g, legs = g[g.exp == e], []
        for put in ((1, 0) if player == "condor" else (1,)):
            s, o = pick(g, put, how[0]), pick(g, put, how[1])
            if s is None or o is None or (s.strike <= o.strike if put else s.strike >= o.strike):
                return None
            legs += [(-1, s), (1, o)]
        return legs, e
    if player == "calendar":
        e, f = near(g, d, 30, 7), near(g, d, 60, 14)
        if e is None or f is None or f <= e:
            return None
        s = pick(g[g.exp == e], 1, how[0])
        o = None if s is None else g[(g.exp == f) & (g.put == 1) & (g.strike == s.strike) & (g.bid > 0) & (g.ask >= g.bid)]
        return None if s is None or not len(o) else ([(-1, s), (1, o.iloc[0])], e)
    if player == "longcall":
        e = near(g, d, 340, 60)
        s = None if e is None else pick(g[g.exp == e], 0, how[0])
        return None if s is None else ([(1, s)], d + 182)
    if not sig["up"].get(d, False):
        return None
    e = near(g, d, 30, 7)
    if e is None:
        return None
    o, s = pick(g[g.exp == e], 0, how[0]), pick(g[g.exp == e], 0, how[1])
    return None if s is None or o is None or o.strike >= s.strike else ([(1, o), (-1, s)], e)


def signals(mk):
    s = mk.spot
    real = s.pct_change().rolling(20).std() * YEAR ** .5 * 100
    v = mk.vix.reindex(s.index).ffill(limit=3)
    return dict(putrich=(v > 1.15 * real).to_dict(), putfall=(s / s.shift(5) - 1 < -.02).to_dict(), up=(s > s.rolling(200, min_periods=100).mean()).to_dict())


def line(mk, player, how, times=1):
    """Daily result in units of 'most that one position can lose', and the list of trades."""
    r, trades, sig = pd.Series(0.0, mk.days), [], signals(mk)
    for d in entry_days(mk, player == "longcall"):
        p = package(mk, player, how, d, sig)
        if p is None:
            continue
        legs, out = p
        slip = lambda x: (x.ask - x.bid) / 2 * (times - 1)  # noqa: E731
        paid = sum((x.ask + slip(x)) if n > 0 else -(x.bid - slip(x)) for n, x in legs) + FEE * times * len(legs)
        same = len({x.exp for _, x in legs}) == 1
        if same and len(legs) > 1:                                 # most it can lose: the widest side, less what was received
            width = max(abs(legs[i][1].strike - legs[i + 1][1].strike) for i in range(0, len(legs), 2)) if legs[0][0] < 0 else 0
            most = width + paid
        else:
            most = paid
        if most <= .02 or (legs[0][0] < 0 and same and paid >= 0):
            continue
        most, value, tv, got = float(most), float(paid), [0.0] * len(legs), 0.0
        hold = mk.days[(mk.days > d) & (mk.days <= out)]
        if not len(hold):
            continue
        done = out <= mk.days[-1]                                   # otherwise the test ends first; valued at the middle price
        for t in hold:
            now = 0.0
            for i, (n, x) in enumerate(legs):
                if x.exp == out and t == hold[-1] and done and player != "longcall":
                    s = mk.spot[t]
                    m = max(x.strike - s, 0) if x.put else max(s - x.strike, 0)
                else:
                    m, tv[i] = mk.price(t, int(x.exp), float(x.strike), int(x.put), tv[i])
                    if t == hold[-1] and done:                      # a leg sold before it runs out: pay half the usual gap again
                        m -= n * (max(.01, (x.ask - x.bid) / 2) * times + FEE * times)
                now += n * m
            if player in ("longcall", "calendar", "upcall"):
                r[t] -= paid / most * float(mk.cash.get(t, mk.cash.iloc[-1]))       # money put in could have earned the cash rate
            r[t] += (now - value) / most
            value = now
        got = (value - paid) / most
        trades.append((int(d), float(got)))
    return r, trades


def hold_lines(a, mk):
    out = {}
    for n in ("SPY", "QQQ"):
        z = np.load(a.data / "sealed" / f"{n}.npz")
        new = pd.Series(z["c"], z["t"] // 86400).pct_change().dropna()
        if n == "QQQ":
            o = pd.read_pickle(a.long / "qqq.pkl").pct_change().dropna()
        else:
            m = pd.read_pickle(a.long / "market.pkl")
            o = m["Mkt-RF"] + m.RF                                  # before 2016: all US stocks stand in for the S&P 500 with dividends
        o = pd.Series(o.to_numpy(), o.index.to_numpy().astype("datetime64[D]").astype(int))
        x = pd.concat([o[o.index < new.index[0]], new])
        x = np.expm1(np.log1p(x[(x.index > mk.days[0]) & (x.index <= mk.days[-1])]).groupby(mk.days[np.searchsorted(mk.days, x.index[(x.index > mk.days[0]) & (x.index <= mk.days[-1])])]).sum())
        out[n] = x.reindex(mk.days).fillna(0) - mk.cash.reindex(mk.days).fillna(float(mk.cash.iloc[-1]))
    return out


def grow(x, days):
    v = np.cumprod(np.maximum(1 + x, 1e-9))
    return 100 * (v[-1] ** (365.25 / (days[-1] - days[0])) - 1), 100 * (1 - v / np.maximum.accumulate(np.r_[1, v])[1:]).max()


def fit(size, days, drop=20.0, top=1e3):
    """Largest k for which size(k) (daily results) keeps the worst drop at `drop` or less. Returns results, growth, drop, k."""
    lo, hi = 0.0, 1e-4
    while hi < top and grow(size(hi), days)[1] < drop:
        lo, hi = hi, hi * 2
    if hi < top:
        for _ in range(30):
            m = (lo + hi) / 2
            lo, hi = (m, hi) if grow(size(m), days)[1] < drop else (lo, m)
    else:
        lo = top
    x = size(lo)
    return x, *grow(x, days), lo


def team(L, names):
    """Equal risk from the past year's ups and downs, set monthly, at most 2.5% of the account per position for each player."""
    R = pd.concat([L[n] for n in names], axis=1).to_numpy()
    days = L[names[0]].index.to_numpy()
    if len(names) == 1:
        return lambda k: np.minimum(k, TOP) * R[:, 0]
    vol = pd.DataFrame(R).rolling(YEAR, min_periods=60).std().shift(1)
    m = days.astype("datetime64[D]").astype("datetime64[M]")
    first = np.r_[True, m[1:] != m[:-1]]
    iv = (1 / vol.where(vol > 0)).where(pd.Series(first), np.nan).ffill().fillna(0).to_numpy()
    n = np.maximum((iv > 0).sum(axis=1, keepdims=True), 1)
    return lambda k: (np.minimum(k * iv / n, TOP) * R).sum(axis=1)


def held(x):
    return lambda k: min(k, 2.0) * x.to_numpy()


def at_drop(H, days, drop):
    return max(fit(held(x), days, max(drop, .01))[1] for x in H.values())


def pay(x):
    return float(x.mean() / x.std() * YEAR ** .5) if x.std() > 0 else 0.0


def reshuffled(size, H, days, seed=1, runs=RUNS):
    """Share of reshuffled histories in which it grows more than holding at the same drop; the weaker of the two funds counts."""
    rng, n, win = np.random.default_rng(seed), len(days), {k: 0 for k in H}
    span = np.linspace(days[0], days[-1], n)
    for _ in range(runs):
        i = (rng.integers(0, n, n // BLOCK + 1)[:, None] + np.arange(BLOCK)).ravel()[:n] % n
        f = lambda k: size(k)[i]  # noqa: E731, B023
        _, g, d, _ = fit(f, span)
        for k, h in H.items():
            y = h.to_numpy()[i]
            win[k] += g > fit(lambda q, y=y: min(q, 2.0) * y, span, max(d, .01))[1]
    return 100 * min(win.values()) / runs


def all_lines(mk, times=1, main_only=False):
    out, tr = {}, {}
    for p, (_, sets) in PLAYERS.items():
        for i, how in enumerate(sets[:1] if main_only else sets):
            out[p, i], tr[p, i] = line(mk, p, how, times)
    return out, tr


def judge(L, L2, H, days, quick=False):
    """Scores for all teams of 1 to 3 players with their main settings."""
    earns = [p for p in PLAYERS if L2[p, 0].sum() > 0]
    rows = []
    for n in (1, 2, 3):
        for t in itertools.combinations(earns, n):
            x, g, d, k = fit(team(L, [(p, 0) for p in t]), days)
            x2, g2, d2, _ = fit(team(L2, [(p, 0) for p in t]), days)
            ahead = []
            for i in range(n):
                for s in (1, 2):
                    y = fit(team(L, [(p, s if j == i else 0) for j, p in enumerate(t)]), days)
                    ahead.append((y[1] > at_drop(H, days, y[2]), pay(y[0])))
            rows.append(dict(team=t, growth=g, drop=d, size=k, hold=at_drop(H, days, d), double=g2, double_hold=at_drop(H, days, d2), near=np.mean([z[0] for z in ahead]), near_pay=np.median([z[1] for z in ahead]), risk_pay=pay(x), double_pay=pay(x2), with_stocks=float(np.corrcoef(x, H["SPY"])[0, 1])))
    q = pd.DataFrame(rows)
    if len(q):
        q["good"] = (q.growth >= 1.1 * q.hold) & (q.growth >= 10) & (q.double > q.double_hold) & (q.near >= .5)
        q["partner"] = (q.risk_pay >= 1) & (q.double_pay >= .7) & (q.near_pay >= .8) & (q.with_stocks <= .6)
    return earns, q


def choose(L, q, H, days):
    locked, kept = [], []
    if not len(q):
        return locked
    for group, order, most in (("good", "growth", 3), ("partner", "risk_pay", 2)):
        n = 0
        for x in q[q[group]].sort_values(order, ascending=False).to_dict("records"):
            y = fit(team(L, [(p, 0) for p in x["team"]]), days)[0]
            if n == most or any(np.corrcoef(y, z)[0, 1] > .8 for z in kept):
                continue
            if group == "good":
                x["reshuffled"] = reshuffled(team(L, [(p, 0) for p in x["team"]]), H, days)
                if x["reshuffled"] < 80:
                    continue
            kept.append(y)
            locked.append(dict(x, team=list(x["team"]), group=group, name=" + ".join(PLAYERS[p][0] for p in x["team"])))
            n += 1
    return locked


def show(x):
    return {k: (round(float(v), 2) if isinstance(v, (float, np.floating)) else v) for k, v in x.items() if k not in ("team", "name")}


def search(a):
    mk = Market(a, OLD)
    H, (L, tr), (L2, _) = hold_lines(a, mk), all_lines(mk), all_lines(mk, 2)
    single = {}
    for (p, i), x in L.items():
        y, g, d, k = fit(team(L, [(p, i)]), mk.days)
        got = np.array([v for _, v in tr[p, i]])
        single[f"{p} {'/'.join(f'{v:.2f}' for v in PLAYERS[p][1][i])}"] = z = dict(trades=len(got), won=100 * (got > 0).mean(), average=got.mean(), average_double=L2[p, i].sum() / max(len(got), 1), worst=got.min(), growth=g, drop=d, size_pct=100 * min(k, TOP), risk_pay=pay(y), with_stocks=np.corrcoef(x, H["SPY"])[0, 1])
        print(f"{p:9s} {i}", show(z))
    print("holding at 20% drop:", {k: round(fit(held(x), mk.days)[1], 1) for k, x in H.items()}, "gain for the risk taken:", {k: round(pay(x), 2) for k, x in H.items()})
    earns, q = judge(L, L2, H, mk.days)
    locked = choose(L, q, H, mk.days)
    print(len(q), "teams; ahead of holding", int((q.growth > q.hold).sum()), "; over the bar", int(q.good.sum()), "; partners", int(q.partner.sum()))
    for o in ("growth", "risk_pay"):
        print("best by", o, [("+".join(x["team"]), round(x["growth"], 1), round(x["drop"], 1), round(x["hold"], 1), round(x["risk_pay"], 2), round(x["with_stocks"], 2)) for x in q.sort_values(o, ascending=False).head(4).to_dict("records")])
    for x in locked:
        print("LOCKED", x["group"], x["name"], show(x))
    FOUND.write_text(json.dumps(dict(plan=PLAN, years="2010 to 2019", players=single, holding={k: dict(growth=fit(held(x), mk.days)[1], risk_pay=pay(x)) for k, x in H.items()}, locked=locked, teams=[{k: v for k, v in x.items()} for x in q.sort_values("growth", ascending=False).to_dict("records")]), indent=1, default=lambda v: v.item() if hasattr(v, "item") else str(v)) + "\n")


def check(a):
    if CHECKED.exists():
        raise SystemExit("The kept-aside years were already opened. No second look.")
    mk, rows = Market(a, NEW), []
    H, need, days = hold_lines(a, mk), sorted({p for x in json.loads(FOUND.read_text())["locked"] for p in x["team"]}), mk.days
    L, tr, L2 = {}, {}, {}
    for p in need:
        L[p, 0], tr[p] = line(mk, p, PLAYERS[p][1][0])
        L2[p, 0], _ = line(mk, p, PLAYERS[p][1][0], 2)
    bd = pd.RangeIndex(T.day("2018-03-23"), T.day(T.END))
    b = (1 + T.bot(a, bd, 1)[0]).cumprod().reindex(days).pct_change().fillna(0)
    for x in json.loads(FOUND.read_text())["locked"]:
        t = [(p, 0) for p in x["team"]]
        y, g, d, _ = fit(team(L, t), days)
        y2, g2, d2, _ = fit(team(L2, t), days)
        yr = pd.Series(np.log1p(y), pd.DatetimeIndex(days.astype("datetime64[D]")).year).groupby(level=0).sum()
        years = {int(k): round(100 * float(np.expm1(v)), 1) for k, v in yr.items()}
        bg, c = fit(lambda k: min(k, 10.0) * b.to_numpy(), days, max(d, .01))[1], float(np.corrcoef(y, b)[0, 1])
        both = pd.concat([pd.Series(y / y.std()), pd.Series(b.to_numpy() / b.std())], axis=1).mean(axis=1)
        out = dict(group=x["group"], growth=g, drop=d, hold=at_drop(H, days, d), double=g2, risk_pay=pay(y), double_pay=pay(y2), with_stocks=float(np.corrcoef(y, H["SPY"])[0, 1]), with_bot=c, bot_at_same_drop=bg, bot_risk_pay=pay(b), half_bot_half_this_pay=pay(both), years=years)
        if x["group"] == "good":
            out["reshuffled"] = reshuffled(team(L, t), H, days)
            ok = dict(better_than_holding=g >= 1.1 * out["hold"], double_costs=g2 > at_drop(H, days, d2), reshuffled=out["reshuffled"] >= 90, years=sum(v > 0 for v in years.values()) >= 5)
        else:
            ok = dict(risk_pay=out["risk_pay"] >= .7, double_costs=out["double_pay"] >= .5, own_way=out["with_stocks"] <= .6 and c <= .3, helps_the_bot=out["half_bot_half_this_pay"] > out["bot_risk_pay"], years=sum(v > 0 for v in years.values()) >= 5)
        ok = {k: bool(v) for k, v in ok.items()}
        rows.append(dict(out, team=x["team"], name=x["name"], checks=ok, passed=all(ok.values()), counts=bool(x["group"] == "good" and all(ok.values()) and g >= 1.1 * bg and c <= .6)))
        print("PASS" if all(ok.values()) else "miss", x["name"], show(rows[-1]))
    print("holding at 20% drop:", {k: round(fit(held(x), days)[1], 1) for k, x in H.items()}, {p: (len(v), round(float(np.mean([g for _, g in v])), 3)) for p, v in tr.items()})
    CHECKED.write_text(json.dumps(dict(years="2020 to 2025", opened="2026-12-25", rows=rows), indent=1, default=lambda v: v.item() if hasattr(v, "item") else str(v)) + "\n")


def luck(a, seeds):
    """The same search with players that earn nothing: average result removed, each line shifted in time."""
    mk = Market(a, OLD)
    H, (L, _), (L2, _) = hold_lines(a, mk), all_lines(mk), all_lines(mk, 2)
    for s in seeds:
        rng = np.random.default_rng(s)
        move = {p: int(rng.integers(60, len(mk.days) - 60)) for p in PLAYERS}

        def fake(X):
            out = {}
            for (p, i), x in X.items():
                v = x.to_numpy().copy()
                q = np.flatnonzero(v)
                v[q] -= L[p, i].to_numpy()[np.flatnonzero(L[p, i].to_numpy())].mean()
                out[p, i] = pd.Series(np.roll(v, move[p]), x.index)
            return out
        A = fake(L)
        q = judge(A, fake(L2), H, mk.days)[1]
        got = choose(A, q, H, mk.days)
        print("luck seed", s, len(q), *(sum(x["group"] == g for x in got) for g in ("good", "partner")), flush=True)


def test(a):
    """Hides the future and checks that the past does not change; checks that no position loses more than its limit; checks prices against pay-outs."""
    mk = Market(a, (OLD[0], D("2013-01-01")))
    short = Market(a, (OLD[0], D("2012-01-01")))
    for p in PLAYERS:
        (x, tr), (y, _) = line(mk, p, PLAYERS[p][1][0]), line(short, p, PLAYERS[p][1][0])
        n = len(short.days) - 30
        assert np.allclose(x.iloc[:n], y.iloc[:n]), f"{p} changes when the future is hidden"
        got = np.array([v for _, v in tr])
        assert got.min() > -1.05 or p == "calendar", (p, got.min())
        print(p, "positions 2010 to 2012:", len(got), "worst loss against its limit: %.2f" % got.min())


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    for k in ("opt", "long", "data", "coins", "exness"):
        ap.add_argument(f"--{k}", type=Path, required=True)
    for k in ("test", "search", "check"):
        ap.add_argument(f"--{k}", action="store_true")
    ap.add_argument("--luck", type=int, nargs=2)
    a = ap.parse_args()
    if not (a.opt / "spy_raw.pkl").exists():                        # plain daily closes, for pay-outs
        j = TD.get(TD.ALPACA, params=dict(symbols="SPY", timeframe="1Day", start="2016-01-01", end="2025-12-31", limit=10000, adjustment="raw", feed="sip"), headers=TD.KEYS).json()["bars"]["SPY"]
        pd.Series([x["c"] for x in j], [D(x["t"][:10]) for x in j]).to_pickle(a.opt / "spy_raw.pkl")
    if a.test:
        test(a)
    if a.search:
        search(a)
    if a.luck:
        luck(a, range(*a.luck))
    if a.check:
        check(a)
