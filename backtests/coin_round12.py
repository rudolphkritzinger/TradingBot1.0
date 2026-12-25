"""Search round 12: bet against newly listed coins, and other coin-against-coin ideas. Plan: results/plans/2026-12-25_Search_Round12_plan.md

Plain English: every player sells some coins short and owns others, for about the same amount, using Binance dollar futures. What is left of Bitcoin's own move is hedged away.
Each coin gets at most 5% of the money on its side, and a position is closed when it has lost half its value. Removed coins are included.

Usage:  data first: python backtests/perp_data.py --out /tmp/perps, long_data.py, team_data.py
        python backtests/coin_round12.py --perps /tmp/perps --long /tmp/long --data /tmp/s1 --coins /tmp/coins --exness /mnt/project-files --test | --search | --luck 0 40 | --check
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
PLAN = "results/plans/2026-12-25_Search_Round12_plan.md"
FOUND, CHECKED = RESULTS / "2026-12-25_Search_Round12_practice.json", RESULTS / "2026-12-25_Search_Round12_check.json"
OLD, NEW = ("2020-04-01", "2022-12-31"), ("2023-01-01", "2025-12-31")
# player: (name, settings; the first is the main one, the other two only test the neighbourhood)
PLAYERS = dict(newbtc=("new coins against Bitcoin and ETH", [(5, 90), (5, 60), (20, 90)]), newold=("new coins against older coins", [(5, 90), (5, 60), (20, 90)]), pump=("against coins that jumped in a week", [(7, .50), (7, .35), (5, .50)]),
               quiet=("quiet against wild coins", [(60,), (30,), (90,)]), fee=("low-fee against high-fee coins", [(7,), (3,), (14,)]), forgot=("coins that gain attention against forgotten ones", [(30, 90), (20, 60), (45, 120)]),
               high=("near against far from the high", [(90,), (60,), (120,)]))
COST, SLOT, STOP, TOP, YEAR = .0010, .05, .50, 1.0, 365              # per dollar traded; most money per coin; loss that closes it; most dollars a side per dollar of account
MONEY, OLDER, NOT_COINS = 3e6, 180, "USDC BUSD TUSD FDUSD USDP EUR PAXG XAU XAG BTCDOM DEFI FOOTBALL BLUEBIRD ALL BTCST".split()


def weeks_only(W, index):
    """Targets are renewed once a week, at Sunday's close."""
    return W.where(pd.Series(index.dayofweek == 6, index), np.nan).ffill().fillna(0)


