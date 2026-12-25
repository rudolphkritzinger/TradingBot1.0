"""Search round 14: raw materials and currencies against each other, 1990 to March 2024. Plan: results/plans/2026-12-25_Search_Round14_plan.md

Plain English: each player owns a third of the markets and sells another third, with equal risk per market, so the general direction matters little.

Usage:  git clone --depth 1 https://github.com/robcarver17/pysystemtrade   (commit bbf5cf8)
        python -I backtests/futures_round14.py --futures <pysystemtrade>/data/futures --bot /tmp/s1/bot_1.npz --test | --search | --luck 0 40 | --check
"""
from __future__ import annotations

import argparse
import itertools
import json
from pathlib import Path

import numpy as np
import pandas as pd

RESULTS = Path(__file__).resolve().parents[1] / "results"
PLAN = "results/plans/2026-12-25_Search_Round14_plan.md"
FOUND, CHECKED = RESULTS / "2026-12-25_Search_Round14_practice.json", RESULTS / "2026-12-25_Search_Round14_check.json"
OLD, NEW = ("1990-01-01", "2009-12-31"), ("2010-01-01", "2024-03-28")
RAW = "SUGAR11 SOYOIL COCOA COTTON2 SOYMEAL LIVECOW CORN WHEAT LEANHOG FEEDCOW SOYBEAN REDWHEAT COFFEE OJ SILVER PLAT GOLD PALLAD COPPER HEATOIL GASOILINE GASOIL CRUDE_W BRENT_W GAS_US".split()
MONEY = "CAD CHF GBP JPY AUD EUR MXP NZD NOK SEK ZAR BRE".split()
PLAYERS = dict(scarce=("scarce against plentiful materials", RAW, (250, 120, 375)), strong=("strong against weak materials", RAW, (250, 120, 375)), tight=("tightening against loosening materials", RAW, (250, 120, 375)),
               calm=("calm-tailed against lottery-like materials", RAW, (250, 120, 375)), cheap=("cheap against expensive materials", RAW, (5, 4, 6)), rates=("high against low interest currencies", MONEY, (60, 20, 120)),
               fxcheap=("cheap against expensive currencies", MONEY, (5, 4, 6)))
YEAR, LEAST, TOP = 261, 6, 20.0
OPENED, EXTRA = "2026-12-25", None                                  # EXTRA: more lines for the check of a partner, given by a later round
STAR, PARTNER, CHECK = 0.0, (.7, .5, .5), (.5, .35)                    # gain for the risk: a star; a partner, at double costs, middle neighbour; the check, at double costs


def months(c):
    c = pd.to_numeric(c, errors="coerce")
    return c // 10000 * 12 + c // 100 % 100


