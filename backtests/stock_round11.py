"""Search round 11: buy some US stocks and sell others short, in equal amounts. Plan: results/plans/2026-12-25_Search_Round11_plan.md

Plain English: among the 500 most traded US companies of each month, each player buys the stocks it likes and bets against the ones it doesn't, for the same amount. What is left of the
market's own move is hedged away with the S&P 500 fund. Decisions use prices up to the close; trades happen at the next open.

Usage:  data first: python backtests/stock_data.py (stocks), long_data.py, team_data.py
        python backtests/stock_round11.py --stocks /tmp/stocks.npz --long /tmp/long --data /tmp/s1 --coins /tmp/coins --exness /mnt/project-files --test | --search | --luck 0 40 | --check
"""
from __future__ import annotations

import argparse
import itertools
import json
from pathlib import Path

import numpy as np
import pandas as pd

import option_round9 as O
import team_round3 as T

RESULTS = Path(__file__).resolve().parents[1] / "results"
PLAN = "results/plans/2026-12-25_Search_Round11_plan.md"
FOUND, CHECKED = RESULTS / "2026-12-25_Search_Round11_practice.json", RESULTS / "2026-12-25_Search_Round11_check.json"
D = lambda s: int(np.datetime64(s, "D").astype(int))  # noqa: E731
OLD, NEW = (D("2017-01-03"), D("2021-01-01")), (D("2021-01-04"), D("2026-01-01"))
# player: (name, settings; the first is the main one, the other two only test the neighbourhood)
PLAYERS = dict(week=("a week's losers against winners", [5, 3, 10]), quiet=("the same, without big news or volume", [5, 3, 10]), month=("a month's losers against winners", [21, 15, 31]),
               news=("ride big news for weeks", [40, 20, 60]), calm=("calm against wild stocks", [126, 63, 252]), strong=("strong against weak, market removed", [231, 105, 168]),
               high=("near against far from the year's high", [252, 126, 189]), jump=("no jumps against big single-day jumps", [21, 10, 42]))
COST, BORROW, PART, TOP, WAIT = .0005, .005, .10, 2.0, 21           # per dollar traded; a year for the stocks sold short; share of the list on each side; most a side may hold; skip for `strong`