class Coins:
    def __init__(self, a, span, hide=None):
        end = hide or span[1]
        P = {k: pd.read_pickle(a.perps / f"{k}.pkl")[:end] for k in ("open", "high", "low", "close", "money", "fee")}
        days = pd.date_range(P["close"].index[0], end)
        names = [c for c in P["close"] if c[:-4] not in NOT_COINS and not c.startswith(("BTCUSDT", "ETHUSDT"))]
        self.C, self.O, self.Hi, self.Lo, self.M = (P[k].reindex(index=days, columns=names) for k in ("close", "open", "high", "low", "money"))
        self.C = self.C.where(self.M > 0)
        self.fee = P["fee"].reindex(index=days, columns=names).fillna(0)
        big = P["close"].reindex(days)[["BTCUSDT", "ETHUSDT"]].ffill()
        self.big = big.pct_change().fillna(0) - P["fee"].reindex(days)[["BTCUSDT", "ETHUSDT"]].fillna(0)
        self.btc = big.BTCUSDT.pct_change().fillna(0)
        self.days, self.lo = days, int(days.searchsorted(pd.Timestamp(span[0])))
        self.r = self.C.pct_change(fill_method=None)
        first = self.C.apply(pd.Series.first_valid_index)
        self.first = first
        self.age = pd.DataFrame({c: (days - f).days if f is not None else -1 for c, f in first.items()}, days)
        self.age += 120 * (first <= pd.Timestamp("2020-01-02"))     # the files start in 2020; these coins were there already
        self.live = self.C.notna() & (self.M.rolling(14, min_periods=4).median() >= MONEY)
        self.rel = self.r.sub(self.btc, axis=0)
        c = pd.read_pickle(a.long / "market.pkl").RF
        wk = pd.date_range(days[0], days[-1], freq="B")
        self.cash = c.reindex(wk).ffill().reindex(days).fillna(0)

    def sides(self, s, ok):
        """Own the highest fifth, sell the lowest fifth short; at most 5% of a side per coin."""
        s = s.where(ok)
        n = s.notna().sum(axis=1)
        k = (n / 5).round()
        up, down = s.rank(axis=1, method="first").gt(n - k, axis=0), s.rank(axis=1, method="first").le(k, axis=0)
        w = (up.astype(float) - down.astype(float)).mul(1 / k.clip(lower=1 / SLOT), axis=0)
        return w.where(n >= 15, 0.0).fillna(0)

    def target(self, player, how):
        """Wanted weights at each close, known at that close. Whatever the two sides differ by is set against Bitcoin and ETH."""
        d = self.days
        if player in ("newbtc", "newold"):
            wait, hold = how
            fresh = (self.age >= wait) & (self.age < wait + hold) & self.live
            fresh.loc[:, self.first <= pd.Timestamp("2020-01-31")] = False       # the first coins of a brand-new exchange are not new coins
            w = -fresh.astype(float).div(fresh.sum(axis=1).clip(lower=1 / SLOT), axis=0)
            if player == "newbtc":
                return w
            old = (self.age >= OLDER) & self.live
            n = old.sum(axis=1).clip(lower=10)                       # the basket of older coins may hold up to 10% in one coin while there are few
            return w + weeks_only(old.astype(float).div(n, axis=0), d).mul(-w.sum(axis=1), axis=0)
        grown = (self.age >= 30) & self.live
        if player == "pump":
            n, least = how
            hot = (np.expm1(np.log1p(self.rel.clip(lower=-.99)).rolling(n).sum()) > least) & grown
            hot = hot.astype(float).rolling(7, min_periods=1).max().where(self.live, 0) > 0     # held for a week after the last hot day
            return -hot.astype(float).div(hot.sum(axis=1).clip(lower=1 / SLOT), axis=0)
        if player == "quiet":
            s = -self.rel.rolling(how[0], min_periods=30).std()
        elif player == "fee":
            s = -self.fee.rolling(how[0]).mean()
        elif player == "forgot":
            s = self.M.rolling(how[0], min_periods=10).mean() / self.M.rolling(how[1], min_periods=how[0]).mean()
            grown = grown & (self.age >= how[1])
        else:
            s = self.C / self.C.rolling(how[0], min_periods=30).max()
        return weeks_only(self.sides(s, grown), d)

    def line(self, player, how, times=1):
        """Daily result for one dollar on each side. A target set at one close is traded at the NEXT close. Stops use the day's high and low."""
        W = self.target(player, how).to_numpy()
        C, Op, Hi, Lo, R, F = (x.to_numpy() for x in (self.C, self.O, self.Hi, self.Lo, self.r, self.fee))
        N, K = W.shape
        pos, entry, block, last = np.zeros(K), np.full(K, np.nan), np.zeros(K), np.full(K, np.nan)
        x, turn, stops, trades, hedge = np.zeros(N), np.zeros(N), 0, 0, 0.0
        B = self.big.to_numpy().mean(axis=1)
        for i in range(max(self.lo - 100, 1), N):
            r = np.nan_to_num(R[i])
            on = pos != 0
            fill = np.where(pos < 0, np.maximum(Op[i], entry * (1 + STOP)), np.minimum(Op[i], entry * (1 - STOP)))
            hit = on & np.isfinite(last) & (((pos < 0) & (Hi[i] >= entry * (1 + STOP))) | ((pos > 0) & (Lo[i] <= entry * (1 - STOP))))
            r = np.where(hit, fill / last - 1, r)
            x[i] = (pos * (r - np.where(on, F[i], 0))).sum() + hedge * B[i]
            now = pos * (1 + r)
            block = np.where(hit, np.sign(pos), block)
            want = W[i - 1]                                         # decided one close earlier
            block = np.where(np.sign(want) != block, 0, block)
            new = np.where((block != 0) | ~np.isfinite(C[i]), 0, want)
            fresh = (new != 0) & (np.sign(new) != np.sign(pos))
            entry = np.where(fresh | (hit & (new != 0)), C[i], np.where(new != 0, entry, np.nan))
            h = -new.sum()
            turn[i] = np.abs(new - now).sum() + abs(h - hedge * (1 + B[i]))
            x[i] -= turn[i] * COST * times
            stops, trades = stops + int(hit.sum()) * (i >= self.lo), trades + int(fresh.sum()) * (i >= self.lo)
            pos, hedge, last = new, h, np.where(np.isfinite(C[i]), C[i], last)
        g, m = pd.Series(x), pd.Series(self.big.BTCUSDT.to_numpy())
        beta = (g.rolling(60, min_periods=30).cov(m) / m.rolling(60, min_periods=30).var()).shift(1).fillna(0).clip(-1.5, 1.5).to_numpy()
        y = x - beta * m.to_numpy() - np.abs(np.diff(beta, prepend=0)) * COST * times
        idx = (self.days - pd.Timestamp("1970-01-01")).days
        return pd.Series(y[self.lo:], idx[self.lo:]), dict(trades=trades, stops=stops, turnover_a_day=float(turn[self.lo:].mean()))

    def holding(self, a):
        z = np.load(a.data / "sealed" / "QQQ.npz")
        q = pd.Series(z["c"], pd.to_datetime(z["t"] // 86400, unit="D")).pct_change().reindex(self.days).fillna(0)
        idx = (self.days - pd.Timestamp("1970-01-01")).days
        return {k: pd.Series((v - self.cash).to_numpy()[self.lo:], idx[self.lo:]) for k, v in (("BTC", self.btc), ("QQQ", q))}


def pay(x):
    return float(np.mean(x) / np.std(x) * YEAR ** .5) if np.std(x) > 0 else 0.0


def team(L, names):
    """Equal risk from the past year's ups and downs, set monthly; at most TOP dollars on each side per dollar of account."""
    R = pd.concat([L[n] for n in names], axis=1).to_numpy()
    if len(names) == 1:
        return lambda k: np.minimum(k, TOP) * R[:, 0]
    vol = pd.DataFrame(R).rolling(365, min_periods=60).std().shift(1)
    m = L[names[0]].index.to_numpy().astype("datetime64[D]").astype("datetime64[M]")
    first = np.r_[True, m[1:] != m[:-1]]
    w = (1 / vol.where(vol > 0)).where(pd.Series(first), np.nan).ffill().fillna(0).to_numpy()
    w = np.where(w.sum(axis=1, keepdims=True) > 0, w / np.maximum(w.sum(axis=1, keepdims=True), 1e-12), 1 / len(names))
    return lambda k: np.minimum(k, TOP) * (w * R).sum(axis=1)


def all_lines(S):
    L, L2, facts = {}, {}, {}
    for p, (_, sets) in PLAYERS.items():
        for i, how in enumerate(sets):
            (L[p, i], facts[p, i]), (L2[p, i], _) = S.line(p, how), S.line(p, how, 2)
    return L, L2, facts


def judge(L, L2, H, days):
    earns = [p for p in PLAYERS if L2[p, 0].sum() > 0]
    rows = []
    for n in (1, 2, 3, 4):
        for t in itertools.combinations(earns, n):
            f, f2 = team(L, [(p, 0) for p in t]), team(L2, [(p, 0) for p in t])
            (_, g, d, k), (_, g2, d2, _) = O.fit(f, days), O.fit(f2, days)
            near = []
            for i in range(n):
                for s in (1, 2):
                    h = team(L, [(p, s if j == i else 0) for j, p in enumerate(t)])
                    y = O.fit(h, days)
                    near.append((y[1] > O.at_drop(H, days, y[2]), pay(h(1.0))))
            x = f(1.0)
            rows.append(dict(team=t, growth=g, drop=d, size=min(k, TOP), hold=O.at_drop(H, days, d), double=g2, double_hold=O.at_drop(H, days, d2), near=float(np.mean([z[0] for z in near])), near_pay=float(np.median([z[1] for z in near])), risk_pay=pay(x), double_pay=pay(f2(1.0)),
                             with_bitcoin=float(np.corrcoef(x, H["BTC"])[0, 1])))
    q = pd.DataFrame(rows)
    if len(q):
        q["good"] = (q.growth >= 1.1 * q.hold) & (q.growth >= 10) & (q.double > q.double_hold) & (q.near >= .5)
        q["partner"] = (q.risk_pay >= 1) & (q.double_pay >= .7) & (q.near_pay >= .8) & (q.with_bitcoin.abs() <= .3)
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


def by_year(x):
    y = pd.Series(np.log1p(np.asarray(x)), pd.DatetimeIndex(x.index.to_numpy().astype("datetime64[D]")).year).groupby(level=0).sum()
    return {int(k): round(100 * float(np.expm1(v)), 1) for k, v in y.items()}


def search(a):
    S = Coins(a, OLD)
    H, (L, L2, facts) = S.holding(a), all_lines(S)
    days, single = next(iter(L.values())).index.to_numpy(), {}
    for (p, i), x in L.items():
        f = team(L, [(p, i)])
        _, g, d, k = O.fit(f, days)
        z = dict(facts[p, i], growth=g, drop=d, size=min(k, TOP), plain=O.grow(x.to_numpy(), days)[0], plain_drop=O.grow(x.to_numpy(), days)[1], risk_pay=pay(x), double_pay=pay(L2[p, i]), with_bitcoin=float(np.corrcoef(x, H["BTC"])[0, 1]), years=by_year(x))
        single[f"{p} {'/'.join(map(str, PLAYERS[p][1][i]))}"] = z
        print(f"{p:7s} {PLAYERS[p][1][i]}", O.show(z))
    print("holding at 20% drop:", {k: round(O.fit(O.held(x), days)[1], 1) for k, x in H.items()}, "gain for the risk:", {k: round(pay(x), 2) for k, x in H.items()})
    earns, q = judge(L, L2, H, days)
    locked = choose(L, q, H, days)
    print(len(q), "teams of", earns, "; ahead of holding", int((q.growth > q.hold).sum()) if len(q) else 0, "; over the bar", int(q.good.sum()) if len(q) else 0, "; partners", int(q.partner.sum()) if len(q) else 0)
    if len(q):
        for o in ("growth", "risk_pay"):
            print("best by", o, [("+".join(x["team"]), round(x["growth"], 1), round(x["drop"], 1), round(x["hold"], 1), round(x["risk_pay"], 2), round(x["double_pay"], 2)) for x in q.sort_values(o, ascending=False).head(4).to_dict("records")])
    for x in locked:
        print("LOCKED", x["group"], x["name"], O.show(x))
    FOUND.write_text(dump(dict(plan=PLAN, years=f"{OLD[0]} to {OLD[1]}", players=single, holding={k: dict(growth=O.fit(O.held(x), days)[1], risk_pay=pay(x)) for k, x in H.items()}, locked=locked, teams=q.sort_values("risk_pay", ascending=False).to_dict("records") if len(q) else [])))


def check(a):
    if CHECKED.exists():
        raise SystemExit("The kept-aside years were already opened. No second look.")
    locked = json.loads(FOUND.read_text())["locked"]
    if not locked:
        raise SystemExit("Nothing was locked, so 2023 to 2025 stays closed.")
    S, rows = Coins(a, NEW), []
    H, L, L2, facts = S.holding(a), {}, {}, {}
    for p in sorted({p for x in locked for p in x["team"]}):
        (L[p, 0], facts[p]), (L2[p, 0], _) = S.line(p, PLAYERS[p][1][0]), S.line(p, PLAYERS[p][1][0], 2)
    days = H["BTC"].index.to_numpy()
    bd = pd.RangeIndex(T.day("2018-03-23"), T.day(T.END))
    b = (1 + T.bot(a, bd, 1)[0]).cumprod().reindex(days).pct_change().fillna(0).to_numpy()
    for q in locked:
        t = [(p, 0) for p in q["team"]]
        f, f2 = team(L, t), team(L2, t)
        (y, g, d, _), (_, g2, d2, _) = O.fit(f, days), O.fit(f2, days)
        years, x = by_year(pd.Series(y, days)), f(1.0)
        bg, c = O.fit(lambda k: min(k, 10.0) * b, days, max(d, .01))[1], float(np.corrcoef(x, b)[0, 1])
        out = dict(growth=g, drop=d, hold=O.at_drop(H, days, d), double=g2, double_hold=O.at_drop(H, days, d2), risk_pay=pay(x), double_pay=pay(f2(1.0)), with_bitcoin=float(np.corrcoef(x, H["BTC"])[0, 1]), with_bot=c, bot_at_same_drop=bg,
                   bot_risk_pay=pay(b), half_bot_half_this_pay=pay(x / x.std() + b / b.std()), years=years)
        up = sum(v > 0 for v in years.values())
        if q["group"] == "good":
            out["reshuffled"] = O.reshuffled(f, H, days)
            ok = dict(better_than_holding=g >= 1.1 * out["hold"], double_costs=g2 > out["double_hold"], reshuffled=out["reshuffled"] >= 90, years=up == len(years))
        else:
            ok = dict(risk_pay=out["risk_pay"] >= .7, double_costs=out["double_pay"] >= .5, own_way=abs(out["with_bitcoin"]) <= .3 and c <= .3, helps_the_bot=out["half_bot_half_this_pay"] > out["bot_risk_pay"], years=up >= len(years) - 1)
        ok = {k: bool(v) for k, v in ok.items()}
        win = all(ok.values())
        rows.append(dict(out, team=q["team"], name=q["name"], group=q["group"], checks=ok, passed=win, counts=bool(q["group"] == "good" and win and g >= 1.1 * bg and c <= .6)))
        print("PASS" if win else "miss", q["name"], O.show(rows[-1]))
    print("holding:", {k: round(O.fit(O.held(x), days)[1], 1) for k, x in H.items()})
    singles = {p: dict(facts[p], risk_pay=pay(L[p, 0]), plain=O.grow(L[p, 0].to_numpy(), days)[0], years=by_year(L[p, 0])) for p in facts}
    print(json.dumps(singles, indent=0))
    CHECKED.write_text(dump(dict(years=f"{NEW[0]} to {NEW[1]}", opened="2026-12-25", rows=rows, players=singles)))


def luck(a, seeds):
    """The same search with players that earn nothing: average removed, each line shifted in time."""
    S = Coins(a, OLD)
    H, (L, L2, _) = S.holding(a), all_lines(S)
    days = L["newbtc", 0].index.to_numpy()
    for s in seeds:
        rng = np.random.default_rng(s)
        move = {p: int(rng.integers(60, len(days) - 60)) for p in PLAYERS}
        fake = lambda X, add=0.0: {(p, i): pd.Series(np.roll(x.to_numpy() - L[p, i].mean() + add, move[p]), x.index) for (p, i), x in X.items()}  # noqa: E731, B023
        A = fake(L)
        got = choose(A, judge(A, fake(L, 1e-12), H, days)[1], H, days)
        print("luck seed", s, *(sum(x["group"] == g for x in got) for g in ("good", "partner")), flush=True)


def test(a):
    """Hides the future and checks the past does not change; checks the size and stop limits. Shows no results."""
    S, G = Coins(a, OLD), Coins(a, OLD, "2021-06-30")
    for p, (_, sets) in PLAYERS.items():
        (x, f), (y, _) = S.line(p, sets[0]), G.line(p, sets[0])
        assert np.allclose(x.iloc[:len(y)], y, atol=1e-9), f"{p} changes when the future is hidden"
        w = S.target(p, sets[0])
        short = w.clip(upper=0).sum(axis=1)
        assert w.clip(upper=0).min().min() >= -SLOT - 1e-9 and short.min() >= -1 - 1e-9
        print(p, "short side in use: %.2f on average" % -short[S.lo:].mean(), {k: round(v, 2) for k, v in f.items()})
    print("coins traded:", int(S.live.any().sum()), "; stopped trading before the end of 2022:", int((S.C.apply(pd.Series.last_valid_index) < pd.Timestamp("2022-12-25")).sum()))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    for k in ("perps", "long", "data", "coins", "exness"):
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