class Markets:
    def __init__(self, folder, span, hide=None):
        end = pd.Timestamp(hide or span[1])
        half = pd.read_csv(folder / "csvconfig" / "spreadcosts.csv").set_index("Instrument").iloc[:, 0]
        got = {k: {} for k in ("p", "r", "gap", "other", "roll")}
        for s in RAW + MONEY + ["SP500"]:
            m = pd.read_csv(folder / "multiple_prices_csv" / f"{s}.csv")
            m.index = pd.to_datetime(m.DATETIME).dt.normalize()
            m = m[m.PRICE.notna()].groupby(level=0).last()
            a = pd.read_csv(folder / "adjusted_prices_csv" / f"{s}.csv")
            a.index = pd.to_datetime(a.iloc[:, 0]).dt.normalize()
            a = pd.to_numeric(a.iloc[:, 1], errors="coerce").dropna().groupby(level=0).last()
            m = m[(m.index <= end) & (m.index.dayofweek < 5)]
            a = a.reindex(m.index).ffill()
            r = a.diff() / m.PRICE.shift().abs()
            n = months(m.CARRY_CONTRACT) - months(m.PRICE_CONTRACT)       # above 0: the other month is delivered later
            gap = np.where(n > 0, m.PRICE - m.CARRY, m.CARRY - m.PRICE) / m.PRICE.abs() * 12 / n.abs().where(n != 0)
            same = (m.CARRY_CONTRACT == m.CARRY_CONTRACT.shift()) & (m.PRICE_CONTRACT == m.PRICE_CONTRACT.shift())
            near_wins = (m.PRICE.pct_change(fill_method=None) - m.CARRY.pct_change(fill_method=None)) * np.sign(n)
            got["p"][s], got["r"][s], got["gap"][s] = m.PRICE, r, pd.Series(gap, m.index)
            got["other"][s], got["roll"][s] = near_wins.where(same), (m.PRICE_CONTRACT != m.PRICE_CONTRACT.shift()).astype(float)
        self.days = pd.bdate_range("1970-01-01", end)
        t = {k: pd.DataFrame(v).reindex(self.days) for k, v in got.items()}
        self.r, self.gap, self.other, self.roll = t["r"], t["gap"], t["other"], t["roll"].fillna(0)
        self.live = t["p"].notna().rolling(10, min_periods=1).max() > 0
        self.vol = self.r.rolling(60, min_periods=40).std()
        self.cost = 2 * half.reindex(self.r.columns).abs() / t["p"].abs().ffill()     # half the spread, doubled, as a share of the price
        self.lo = int(self.days.searchsorted(pd.Timestamp(span[0])))

    def score(self, player, n):
        names = PLAYERS[player][1]
        r = self.r[names]
        need = lambda k: int(k * .8)  # noqa: E731
        if player in ("scarce", "rates"):
            return self.gap[names].rolling(n, min_periods=need(n)).mean()
        if player == "strong":
            return r.rolling(n, min_periods=need(n)).sum()
        if player == "tight":
            return self.other[names].rolling(n, min_periods=int(n * .6)).sum()
        if player == "calm":
            return -r.rolling(n, min_periods=need(n)).skew()
        return -r.shift(250).rolling((n - 1) * 250, min_periods=need((n - 1) * 250)).sum()

    def line(self, player, n, times=1):
        names = PLAYERS[player][1]
        s = self.score(player, n).where(self.live[names] & (self.vol[names] > 0))
        k, c = s.rank(axis=1, method="first"), s.notna().sum(axis=1)
        third = (c / 3).round()
        w = k.gt(c - third, axis=0).astype(float) - k.le(third, axis=0).astype(float)
        w = w.where(s.notna(), 0) / self.vol[names]
        w = w.replace([np.inf, -np.inf], 0).fillna(0)
        up, down = w.clip(lower=0).sum(axis=1), -w.clip(upper=0).sum(axis=1)
        w = (w.clip(lower=0).div(up.where(up > 0), axis=0).fillna(0) + w.clip(upper=0).div(down.where(down > 0), axis=0).fillna(0)).where(c >= LEAST, 0)
        w = w.where(pd.Series(self.days.dayofweek == 4, self.days), np.nan).ffill().fillna(0)
        held = w.shift(2).fillna(0)                                 # decided at Friday's close, traded at the next close, earning from the day after
        trade = held.diff().abs().fillna(0) + 2 * self.roll[names] * held.abs()
        x = (held * self.r[names].fillna(0)).sum(axis=1) - (trade * self.cost[names].fillna(0)).sum(axis=1) * times
        return x.iloc[self.lo:], float(trade.iloc[self.lo:].sum(axis=1).mean() * YEAR)


def pay(x):
    x = np.asarray(x)
    return float(x.mean() / x.std() * YEAR ** .5) if x.std() > 0 else 0.0


def fit(x, target=.20):
    """Size for a 20% worst drop, and the yearly growth at that size."""
    x, lo, hi = np.asarray(x), 0.0, TOP
    drop = lambda k: (lambda v: (1 - v / np.maximum(np.maximum.accumulate(v), 1)).max())(np.cumprod(np.maximum(1 + k * x, 1e-9)))  # noqa: E731
    for _ in range(40):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if drop(mid) < target else (lo, mid)
    return 100 * (np.prod(1 + lo * x) ** (YEAR / len(x)) - 1), 100 * drop(lo), lo


def team(L, names):
    R = pd.concat([L[n] for n in names], axis=1).set_axis(range(len(names)), axis=1)
    if len(names) == 1:
        return R[0]
    v = 1 / R.rolling(YEAR, min_periods=60).std().shift(1)
    v = v.replace(np.inf, np.nan).where(pd.Series(R.index.month, R.index).diff() != 0).ffill()
    v = v.fillna(1.0).where(v.notna().any(axis=1), 1.0)
    return (R * v.div(v.sum(axis=1), axis=0)).sum(axis=1)