class Stocks:
    def __init__(self, a, span, hide=None):
        z = np.load(a.stocks)
        end = hide or span[1]
        n = int(np.searchsorted(z["t"], end))
        self.t, self.ticker = z["t"][:n], z["ticker"]
        self.night, self.day, self.money, rank = (z[k][:n].astype(float) for k in ("night", "day", "money", "rank"))
        self.lo, self.span = int(np.searchsorted(self.t, span[0])), span
        self.move = (1 + self.night) * (1 + self.day) - 1
        # the list of each month end is used from the next day on, and only while the company trades
        months = np.isfinite(rank).any(axis=1)
        member = np.zeros(rank.shape, bool)
        now = np.zeros(rank.shape[1], bool)
        for i in range(n):
            member[i] = now & np.isfinite(self.move[i])
            if months[i] and i + 1 < n:                             # the month end itself is known only when the next day exists
                now = rank[i] <= 500
        self.member = member
        z2 = np.load(a.data / "sealed" / "SPY.npz")
        p = pd.Series(z2["c"], z2["t"] // 86400)
        self.spy = p.pct_change().reindex(self.t).fillna(0).to_numpy()
        c = pd.read_pickle(a.long / "market.pkl").RF
        self.cash = pd.Series(c.to_numpy(), c.index.to_numpy().astype("datetime64[D]").astype(int)).reindex(self.t).ffill().to_numpy()
        L = np.log1p(np.nan_to_num(self.move))
        self.sum = np.vstack([np.zeros(L.shape[1]), np.cumsum(L, axis=0)])
        self.seen = np.vstack([np.zeros(L.shape[1]), np.cumsum(np.isfinite(self.move), axis=0)])
        mk = np.array([np.nanmean(np.where(m, r, np.nan)) if m.any() else np.nanmean(r) if np.isfinite(r).any() else 0.0 for m, r in zip(member, self.move)])
        self.rest = self.move - mk[:, None]
        self.vol = pd.DataFrame(self.rest).rolling(63, min_periods=40).std().shift(1).to_numpy()
        self.usual = pd.DataFrame(self.money).rolling(63, min_periods=40).median().shift(1).to_numpy()
        with np.errstate(divide="ignore", invalid="ignore"):
            self.big = (np.abs(self.rest) > 3 * self.vol) & (self.money > 2 * self.usual)

    def past(self, i, n, skip=0):
        """Rise of each stock over the n days that end `skip` days before day i's close (needs nearly all days)."""
        b, a = i + 1 - skip, i + 1 - skip - n
        if a < 0:
            return np.full(self.move.shape[1], np.nan)
        x = self.sum[b] - self.sum[a]
        return np.where(self.seen[b] - self.seen[a] >= .95 * n, x, np.nan)

    def score(self, player, how, i):
        """Higher = buy, lower = sell short; nan = leave alone."""
        if player == "week":
            return -self.past(i, how)
        if player == "quiet":
            s = -self.past(i, how)
            s[self.big[i + 1 - how:i + 1].any(axis=0)] = np.nan
            return s
        if player == "month":
            return -self.past(i, how)
        if player == "calm":
            return -np.nanstd(self.rest[i + 1 - how:i + 1], axis=0) if i + 1 >= how else np.full(self.move.shape[1], np.nan)
        if player == "strong":
            return self.past(i, how, WAIT) if i + 1 >= how + WAIT else np.full(self.move.shape[1], np.nan)
        if player == "high":
            if i + 1 < how:
                return np.full(self.move.shape[1], np.nan)
            w = self.sum[i + 2 - how:i + 2]
            return w[-1] - w.max(axis=0)
        return -np.nan_to_num(self.move[i + 1 - how:i + 1], nan=-9).max(axis=0)      # jump

    def sides(self, s, i):
        ok = self.member[i] & np.isfinite(s)
        w = np.zeros(len(s))
        n = int(round(ok.sum() * PART))
        if n < 10:
            return w
        o = np.flatnonzero(ok)[np.argsort(s[ok], kind="stable")]
        w[o[-n:]], w[o[:n]] = 1 / n, -1 / n
        return w

    def weights(self, player, how):
        """Wanted weights decided at each close; row i is traded at the open of day i + 1."""
        N, K = self.move.shape
        W = np.zeros((N, K), np.float32)
        first = max(self.lo - 70, 0)
        if player == "news":                                       # each event is held for `how` days
            lead = np.where(self.big & self.member, np.sign(np.nan_to_num(self.rest)), 0)
            run = np.zeros(K)
            left = np.zeros(K, int)
            for i in range(first, N):
                e = lead[i] != 0
                run, left = np.where(e, lead[i], run), np.where(e, how, np.maximum(left - 1, 0))
                run = np.where((left > 0) & self.member[i], run, 0)
                u, d = (run > 0).sum(), (run < 0).sum()
                if min(u, d) >= 10:
                    W[i] = np.where(run > 0, 1 / u, np.where(run < 0, -1 / d, 0))
            return W
        parts = dict(week=how, quiet=how).get(player, 4)            # tranches: a fifth of the money each day, or a quarter each week
        gap = 1 if player in ("week", "quiet") else 5
        old = [np.zeros(K)] * parts
        for i in range(first, N):
            if (i % gap) == 0:
                old = old[1:] + [self.sides(self.score(player, how, i), i)]
            W[i] = sum(old) / parts * self.member[i]
        return W

    def line(self, W, times=1):
        """Daily result above cash for one dollar on each side, hedged to be free of the market's own move, after costs."""
        N = len(self.t)
        hold = np.vstack([np.zeros((1, W.shape[1])), W[:-1]])       # held from the open of the day
        before = np.vstack([np.zeros((1, W.shape[1])), hold[:-1]])
        raw = (before * np.nan_to_num(self.night)).sum(axis=1) + (hold * np.nan_to_num(self.day)).sum(axis=1)
        drift = before * (1 + np.nan_to_num(self.night))
        cost = np.abs(hold - drift).sum(axis=1) * COST * times + np.maximum(-hold, 0).sum(axis=1) * BORROW * times / 252
        x = raw - cost
        m = self.spy - self.cash
        g, h = pd.Series(raw), pd.Series(m)
        beta = (g.rolling(63, min_periods=40).cov(h) / h.rolling(63, min_periods=40).var()).shift(1).fillna(0).clip(-1.5, 1.5).to_numpy()
        x = x - beta * m - np.abs(np.diff(beta, prepend=0)) * COST * times
        self.turn = np.abs(hold - drift).sum(axis=1)
        assert len(x) == N
        return pd.Series(x[self.lo:], self.t[self.lo:])

    def holding(self, a):
        q = np.load(a.data / "sealed" / "QQQ.npz")
        q = pd.Series(q["c"], q["t"] // 86400).pct_change().reindex(self.t).fillna(0).to_numpy()
        return {k: pd.Series((v - self.cash)[self.lo:], self.t[self.lo:]) for k, v in (("SPY", self.spy), ("QQQ", q))}


def team(L, names):
    """Equal risk from the past year's ups and downs, set monthly; at most TOP dollars on each side per dollar of account."""
    R = pd.concat([L[n] for n in names], axis=1).to_numpy()
    days = L[names[0]].index.to_numpy()
    if len(names) == 1:
        return lambda k: np.minimum(k, TOP) * R[:, 0]
    vol = pd.DataFrame(R).rolling(252, min_periods=60).std().shift(1)
    m = days.astype("datetime64[D]").astype("datetime64[M]")
    first = np.r_[True, m[1:] != m[:-1]]
    w = (1 / vol.where(vol > 0)).where(pd.Series(first), np.nan).ffill().fillna(0).to_numpy()
    w = np.where(w.sum(axis=1, keepdims=True) > 0, w / np.maximum(w.sum(axis=1, keepdims=True), 1e-12), 1 / len(names))
    return lambda k: np.minimum(k, TOP) * (w * R).sum(axis=1)


def all_lines(S, main_only=False):
    L, L2, turn = {}, {}, {}
    for p, (_, sets) in PLAYERS.items():
        for i, how in enumerate(sets[:1] if main_only else sets):
            W = S.weights(p, how)
            L[p, i], L2[p, i] = S.line(W), S.line(W, 2)
            turn[p, i] = float(S.turn[S.lo:].mean())
    return L, L2, turn


def judge(L, L2, H, days):
    earns = [p for p in PLAYERS if L2[p, 0].sum() > 0]
    rows = []
    for n in (1, 2, 3, 4):
        for t in itertools.combinations(earns, n):
            x, g, d, k = O.fit(team(L, [(p, 0) for p in t]), days)
            _, g2, d2, _ = O.fit(team(L2, [(p, 0) for p in t]), days)
            x2 = team(L2, [(p, 0) for p in t])(1.0)
            near = []
            for i in range(n):
                for s in (1, 2):
                    y = O.fit(team(L, [(p, s if j == i else 0) for j, p in enumerate(t)]), days)
                    near.append((y[1] > O.at_drop(H, days, y[2]), O.pay(y[0])))
            rows.append(dict(team=t, growth=g, drop=d, size=min(k, TOP), hold=O.at_drop(H, days, d), double=g2, double_hold=O.at_drop(H, days, d2), near=float(np.mean([z[0] for z in near])), near_pay=float(np.median([z[1] for z in near])),
                             risk_pay=O.pay(x), double_pay=O.pay(x2), with_stocks=float(np.corrcoef(x, H["SPY"])[0, 1])))
    q = pd.DataFrame(rows)
    if len(q):
        q["good"] = (q.growth >= 1.1 * q.hold) & (q.growth >= 10) & (q.double > q.double_hold) & (q.near >= .5)
        q["partner"] = (q.risk_pay >= 1) & (q.double_pay >= .7) & (q.near_pay >= .8) & (q.with_stocks.abs() <= .3)
    return earns, q


def choose(L, q, H, days):
    locked, kept = [], []
    if not len(q):
        return locked
    for group, order, most in (("good", "growth", 3), ("partner", "risk_pay", 2)):
        n = 0
        for x in q[q[group]].sort_values(order, ascending=False).to_dict("records"):
            f = team(L, [(p, 0) for p in x["team"]])
            y = f(1.0)
            if n == most or any(np.corrcoef(y, z)[0, 1] > .8 for z in kept):
                continue
            if group == "good":
                x["reshuffled"] = O.reshuffled(f, H, days)
                if x["reshuffled"] < 80:
                    continue
            kept.append(y)
            locked.append(dict(x, team=list(x["team"]), group=group, name=" + ".join(PLAYERS[p][0] for p in x["team"])))
            n += 1
    return locked


def dump(o):
    return json.dumps(o, indent=1, default=lambda v: v.item() if hasattr(v, "item") else str(v)) + "\n"


def search(a):
    S = Stocks(a, OLD)
    H, (L, L2, turn) = S.holding(a), all_lines(S)
    days, single = L["week", 0].index.to_numpy(), {}
    for (p, i), x in L.items():
        y, g, d, k = O.fit(team(L, [(p, i)]), days)
        yr = np.expm1(np.log1p(x).groupby(days.astype("datetime64[D]").astype("datetime64[Y]").astype(int) + 1970).sum())
        single[f"{p} {PLAYERS[p][1][i]}"] = z = dict(growth=g, drop=d, size=min(k, TOP), plain=O.grow(x.to_numpy(), days)[0], plain_drop=O.grow(x.to_numpy(), days)[1], risk_pay=O.pay(x), double_pay=O.pay(L2[p, i]), turnover_a_day=turn[p, i], with_stocks=float(np.corrcoef(x, H["SPY"])[0, 1]), years={int(k): round(100 * float(v), 1) for k, v in yr.items()})
        print(f"{p:7s} {PLAYERS[p][1][i]:4d}", O.show(z))
    print("holding at 20% drop:", {k: round(O.fit(O.held(x), days)[1], 1) for k, x in H.items()}, "gain for the risk:", {k: round(O.pay(x), 2) for k, x in H.items()})
    earns, q = judge(L, L2, H, days)
    locked = choose(L, q, H, days)
    print(len(q), "teams of", earns, "; ahead of holding", int((q.growth > q.hold).sum()) if len(q) else 0, "; over the bar", int(q.good.sum()) if len(q) else 0, "; partners", int(q.partner.sum()) if len(q) else 0)
    if len(q):
        for o in ("growth", "risk_pay"):
            print("best by", o, [("+".join(x["team"]), round(x["growth"], 1), round(x["drop"], 1), round(x["hold"], 1), round(x["risk_pay"], 2), round(x["double_pay"], 2)) for x in q.sort_values(o, ascending=False).head(4).to_dict("records")])
    for x in locked:
        print("LOCKED", x["group"], x["name"], O.show(x))
    FOUND.write_text(dump(dict(plan=PLAN, years="2017 to 2020", players=single, holding={k: dict(growth=O.fit(O.held(x), days)[1], risk_pay=O.pay(x)) for k, x in H.items()}, locked=locked, teams=q.sort_values("risk_pay", ascending=False).to_dict("records") if len(q) else [])))


def check(a):
    if CHECKED.exists():
        raise SystemExit("The kept-aside years were already opened. No second look.")
    locked = json.loads(FOUND.read_text())["locked"]
    if not locked:
        raise SystemExit("Nothing was locked, so 2021 to 2025 stays closed.")
    S, rows = Stocks(a, NEW), []
    H, L, L2 = S.holding(a), {}, {}
    for p in sorted({p for x in locked for p in x["team"]}):
        W = S.weights(p, PLAYERS[p][1][0])
        L[p, 0], L2[p, 0] = S.line(W), S.line(W, 2)
    days = H["SPY"].index.to_numpy()
    bd = pd.RangeIndex(T.day("2018-03-23"), T.day(T.END))
    b = (1 + T.bot(a, bd, 1)[0]).cumprod().reindex(days).pct_change().fillna(0).to_numpy()
    for q in locked:
        t = [(p, 0) for p in q["team"]]
        y, g, d, _ = O.fit(team(L, t), days)
        _, g2, d2, _ = O.fit(team(L2, t), days)
        yr = pd.Series(np.log1p(y), pd.DatetimeIndex(days.astype("datetime64[D]")).year).groupby(level=0).sum()
        years = {int(k): round(100 * float(np.expm1(v)), 1) for k, v in yr.items()}
        bg, c = O.fit(lambda k: min(k, 10.0) * b, days, max(d, .01))[1], float(np.corrcoef(y, b)[0, 1])
        out = dict(growth=g, drop=d, hold=O.at_drop(H, days, d), double=g2, double_hold=O.at_drop(H, days, d2), risk_pay=O.pay(y), double_pay=O.pay(team(L2, t)(1.0)), with_stocks=float(np.corrcoef(y, H["SPY"])[0, 1]), with_bot=c, bot_at_same_drop=bg,
                   bot_risk_pay=O.pay(b), half_bot_half_this_pay=O.pay(y / y.std() + b / b.std()), years=years)
        up = sum(v > 0 for v in years.values()) >= 4
        if q["group"] == "good":
            out["reshuffled"] = O.reshuffled(team(L, t), H, days)
            ok = dict(better_than_holding=g >= 1.1 * out["hold"], double_costs=g2 > out["double_hold"], reshuffled=out["reshuffled"] >= 90, years=up)
        else:
            ok = dict(risk_pay=out["risk_pay"] >= .7, double_costs=out["double_pay"] >= .5, own_way=abs(out["with_stocks"]) <= .3 and c <= .3, helps_the_bot=out["half_bot_half_this_pay"] > out["bot_risk_pay"], years=up)
        ok = {k: bool(v) for k, v in ok.items()}
        win = all(ok.values())
        rows.append(dict(out, team=q["team"], name=q["name"], group=q["group"], checks=ok, passed=win, counts=bool(q["group"] == "good" and win and g >= 1.1 * bg and c <= .6)))
        print("PASS" if win else "miss", q["name"], O.show(rows[-1]))
    CHECKED.write_text(dump(dict(years="2021 to 2025", opened="2026-12-25", rows=rows)))


def luck(a, seeds):
    """The same search with players that earn nothing before costs: average removed, each line shifted in time."""
    S = Stocks(a, OLD)
    H, (L, L2, _) = S.holding(a), all_lines(S)
    days = L["week", 0].index.to_numpy()
    for s in seeds:
        rng = np.random.default_rng(s)
        move = {p: int(rng.integers(60, len(days) - 60)) for p in PLAYERS}
        fake = lambda X: {(p, i): pd.Series(np.roll(x.to_numpy() - L[p, i].mean(), move[p]), x.index) for (p, i), x in X.items()}  # noqa: E731, B023
        A = fake(L)
        got = choose(A, judge(A, fake({k: v + 1e-12 for k, v in L.items()}), H, days)[1], H, days)
        print("luck seed", s, *(sum(x["group"] == g for x in got) for g in ("good", "partner")), flush=True)


def test(a):
    """Hides the future and checks the past does not change; redoes one line with plain loops. Shows no results."""
    S, G = Stocks(a, OLD), Stocks(a, OLD, D("2018-07-02"))
    for p, (_, sets) in PLAYERS.items():
        x, y = S.line(S.weights(p, sets[0])), G.line(G.weights(p, sets[0]))
        assert np.allclose(x.iloc[:len(y)], y, atol=1e-7), f"{p} changes when the future is hidden"
    W = S.weights("week", 5)
    for i in range(S.lo + 200, S.lo + 230):
        want = 0.0
        for j in np.flatnonzero((W[i - 1] != 0) | (W[i - 2] != 0)):
            n, d = np.nan_to_num(S.night[i, j]), np.nan_to_num(S.day[i, j])
            want += W[i - 2, j] * n + W[i - 1, j] * d - COST * abs(W[i - 1, j] - W[i - 2, j] * (1 + n)) - BORROW / 252 * max(-W[i - 1, j], 0)
        full = S.line(W)
        g = pd.Series([sum(W[k - 2] * np.nan_to_num(S.night[k])) + sum(W[k - 1] * np.nan_to_num(S.day[k])) for k in range(i - 63, i)])
        h = (S.spy - S.cash)[i - 63:i]
        g2 = pd.Series([sum(W[k - 2] * np.nan_to_num(S.night[k])) + sum(W[k - 1] * np.nan_to_num(S.day[k])) for k in range(i - 64, i - 1)])
        beta, last = np.cov(g, h)[0, 1] / np.var(h, ddof=1), np.cov(g2, (S.spy - S.cash)[i - 64:i - 1])[0, 1] / np.var((S.spy - S.cash)[i - 64:i - 1], ddof=1)
        want -= beta * (S.spy - S.cash)[i] + COST * abs(beta - last)
        assert abs(want - full.iloc[i - S.lo]) < 1e-6, (i, want, full.iloc[i - S.lo])
        if i > S.lo + 204:
            break
    print("tests passed; members a day:", int(S.member[S.lo:].sum(axis=1).min()), "to", int(S.member[S.lo:].sum(axis=1).max()))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    for k in ("stocks", "long", "data", "coins", "exness"):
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
        luck(a, range(*a.luck))
    if a.check:
        check(a)
