"""Search round 4: every team of 3 to 5 players from a bigger pool. Plan: results/plans/2026-12-25_Search_Round4_plan.md

Plain English: round 3 found one good team. This adds nine new players, tries every team of 3 to 5, and keeps at most ten that are good AND different from each other.
Same yardstick as round 3: everything is sized to the same 20% worst drop.

Usage:  data first: see backtests/team_data.py and backtests/team_data4.py, plus: python backtests/coin_data.py --out /tmp/coins --coins BTC ETH
        python backtests/team_round4.py --data /tmp/s1 --coins /tmp/coins --exness /mnt/project-files --test | --search | --luck | --check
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

RESULTS = Path(__file__).resolve().parents[1] / "results"
FOUND, CHECKED = RESULTS / "2026-12-25_Search_Round4_practice.json", RESULTS / "2026-12-25_Search_Round4_check.json"
FIVE = ("bot", "nasdaq", "bonds", "gold", "carry")
NAMES = dict(bot="Bitcoin bot", eth="ETH bot", nasdaq="Nasdaq trend", bonds="month-end bonds", gold="weekend gold", carry="Bitcoin and ETH fees", altfees="other coins' fees",
             coinhold="coins in uptrends", coinrank="strong against weak coins", world="world trend", goldtrend="gold trend", bondtrend="bond trend", rotation="strongest of three", dips="index dips")
POOL = tuple(NAMES)
KIND = dict(bot=0, eth=0, carry=1, altfees=1)                       # 0 = own hard stop, limited by risk per trade; 1 = fees; the rest 2
CAPS = np.array([10.0, .60, 2.0])                                   # 10 x 0.25% = 2.5% risk a trade over both bots; 60% of the account in fees; 2x the account in the rest
COST = dict(nasdaq=.0005, carry=.0015, altfees=.0020, coinhold=.0010, coinrank=.0015, world=.0005, goldtrend=.0003, bondtrend=.0002, rotation=.0005)
COMMOD = "CORNUSD NATGASUSD SOYBNUSD SUGARUSD WHEATUSD XAGUSD XCUUSD XPDUSD XPTUSD XAUUSD".split()
INDEX = "AU200AUD CH20CHF CHINAHHKD CN50USD ESPIXEUR EU50EUR FR40EUR HK33HKD JP225USD NL25EUR SG30SGD UK100GBP US2000USD".split()
FX = "EURUSD GBPUSD AUDUSD NZDUSD USDCAD USDCHF USDNOK USDZAR USDMXN".split()
MOST, ALIKE, RUNS, BLOCK = 10, .80, 1000, 60


def fresh(folder, name, days):
    """Daily closes, and the days on which today's and yesterday's price are real."""
    d = T.load(folder, name)
    c = d.c.groupby(d.index // 86400).last().reindex(days)
    return c.ffill(), c.notna() & c.shift().notna()


def second_bot(a, days, times):
    f = a.data / f"bot_ETH_{times}.npz"
    if not f.exists():
        import btc_hold_switch_v1 as B
        z = np.load(a.coins / "ETH.npz")
        mk = B.Market(B.X.load_coin(a.coins, "ETH"), B.daily(z["t"], z["c"]))
        mk.fee = mk.fee * times
        v, facts = B.yardsticks(mk, False)["bot"]
        np.savez(f, d=mk.days[mk.j0:], v=v, trades=np.array([mk.days[x[0]] for x in facts["bot"]]))
    z = np.load(f)
    return pd.Series(z["v"], z["d"]).groupby(level=0).last().reindex(days).ffill().pct_change().fillna(0), z["trades"]


def turnover(w):
    return w.diff().abs().sum(axis=1).fillna(0)


def monday(w, days):
    """Keep weights decided on Sunday's close, use them from Monday's close on."""
    sunday = (np.asarray(days) + 3) % 7 == 6
    return w.where(pd.Series(sunday, w.index), np.nan).ffill().shift(2).fillna(0)


def pool(a, folder, end, times=1, fee_share=1.0):
    days, R, on, ent = T.parts(a, folder, end, times, fee_share)
    R, on, ent = {k: R[k] for k in FIVE}, {k: on[k] for k in FIVE}, {k: ent[k] for k in FIVE}
    ones = pd.Series(1.0, days)
    cash = T.close(T.load(folder, "BIL"), days).pct_change().fillna(0)
    R["eth"], ent["eth"] = second_bot(a, days, times)
    on["eth"] = ones
    starts = lambda s: s.index[(s > 0) & ~(s.shift().fillna(0) > 0)]  # noqa: E731
    # above the 200-day average, decided at one close and traded at the next
    for name, tick in (("goldtrend", "XAUUSD"), ("bondtrend", "TLT")):
        d = T.load(folder, tick)
        c = d.c.groupby(d.index // 86400).last()
        c = c[(c.index + 3) % 7 < 5]
        on[name] = (c > c.rolling(200).mean()).astype(float).shift(2).reindex(days).ffill().fillna(0)
        R[name], ent[name] = c.pct_change().reindex(days).fillna(0) - cash, starts(on[name])
    x, w = 0, []
    for c in ("BTC", "ETH"):
        d = T.load(folder, c)
        p = d.c.groupby(d.index // 86400).last()
        up = (p > p.rolling(200).mean()).astype(float).shift(2).reindex(days).fillna(0)
        x, w = x + .5 * up * p.pct_change().reindex(days).fillna(0), w + [.5 * up]
    w = pd.concat(w, axis=1, keys=["BTC", "ETH"])
    R["coinhold"], on["coinhold"] = x - turnover(w) * COST["coinhold"] * times, ones
    ent["coinhold"] = np.concatenate([starts(w[c]) for c in w])
    # the other coins
    coins = sorted(f.stem[5:] for f in (folder / "extra").glob("PERP_*.npz"))
    spot, perp, fee, ok = {}, {}, {}, {}
    for c in coins:
        p, there = fresh(folder, c, days)
        z = np.load(folder / "extra" / f"PERP_{c}.npz")
        q = pd.Series(z["v"], z["t"] // 86400).reindex(days)
        z = np.load(folder / "extra" / f"FUND_{c}.npz")
        f = pd.Series(z["v"], (z["t"] - 3600) // 86400).groupby(level=0).sum().reindex(days)
        spot[c], perp[c], fee[c] = p.pct_change(), q.ffill().pct_change(), f.fillna(0)
        ok[c] = there & q.notna() & q.shift().notna() & (q != q.shift()) & f.notna()
    spot, perp, fee, ok = (pd.DataFrame(x) for x in (spot, perp, fee, ok))
    seasoned = ok.rolling(35).sum() == 35
    late = pd.Series(np.asarray(days) >= T.day("2020-02-01"), days)
    others = [c for c in coins if c not in ("BTC", "ETH")]
    want = (fee[others].rolling(30).mean() > 0) & seasoned[others]
    w = monday(want.astype(float).div(want.sum(axis=1).clip(lower=10), axis=0), days).where(ok[others], 0)
    gain = (spot - perp + fee.where(fee < 0, fee * fee_share))[others].fillna(0)
    R["altfees"], on["altfees"] = (w * gain).sum(axis=1) - turnover(w) * COST["altfees"] * times, late.astype(float)
    ent["altfees"] = np.concatenate([starts(w[c]) for c in w])
    # futures of the 5 strongest coins of the past 4 weeks against the 5 weakest
    m = (1 + perp.fillna(0)).cumprod().pct_change(28).where(seasoned)
    k = m.rank(axis=1)
    n = m.notna().sum(axis=1)
    w = ((k.gt(n - 5, axis=0)).astype(float) - (k <= 5).astype(float)).where(m.notna(), 0) * .1
    w = monday(w.where(n >= 12, 0), days).where(ok, 0)
    R["coinrank"], on["coinrank"] = (w * (perp - fee).fillna(0)).sum(axis=1) - turnover(w) * COST["coinrank"] * times, late.astype(float)
    ent["coinrank"] = np.concatenate([starts(w[c].abs()) for c in w])
    # world trend: 12-month direction of 32 markets, quiet markets get more, money at work = 1
    c = pd.concat({s: T.close(T.load(folder, s), range(T.day("2016-01-01"), T.day(end))) for s in COMMOD + INDEX + FX}, axis=1)
    r = c.pct_change()
    w = np.sign(c / c.shift(365) - 1) / r.rolling(90).std()
    w = monday(w.div(w.abs().sum(axis=1), axis=0), c.index)
    price = pd.Series([.0010 if s in COMMOD else .0005 for s in c], c.columns)
    R["world"] = ((w * r).sum(axis=1) - (w.diff().abs() * price).sum(axis=1) * times).reindex(days).fillna(0)
    on["world"] = ones
    ent["world"] = np.concatenate([w.index[(np.sign(w[s]) != np.sign(w[s].shift())) & (w[s] != 0)] for s in w])
    # strongest of Nasdaq, bonds and gold over 12 months, if it beat cash; decided at month end
    c = pd.concat({s: T.close(T.load(folder, s), range(T.day("2016-01-04"), T.day(end))) for s in ("QQQ", "TLT", "XAUUSD", "BIL")}, axis=1)
    y = c / c.shift(365) - 1
    best = pd.DataFrame({s: (y[s] == y.max(axis=1)).astype(float) for s in ("QQQ", "TLT", "XAUUSD")})
    month = pd.to_datetime(c.index, unit="D").month
    last = pd.Series(np.r_[month[1:] != month[:-1], False], c.index)
    w = best.where(last, np.nan).ffill().shift(2).fillna(0)
    R["rotation"] = ((w * c[list(w)].pct_change().sub(c.BIL.pct_change(), axis=0)).sum(axis=1) - turnover(w) * COST["rotation"] * times).reindex(days).fillna(0)
    on["rotation"], ent["rotation"] = ones, np.concatenate([starts(w[s]) for s in w])
    # index dips, the settings of the niche test: 5-day low above the 200-day average, stop 1.5 daily ranges, out above the 5-day average
    total, tr = 0, []
    for s in ("QQQ", "SPY"):
        d = T.load(folder, s)
        d.index //= 86400
        o, h, l, c = (d[k].to_numpy() for k in "ohlc")
        pc = np.r_[c[0], c[:-1]]
        atr = pd.Series(np.maximum(h - l, np.maximum(abs(h - pc), abs(l - pc)))).rolling(14).mean().to_numpy()
        low, m200, m5, wd = d.c.rolling(5).min().to_numpy(), d.c.rolling(200).mean().to_numpy(), d.c.rolling(5).mean().to_numpy(), (d.index.to_numpy() + 3) % 7
        x, i = np.zeros(len(d)), 200
        while i < len(d) - 1:
            if not (wd[i] < 3 and c[i] > m200[i] and c[i] <= low[i]):
                i += 1
                continue
            j, last = i + 1, o[i + 1]
            stop = last - 1.5 * atr[i]
            tr.append(d.index[j])
            x[j] -= .0002 * times
            while True:
                hit = l[j] <= stop
                px = (min(o[j], stop) if last != o[j] else stop) if hit else c[j]
                x[j] += px / last - 1
                last = px
                if hit or c[j] > m5[j] or j == len(d) - 1:
                    x[j] -= .0002 * times
                    break
                j += 1
            i = j
        total = total + .5 * pd.Series(x, d.index).reindex(days).fillna(0)
    R["dips"], on["dips"], ent["dips"] = total, ones, np.array(tr)
    return days, pd.DataFrame(R)[list(POOL)], pd.DataFrame(on)[list(POOL)], ent


@nb.njit(cache=True)
def run(k, idx, iv, have, on, r, cost, kind, caps, rows, out):
    """Worst drop of one team with every size multiplied by k. Equal risk: size = own share / own past volatility. `rows` are the days to walk, `out` gets the account value."""
    v, top, dd, m = 1.0, 1.0, 0.0, len(idx)
    was, s, tot = np.zeros(m), np.zeros(m), np.zeros(3)
    for q in range(len(rows)):
        i, n = rows[q], 0
        for j in idx:
            n += have[i, j]
        tot[:] = 0
        for b in range(m):
            j = idx[b]
            s[b] = k * iv[i, j] / n * on[i, j] if n and have[i, j] else 0.0
            tot[kind[j]] += s[b]
        x = 0.0
        for b in range(m):
            j = idx[b]
            t = tot[kind[j]]
            if t > caps[kind[j]]:
                s[b] *= caps[kind[j]] / t
            x += s[b] * r[i, j] - abs(s[b] - was[b]) * cost[j]
            was[b] = s[b]
        v *= max(1 + x, 1e-9)
        out[q] = v
        top = max(top, v)
        dd = max(dd, 1 - v / top)
    return dd


@nb.njit(cache=True)
def fit(idx, iv, have, on, r, cost, kind, caps, rows, out):
    """Growth per year at the largest size with a worst drop of 20% or less. Leaves that account curve in `out`. Returns (growth, size)."""
    lo, hi = 0.0, .001
    while run(hi, idx, iv, have, on, r, cost, kind, caps, rows, out) < .20:
        lo, hi = hi, hi * 2
        if hi > 1e4:
            lo = hi
            break
    if hi <= 1e4:
        for _ in range(22):
            mid = (lo + hi) / 2
            if run(mid, idx, iv, have, on, r, cost, kind, caps, rows, out) < .20:
                lo = mid
            else:
                hi = mid
    run(lo, idx, iv, have, on, r, cost, kind, caps, rows, out)
    return 100 * (out[-1] ** (365.25 / len(rows)) - 1), lo


@nb.njit(parallel=True, cache=True)
def fit_all(teams, sizes, iv, have, on, r, cost, kind, caps, rows):
    g = np.empty(len(teams))
    for t in nb.prange(len(teams)):
        g[t] = fit(teams[t, :sizes[t]], iv, have, on, r, cost, kind, caps, rows, np.empty(len(rows)))[0]
    return g


@nb.njit(parallel=True, cache=True)
def boot(idx, bot, iv, have, on, r, cost, kind, caps, draws):
    win = np.zeros(len(draws))
    for d in nb.prange(len(draws)):
        out = np.empty(draws.shape[1])
        win[d] = fit(idx, iv, have, on, r, cost, kind, caps, draws[d], out)[0] > fit(bot, iv, have, on, r, cost, kind, caps, draws[d], out)[0]
    return 100 * win.mean()


class Book:
    """All players over one stretch of days, ready for fast team sums. Column 14 is the bot at a constant size, column 15 and 16 are holding."""

    def __init__(self, a, folder, start, end, times=1, fee_share=1.0, fake=None):
        self.days, R, on, self.ent = pool(a, folder, end, times, fee_share)
        if fake is not None:
            R = fake(self.days, R)
        live = R * on
        vol = live.where(on.cummax() > 0).rolling(365, min_periods=60).std().shift(1)
        first = pd.Series(pd.to_datetime(self.days, unit="D").day == 1, self.days)
        iv = (1 / vol.where(vol > 0)).where(first, np.nan).ffill().fillna(0)
        R, on, iv = R.copy(), on.copy(), iv.copy()
        R["BOT"], R["BTC"], R["QQQ"] = R.bot, T.close(T.load(folder, "BTC"), self.days).pct_change().fillna(0), T.close(T.load(folder, "QQQ"), self.days).pct_change().fillna(0)
        for c in ("BOT", "BTC", "QQQ"):
            on[c], iv[c] = 1.0, 1.0
        self.cols = list(R)
        self.start, self.end = max(T.day(start), self.days[0]), T.day(end)
        self.rows = np.flatnonzero(np.asarray(self.days) >= self.start)
        self.dates = pd.to_datetime(self.days[self.rows], unit="D")
        kind = np.array([KIND.get(c, 2) for c in self.cols])
        kind[self.cols.index("BOT")] = 0
        own = {"coinhold", "coinrank", "world", "rotation", "altfees"}      # these already pay for their own trading
        cost = np.array([0 if c in own else COST.get(c, 0) for c in self.cols]) * times
        self.arr = (iv.to_numpy(), (iv.to_numpy() > 0).astype(np.int64), on.to_numpy(float), R.to_numpy(float), cost, kind, CAPS)

    def idx(self, team):
        return np.array([self.cols.index(m) for m in team])

    def line(self, team, size=None):
        out = np.empty(len(self.rows))
        if size is None:
            g, size = fit(self.idx(team), *self.arr, self.rows, out)
            dd = (1 - out / np.maximum.accumulate(np.r_[1, out])[1:]).max()
        else:
            dd = run(size, self.idx(team), *self.arr, self.rows, out)
            g = 100 * (out[-1] ** (365.25 / len(out)) - 1)
        y = pd.Series(out, self.dates).groupby(self.dates.year).last()
        return dict(growth_pct=g, drop_pct=100 * dd, total_pct=100 * (out[-1] - 1), size=size, years={int(k): round(100 * float(x), 1) for k, x in (y / y.shift().fillna(1) - 1).items()}), np.diff(np.log(np.r_[1, out]))

    def growth(self, teams):
        n = np.array([len(t) for t in teams])
        m = np.zeros((len(teams), n.max()), np.int64)
        for i, t in enumerate(teams):
            m[i, :n[i]] = self.idx(t)
        return fit_all(m, n, *self.arr, self.rows)

    def reshuffled(self, team, seed=1):
        rng, n = np.random.default_rng(seed), len(self.rows)
        d = (rng.integers(0, n, (RUNS, n // BLOCK + 1))[:, :, None] + np.arange(BLOCK)).reshape(RUNS, -1)[:, :n] % n
        return boot(self.idx(team), self.idx(("BOT",)), *self.arr, self.rows[d])

    def entries(self, m):
        e = np.asarray(self.ent[m])
        return ((e >= self.start) & (e < self.end)).sum() / (len(self.rows) / 365.25)


def books(a, folder, start, end, fake=None):
    return {k: Book(a, folder, start, end, *x, fake=fake) for k, x in dict(main=(1, 1.), double=(2, 1.), half_fee=(1, .5)).items()}


def search(B, reshuffle=True):
    """Returns (players that earn alone, all teams with their scores, locked teams)."""
    solo = {m: {k: float(np.log1p(b.arr[3][b.rows, b.cols.index(m)] * b.arr[2][b.rows, b.cols.index(m)]).sum()) for k, b in B.items()} for m in POOL}
    earns = [m for m in POOL if solo[m]["double"] > 0]
    teams = [t for n in (3, 4, 5) for t in itertools.combinations(earns, n)]
    if not teams:
        return solo, pd.DataFrame(), [], {}
    D = pd.DataFrame({k: B[k].growth(teams) for k in B}, index=range(len(teams)))
    ref = {k: B[k].growth([("BOT",), ("BTC",), ("QQQ",), FIVE]) for k in B}
    where = {frozenset(t): i for i, t in enumerate(teams)}
    margin = D.main.to_numpy() - ref["main"][0]
    mid, share = np.empty(len(teams)), np.empty(len(teams))
    for i, t in enumerate(teams):
        s = frozenset(t)
        near = [s - {x} for x in t] + [s | {y} for y in earns if y not in s] + [(s - {x}) | {y} for x in t for y in earns if y not in s]
        q = margin[[where[z] for z in near if z in where]]
        mid[i], share[i] = np.median(np.r_[margin[i], q]), (q > 0).mean() if len(q) else 0
    D["mid"], D["near"] = mid, share
    per = {m: B["main"].entries(m) for m in earns}
    D["entries"] = [sum(per[m] for m in t) for t in teams]
    D["good"] = ((D.main >= 1.1 * ref["main"][0]) & (D.main > max(ref["main"][1:3])) & (D.main >= .9 * ref["main"][3]) & (D.double > ref["double"][0]) & (D.half_fee > ref["half_fee"][0]) & (D.near >= .5) & (D.entries >= 50))
    D["team"] = teams
    locked, lines = [], [(FIVE, B["main"].line(FIVE)[1])]
    for i in D[D.good].sort_values(["mid", "main"], ascending=False).index:
        t = teams[i]
        x = B["main"].line(t)[1]
        if any(np.corrcoef(x, y)[0, 1] > ALIKE or len(set(t) - set(u)) < 2 for u, y in lines):
            continue
        p = B["main"].reshuffled(t) if reshuffle else 100
        if p < 80:
            continue
        locked.append((t, p, max(np.corrcoef(x, y)[0, 1] for _, y in lines)))
        lines.append((t, x))
        if len(locked) == MOST:
            break
    return solo, D, locked, ref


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
        B = books(a, a.data / "practice", T.START, T.CUT)
        solo, D, locked, ref = search(B)
        print("bot, hold Bitcoin, hold Nasdaq, team of five:", {k: v.round(1).tolist() for k, v in ref.items()})
        for m in POOL:
            x = B["main"].line((m,))[0]
            print(f"{NAMES[m]:28s} alone, whole period {100 * (np.exp(solo[m]['main']) - 1):7.1f}% double costs {100 * (np.exp(solo[m]['double']) - 1):7.1f}% entries/y {B['main'].entries(m):5.0f} growth at 20% drop {x['growth_pct']:.1f}")
        print(f"{len(D)} teams, {int(D.good.sum())} pass the bar before the difference rule and the reshuffles; {int((D.main > ref['main'][0]).sum())} beat the bot; {int((D.main >= ref['main'][3]).sum())} beat the team of five")
        rows = []
        for t, p, c in locked:
            x = B["main"].line(t)[0]
            d = D[D.team == t].iloc[0]
            rows.append(dict(team=list(t), name=nice(t), **x, double=d.double, half_fee=d.half_fee, near=d.near, mid=d.mid, entries=d.entries, reshuffled=p, most_alike=c))
            print(f"LOCKED {nice(t)}: {x['growth_pct']:.1f}% double {d.double:.1f} half fee {d.half_fee:.1f} reshuffled {p:.0f}% alike {c:.2f} entries {d.entries:.0f} {x['years']}")
        keep = D.sort_values("main", ascending=False)
        FOUND.write_text(json.dumps(dict(plan="results/plans/2026-12-25_Search_Round4_plan.md", years=f"{T.START} to 2022", yardsticks={k: dict(zip(("bot", "hold Bitcoin", "hold Nasdaq", "team of five"), v.round(2).tolist())) for k, v in ref.items()},
                                         players={m: {k: round(100 * (np.exp(v) - 1), 1) for k, v in solo[m].items()} for m in POOL}, sizes=dict(five=B["main"].line(FIVE)[0]["size"], bot=B["main"].line(("BOT",))[0]["size"]),
                                         locked=rows, teams=[["+".join(x.team), round(x.main, 1), round(x.double, 1), round(x.half_fee, 1), round(x.near, 2), round(x.entries), bool(x.good)] for x in keep.itertuples()]),
                                    default=float) + "\n")
    if a.luck:
        luck(a, range(*a.luck))
    if a.check:
        if CHECKED.exists():
            raise SystemExit("The kept-aside years were already opened. No second look.")
        found = json.loads(FOUND.read_text())
        B = books(a, a.data / "sealed", T.CUT, T.END)
        teams = [tuple(x["team"]) for x in found["locked"]]
        G = {k: b.growth(teams + [FIVE, ("BOT",), ("BTC",), ("QQQ",)]) for k, b in B.items()}
        bot, five = {k: g[-3] for k, g in G.items()}, G["main"][-4]
        rows = []
        for i, t in enumerate(teams + [FIVE]):
            x, p = B["main"].line(t)[0], B["main"].reshuffled(t)
            size = found["locked"][i]["size"] if i < len(teams) else found["sizes"]["five"]
            f = B["main"].line(t, size)[0]
            ok = dict(better_than_bot=x["growth_pct"] >= 1.1 * bot["main"], better_than_holding=x["growth_pct"] > max(G["main"][-2:]), double_costs=G["double"][i] > bot["double"], half_the_fee=G["half_fee"][i] > bot["half_fee"],
                      reshuffled=p >= 90, all_years=min(x["years"].values()) > 0)
            ok = {k: bool(v) for k, v in ok.items()}
            rows.append(dict(team=list(t), name=nice(t), **x, double=G["double"][i], half_fee=G["half_fee"][i], reshuffled=p, size_fixed_before=f, checks=ok, passed=all(ok.values()), as_good_as_five=bool(x["growth_pct"] >= .9 * five)))
            print(f"{'PASS' if all(ok.values()) else 'miss'} {nice(t)}: {x['growth_pct']:.1f}% double {G['double'][i]:.1f} half fee {G['half_fee'][i]:.1f} reshuffled {p:.0f}% {x['years']} | size fixed before: {f['growth_pct']:.1f}% a year, drop {f['drop_pct']:.1f}%, total {f['total_pct']:.0f}% |", [k for k, v in ok.items() if not v])
        f = B["main"].line(("BOT",), found["sizes"]["bot"])[0]
        print("bot, hold Bitcoin, hold Nasdaq:", G["main"][-3:].round(1), "bot with the size fixed before:", {k: round(f[k], 1) for k in ("growth_pct", "drop_pct", "total_pct")})
        CHECKED.write_text(json.dumps(dict(years="2023 to 2025", opened="2026-12-25", yardsticks={k: dict(zip(("bot", "hold Bitcoin", "hold Nasdaq"), g[-3:].round(2).tolist())) for k, g in G.items()}, bot_size_fixed_before=f, rows=rows), indent=1, default=float) + "\n")


def luck(a, seeds):
    """The same search with players that earn nothing: every line except the Bitcoin bot loses its average gain and is shifted in time."""
    n = []
    for s in seeds:
        rng = np.random.default_rng(s)
        shift = {m: int(rng.integers(100, 1200)) for m in POOL}

        def fake(days, R):
            R = R.copy()
            for m in POOL:
                if m != "bot":
                    x = R[m].to_numpy().copy()
                    k = np.flatnonzero(x != 0)
                    x[k] -= x[k].mean()
                    R[m] = np.roll(x, shift[m])
            return R
        B = LUCK_BOOKS(a, fake)
        got = search(B, reshuffle=True)
        n.append((int(got[1].good.sum()) if len(got[1]) else 0, len(got[2])))
        print("luck seed", s, *n[-1], flush=True)
    n = np.array(n)
    print(f"luck, {len(n)} searches with players that earn nothing: teams over the bar on average {n[:, 0].mean():.1f}, locked on average {n[:, 1].mean():.2f}, at least one locked in {100 * (n[:, 1] > 0).mean():.0f}%, five or more in {100 * (n[:, 1] >= 5).mean():.0f}%")


CACHE = {}


def LUCK_BOOKS(a, fake):
    """Reads the prices once, then only swaps the lines."""
    global pool
    real = pool
    for x in ((1, 1.), (2, 1.), (1, .5)):
        if x not in CACHE:
            CACHE[x] = real(a, a.data / "practice", T.CUT, *x)
    pool = lambda a, folder, end, times=1, fee_share=1.0: CACHE[times, fee_share]  # noqa: E731
    try:
        return books(a, a.data / "practice", T.START, T.CUT, fake)
    finally:
        pool = real


def test(a):
    """Nothing looks ahead, the fast sums equal round 3's, and basic facts. Prints no team result."""
    full, cut = pool(a, a.data / "practice", T.CUT), pool(a, a.data / "practice", "2021-06-01")
    n = len(cut[0]) - 10
    for x, y in ((full[1], cut[1]), (full[2], cut[2])):
        for m in POOL:
            assert np.allclose(x[m].iloc[:n], y[m].iloc[:n]), f"{m} changes when the future is hidden"
    B = Book(a, a.data / "practice", T.START, T.CUT)
    old = {r["version"]: r["growth_pct"] for r in json.loads(T.FOUND.read_text())["rows"]}
    g = B.growth([FIVE, ("BOT",), ("BTC",), ("QQQ",)])
    assert np.allclose(g, [old["team / all five / equal risk"], old["bot"], old["hold Bitcoin"], old["hold Nasdaq"]], atol=.02), (g, old)
    print("no look-ahead, and the same team of five as round 3. Biggest one-day moves per player:", {m: f"{100 * full[1][m].min():.1f}/{100 * full[1][m].max():.1f}%" for m in POOL})


if __name__ == "__main__":
    main()