def years(x):
    return {int(y): round(100 * float(np.prod(1 + g) - 1), 1) for y, g in x.groupby(x.index.year)}


def judge(L, L2, sp):
    """Every team of 1 to 4 players that earn alone at double costs, main settings; then the bar."""
    main = {p: (p, PLAYERS[p][2][0]) for p in PLAYERS}
    earns = [p for p in PLAYERS if L2[main[p]].mean() > 0]
    rows = []
    for n in range(1, 5):
        for t in itertools.combinations(earns, n):
            x, x2 = team(L, [main[p] for p in t]), team(L2, [main[p] for p in t])
            near = [team(L, [main[q] if q != p else (p, s) for q in t]) for p in t for s in PLAYERS[p][2][1:]]
            g, d, k = fit(x)
            y = years(x)
            r = dict(team=list(t), growth=g, drop=d, size=k, double=fit(x2)[0], pay=pay(x), pay_double=pay(x2), near=float(np.median([pay(z) for z in near])), near_growth=[fit(z)[0] for z in near],
                     with_sp=float(np.corrcoef(x, sp)[0, 1]), good_years=100 * np.mean([v > 0 for v in y.values()]), years=y)
            h = fit(sp)[0]
            r["star"] = bool(r["pay"] >= STAR and g >= 1.1 * h and r["double"] > h and np.mean([v > h for v in r["near_growth"]]) >= .5)
            r["partner"] = bool(r["pay"] >= PARTNER[0] and r["pay_double"] >= PARTNER[1] and r["near"] >= PARTNER[2] and r["with_sp"] <= .3 and r["good_years"] >= 60)
            rows.append(r)
    rows.sort(key=lambda r: -r["near"])
    locked = []
    for r in [r for r in rows if r["star"]] + [r for r in rows if r["partner"] and not r["star"]]:
        if len(locked) < 3 and all(len(set(r["team"]) ^ set(q["team"])) >= 2 for q in locked):
            locked.append(r)
    return earns, rows, locked


def lines(M):
    keys = [(p, s) for p in PLAYERS for s in PLAYERS[p][2]]
    A = {k: M.line(*k) for k in keys}
    return {k: v[0] for k, v in A.items()}, {k: M.line(*k, 2)[0] for k in keys}, {k: v[1] for k, v in A.items()}


def short(r):
    return {k: (round(v, 2) if isinstance(v, float) else v) for k, v in r.items() if k not in ("near_growth",)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--futures", type=Path, required=True)
    ap.add_argument("--bot", type=Path)
    for k in ("test", "search", "check"):
        ap.add_argument(f"--{k}", action="store_true")
    ap.add_argument("--luck", type=int, nargs=2)
    a = ap.parse_args()
    if a.test:
        full, cut = Markets(a.futures, OLD), Markets(a.futures, OLD, "2005-06-30")
        for p in PLAYERS:
            x, y = full.line(p, PLAYERS[p][2][0])[0], cut.line(p, PLAYERS[p][2][0])[0]
            print(p, "hiding the future changes the past by at most", float((x.reindex(y.index) - y).abs().max()))
        c = full.live.loc["1990":]
        print("live markets by year:", {int(y): (int(g[RAW].iloc[-1].sum()), int(g[MONEY].iloc[-1].sum())) for y, g in c.groupby(c.index.year)})
        big = full.r.loc["1990":].stack()
        print("largest daily moves:", big[big.abs() > .2].round(2).to_dict())
        print("gap known, share of live days:", (full.gap.loc["1990":].notna() & c).sum().div(c.sum()).round(2).to_dict())
        print("cost of one trade, 0.01%:", (1e4 * full.cost.loc["1990":].median()).round(1).to_dict())
    if a.search or a.luck:
        M = Markets(a.futures, OLD)
        L, L2, turn = lines(M)
        sp = M.r.SP500.fillna(0).iloc[M.lo:]
    if a.search:
        earns, rows, locked = judge(L, L2, sp)
        print("holding the S&P 500 future:", [round(v, 2) for v in fit(sp)], "risk pay", round(pay(sp), 2))
        for (p, s), x in L.items():
            print(f"{p:8s}{s:5d} risk pay {pay(x):5.2f} double costs {pay(L2[p, s]):5.2f} growth at 20% drop {fit(x)[0]:5.1f}% traded a year {turn[p, s]:5.1f}x")
        print("earn alone:", earns, "teams", len(rows), "stars", sum(r["star"] for r in rows), "partners", sum(r["partner"] for r in rows))
        for r in rows[:5]:
            print("  best by neighbours", short(r))
        for r in locked:
            print("LOCKED", short(r))
        FOUND.write_text(json.dumps(dict(plan=PLAN, years=" to ".join(OLD), hold_sp500=dict(zip(("growth", "drop", "size"), fit(sp)), pay=pay(sp)), players={f"{p} {s}": dict(pay=pay(x), pay_double=pay(L2[p, s]), growth=fit(x)[0], traded_a_year=turn[p, s], years=years(x)) for (p, s), x in L.items()},
                                         locked=locked, teams=rows), indent=1, default=float) + "\n")
    if a.luck:
        n = []
        for seed in range(*a.luck):
            rng = np.random.default_rng(seed)
            shift = {p: int(rng.integers(250, len(sp) - 250)) for p in PLAYERS}
            move = lambda Q, base: {k: pd.Series(np.roll(Q[k] - base[k].mean(), shift[k[0]]), sp.index) for k in Q}  # noqa: E731
            fake = move(L, L)
            n.append(len(judge(fake, {k: x + 1e-12 for k, x in fake.items()}, sp)[2]))      # with the double-cost lines every fake would lose and none would be tried
        print("luck seeds", a.luck, "searches that locked something:", sum(v > 0 for v in n), "of", len(n))
    if a.check:
        check(a)


def check(a):
    if CHECKED.exists():
        raise SystemExit("The kept-aside years were already opened. No second look.")
    locked = json.loads(FOUND.read_text())["locked"]
    if not locked:
        raise SystemExit("Nothing is locked, so the kept-aside years stay closed.")
    M = Markets(a.futures, NEW)
    sp = M.r.SP500.fillna(0).iloc[M.lo:]
    z = np.load(a.bot)
    b = pd.Series(z["v"], z["d"]).groupby(level=0).last()
    b.index = pd.to_datetime(b.index, unit="D")
    out = []
    for q in locked:
        x, x2 = (team({(p, PLAYERS[p][2][0]): M.line(p, PLAYERS[p][2][0], c)[0] for p in q["team"]}, [(p, PLAYERS[p][2][0]) for p in q["team"]]) for c in (1, 2))
        bot = b.reindex(x.index).ffill().pct_change().fillna(0)["2018-07-01":]
        y = x["2018-07-01":]
        both, yr, h = bot / bot.std() + y / y.std(), years(x), fit(sp)[0]
        g, d, _ = fit(x)
        r = dict(team=q["team"], growth=g, drop=d, double=fit(x2)[0], hold=h, pay=pay(x), pay_double=pay(x2), with_sp=float(np.corrcoef(x, sp)[0, 1]), with_bot=float(np.corrcoef(y, bot)[0, 1]), bot_pay=pay(bot), both_pay=pay(both), good_years=100 * float(np.mean([v > 0 for v in yr.values()])), years=yr)
        if q["star"]:
            r["checks"] = dict(growth=g >= 1.1 * h, double=r["double"] > h)
        if q["star"] and q["partner"]:                                 # since round 28: a team locked as both sits both exams
            r["star_checks"] = {k: bool(v) for k, v in r["checks"].items()}
        if q["partner"]:
            r["checks"] = dict(pay=r["pay"] >= CHECK[0], double=r["pay_double"] >= CHECK[1], own_way=max(r["with_sp"], r["with_bot"]) <= .3, helps_the_bot=r["both_pay"] > r["bot_pay"], years=r["good_years"] >= 60)
            if EXTRA:
                r["extra"], more = EXTRA(M, q["team"])
                r["checks"].update(more)
        r["checks"] = {k: bool(v) for k, v in r["checks"].items()}
        r["passed"] = all(r["checks"].values())
        print("PASS" if r["passed"] else "miss", short(r))
        out.append(r)
    CHECKED.write_text(json.dumps(dict(years=" to ".join(NEW), opened=OPENED, rows=out), indent=1, default=float) + "\n")


if __name__ == "__main__":
    main()
