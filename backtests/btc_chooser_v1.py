"""Bot, hold or cash: can a chooser beat the Bitcoin bot? Hindsight ceiling plus 14 real choosers.

Plain English: every week or month pick one of three: run the bot, hold Bitcoin, or sit in cash. First with perfect hindsight
(a ceiling nobody can trade), then with rules that only know the past.
Plan (committed before the run): results/plans/2026-12-25_BTC_Chooser_v1_plan.md. 2026 is never loaded.
Data: python backtests/coin_data.py --out /tmp/coins --coins BTC,ETH ; MVRV from github.com/coinmetrics/data csv/btc.csv, csv/eth.csv
Usage: python backtests/btc_chooser_v1.py --coins /tmp/coins --exness /folder/with/BTCUSDm_csv --mvrv /folder/with/btc.csv_and_eth.csv
       add --exam /path/bitstamp.csv.gz --locked A|week,... for the one exam on 2013 to March 2018
"""
from __future__ import annotations

import argparse
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backtests"))
import btc_hold_switch_v1 as S  # noqa: E402
import coins_trend_v1 as X  # noqa: E402
import niche_ideas_v1 as N  # noqa: E402
import niche_lib as L  # noqa: E402

OUT = ROOT / "results" / "2026-12-25_BTC_Chooser_v1.json"
CASH, BOT, HOLD = 0, 1, 2
RISK, HARD_STOP, DROP, RUNS, DAY = .025, .20, .20, 1000, 1440
RULES, RHYTHMS = ["A", "B", "C30", "C90", "M", "L", "V"], ["week", "month"]
VS = [(r, h) for r in RULES for h in RHYTHMS]
START = "2018-03-22"


class World:
    """4-hour bars, the bot's paper account, the hold and the daily signals of one market."""

    def __init__(self, m, warm, mvrv, start, cost_x=1.0, swap=False):
        B = N.h4_bars(m)
        self.O, self.H, self.L, self.C, self.T = (B[k] for k in "OHLCT")
        i = B["i1"]
        self.fee = (m.spr[i] / m.c[i] / 2 + L.COSTS[m.name]["slip_pct"] / 100) * cost_x
        self.day = self.T // DAY
        self.j0 = int(np.searchsorted(self.T, L.to_min(start)))
        dt = pd.to_datetime(self.T * 60_000_000_000)
        self.year = np.asarray(dt.year)
        self.night = np.where(self.T % DAY == 1200, np.array([1, 1, 1, 1, 3, 0, 0])[np.asarray(dt.weekday)], 0) * (S.SWAP if swap else 0)
        self.bot_stream()
        pc = np.r_[self.O[0], self.C[:-1]]
        self.rh = self.C / pc - 1 - self.night
        new = np.r_[True, self.day[1:] != self.day[:-1]]
        self.dec = {"week": new & (np.asarray(dt.weekday) == 0), "month": new & (np.asarray(dt.day) == 1)}
        for q in self.dec.values():
            q[self.j0] = True
        self.signals(m, warm, mvrv)

    def bot_stream(self):
        """The frozen demo rules as an account at RISK: return and open position (share of the account) for every bar."""
        O, H, Lo, C, T, fee, night = (x.tolist() for x in (self.O, self.H, self.L, self.C, self.T, self.fee, self.night))
        pc = np.r_[self.C[0], self.C[:-1]]
        tr = np.maximum(self.H - self.L, np.maximum(abs(self.H - pc), abs(self.L - pc)))
        prev = lambda s: s.shift(1).tolist()  # noqa: E731
        atr, sma = prev(pd.Series(tr).rolling(20).mean()), prev(pd.Series(self.C).rolling(200).mean())
        hh, ll = prev(pd.Series(self.H).rolling(20).max()), prev(pd.Series(self.L).rolling(20).min())
        eq, b, side, stop, ext = 1.0, 0.0, 0, 0.0, 0.0
        r, ex, self.trades = np.zeros(len(O)), np.zeros(len(O)), []
        last = C[0]
        for j in range(220, len(O)):
            e0, done, last = eq, False, C[j - 1]
            if side:
                px = O[j] if (stop - O[j]) * side >= 0 else (stop if (stop - (Lo[j] if side > 0 else H[j])) * side >= 0 else None)
                if px is not None:
                    eq += b * (px - last) - abs(b) * px * fee[j]
                    b, side, done = 0.0, 0, True
            elif T[j] % DAY != 1200:
                up, dn = H[j] > hh[j] and C[j - 1] > sma[j], Lo[j] < ll[j] and C[j - 1] < sma[j]
                if up != dn:
                    side = 1 if up else -1
                    fill = max(O[j], hh[j]) if up else min(O[j], ll[j])
                    stop, ext = fill - side * 2 * atr[j], (H[j] if up else Lo[j])
                    b = side * RISK * eq / (2 * atr[j])
                    eq -= abs(b) * fill * fee[j]
                    last = fill
                    self.trades.append((T[j], side))
                    if (stop - (Lo[j] if up else H[j])) * side >= 0:
                        eq += b * (stop - fill) - abs(b) * stop * fee[j]
                        b, side, done = 0.0, 0, True
            if side and not done:
                ext = max(ext, H[j]) if side > 0 else min(ext, Lo[j])
                t = ext - side * 4 * atr[j]
                stop = max(stop, t) if side > 0 else min(stop, t)
                eq += b * (C[j] - last) - max(b, 0) * C[j] * night[j]
            r[j], ex[j] = eq / e0 - 1, abs(b) * C[j] / eq
        self.rb, self.ex = r, ex

    def signals(self, m, warm, mvrv):
        d = L.daily_from_m1(m, False).set_index("d")
        d.index = (pd.DatetimeIndex(d.index) - pd.Timestamp("1970-01-01")).days
        w = warm[warm.index < d.index[0]]
        d = pd.concat([w, d[["open", "high", "low", "close"]]])
        d = d.reindex(range(d.index[0], d.index[-1] + 1)).ffill()
        c, pc = d.close, d.close.shift(1)
        tr = pd.concat([d.high - d.low, (d.high - pc).abs(), (d.low - pc).abs()], axis=1).max(axis=1)
        atr = tr.rolling(14).mean() / c
        mid = atr.rolling(365, min_periods=30).median()
        f = pd.DataFrame(dict(up=c / c.rolling(200).mean() - 1, r30=c / c.shift(30) - 1,
                              er=(c - c.shift(30)).abs() / c.diff().abs().rolling(30).sum(), wild=atr / mid - 1))
        f["mvrv"] = np.log(mvrv.reindex(f.index).ffill().shift(1))           # published a day later
        f["cheap"] = mvrv.expanding(365).rank(pct=True).reindex(f.index).ffill().shift(1)
        f = f.reindex(self.day - 1).reset_index(drop=True)                   # only days already closed
        lb, lh = np.cumsum(np.log1p(self.rb)), np.cumsum(np.log1p(self.rh))
        for n in (30, 90):
            f[f"b{n}"], f[f"h{n}"] = (np.r_[np.full(n * 6 + 1, np.nan), x[n * 6:-1] - x[:-n * 6 - 1]] for x in (lb, lh))
        self.f, self.lb, self.lh = f, lb, lh
        assert not f[["up", "r30", "er", "wild", "mvrv", "cheap"]].iloc[self.j0:].isna().any().any()

    # ---- choices, one per bar; they only change at decision bars ----
    def choose(self, rule, rhythm, teacher=None):
        f, at = self.f, np.flatnonzero(self.dec[rhythm])
        at = at[at >= self.j0]
        up, wild, ch = (f[k].to_numpy()[at] for k in ("up", "wild", "cheap"))
        a = np.where(up > 0, HOLD, np.where(wild > 0, CASH, BOT))
        b = np.where(wild <= 0, BOT, np.where(up > 0, HOLD, CASH))
        m = np.where(ch <= 1 / 3, HOLD, np.where(ch <= 2 / 3, BOT, CASH))

        def winner(n):
            x, y = np.nan_to_num(f[f"b{n}"].to_numpy()[at]), np.nan_to_num(f[f"h{n}"].to_numpy()[at])
            return np.where(np.maximum(x, y) <= 0, CASH, np.where(x >= y, BOT, HOLD))
        if rule == "V":
            v = np.stack([a, b, winner(90), m])
            n = np.stack([(v == k).sum(0) for k in (CASH, BOT, HOLD)])
            top = n.max(0)
            p = np.where((n == top).sum(0) > 1, BOT, n.argmax(0))
        elif rule == "L":
            p = self.learn(at, rhythm, teacher)
        else:
            p = dict(A=a, B=b, M=m).get(rule) if rule in "ABM" else winner(int(rule[1:]))
        return self.spread(at, p)

    def spread(self, at, p):
        out = np.zeros(len(self.T), int)
        out[at[0]:] = np.asarray(p)[np.searchsorted(at, np.arange(at[0], len(self.T)), side="right") - 1]
        return out

    def table(self, at):
        x = self.f[["up", "r30", "er", "wild", "b90", "mvrv"]].to_numpy()[at]
        end = np.r_[at[1:] - 1, len(self.T) - 1]
        y = np.stack([z[end] - z[at - 1] for z in (self.lb, self.lh)], 1)
        return np.nan_to_num(x), y

    def learn(self, at, rhythm, teacher):
        x, y = self.table(at)
        if teacher is not None:
            tat = np.flatnonzero(teacher.dec[rhythm])
            tx, ty = teacher.table(tat[tat >= teacher.j0])
            return ridge(tx, ty, x)
        n0 = 52 if rhythm == "week" else 12
        return [BOT if k < n0 else int(ridge(x[:k], y[:k], x[k:k + 1])[0]) for k in range(len(at))]

    def play(self, mode):
        """Account returns for a list of choices, with switching costs and the hold's hard stop."""
        j0 = self.j0
        md = np.array(mode)
        prev = np.r_[CASH, md[j0:-1]]
        for s in np.flatnonzero((md[j0:] == HOLD) & (prev != HOLD)) + j0:    # hard stop per stretch of holding
            e = s
            while True:
                stretch = np.flatnonzero(md[e:] != HOLD)
                end = e + (stretch[0] if len(stretch) else len(md) - e)
                hit = np.flatnonzero(self.L[e:end] <= self.O[e] * (1 - HARD_STOP))
                if not len(hit):
                    break
                k = e + hit[0]
                self_dec = np.flatnonzero(self.stop_dec[k + 1:end])
                nxt = k + 1 + self_dec[0] if len(self_dec) else end
                self.stopped[k] = (min(self.O[k], self.O[e] * (1 - HARD_STOP))) / (self.C[k - 1] if k > e else self.O[k]) - 1
                md[k + 1:nxt] = CASH
                e = nxt
                if e >= end:
                    break
        r = np.where(md == HOLD, self.rh, np.where(md == BOT, self.rb, 0.0))
        for k, v in self.stopped.items():
            r[k] = v - self.fee[k]
        out = md.copy()
        for k in self.stopped:
            out[k] = -1                                                      # already sold at the stop
        was, now = np.r_[CASH, out[:-1]], md
        k = np.flatnonzero(now != np.where(was == -1, CASH, was))
        k = k[k > j0]
        left = np.where(was == HOLD, 1.0, np.where(was == BOT, np.r_[0, self.ex[:-1]], 0.0))
        inn = np.where(now == HOLD, 1.0, np.where(now == BOT, np.r_[0, self.ex[:-1]], 0.0))
        r[k] -= self.fee[k] * (left[k] + inn[k])
        if md[j0] == HOLD:
            r[j0] -= self.fee[j0]
        return r[j0:], len(k), len(self.stopped)

    def run(self, mode, rhythm):
        self.stopped, self.stop_dec = {}, self.dec[rhythm]
        return self.play(mode)


def ridge(tx, ty, x, pen=10.0):
    mu, sd = tx.mean(0), tx.std(0) + 1e-9
    a, y0 = (tx - mu) / sd, ty.mean(0)
    w = np.linalg.solve(a.T @ a + pen * np.eye(a.shape[1]), a.T @ (ty - y0))
    p = (x - mu) / sd @ w + y0                                               # columns: bot, hold
    return np.where(p.max(1) <= 0, CASH, np.where(p[:, 0] >= p[:, 1], BOT, HOLD))


def drop(r, k=1.0):
    v = np.cumprod(np.r_[1.0, np.maximum(1 + k * r, 1e-9)])
    return float((1 - v / np.maximum.accumulate(v)).max()), float(v[-1])


def score(r):
    """Growth per year sized to a 20% worst drop, plus the plain result."""
    lo, hi = 0.0, 1.0
    if not np.any(r):
        return dict(growth20=0.0, scale=0.0, end100=100.0, drop=0.0)
    while drop(r, hi)[0] < DROP and hi < 64:
        hi *= 2
    for _ in range(18):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if drop(r, mid)[0] < DROP else (lo, mid)
    d, v = drop(r)
    g = drop(r, lo)[1] ** (365.25 * 6 / len(r)) - 1
    return dict(growth20=round(100 * g, 2), scale=round(lo, 3), end100=round(100 * v, 1), drop=round(100 * d, 1))


W = {}


def moved(a):
    """The same calendar of choices, moved by some days and wrapped around."""
    v, days, name = a
    w = W[name]
    md = np.array(W["modes"][name][v])
    md[w.j0:] = np.roll(md[w.j0:], days * 6)
    return score(w.run(md, v[1])[0])["growth20"]


def benches(w):
    n = len(w.T)
    b = w.rb[w.j0:]
    h = w.rh[w.j0:].copy()
    h[0] -= w.fee[w.j0]
    assert n
    return dict(bot=b, hold=h, mix=(b + h) / 2)


def hindsight(w):
    """Perfect choices and partly right choices, for four rhythms."""
    dt = pd.Series(pd.to_datetime(w.T * 60_000_000_000))
    keys = dict(week=(w.T // DAY + 3) // 7, month=dt.dt.year * 12 + dt.dt.month, quarter=dt.dt.year * 4 + dt.dt.quarter, year=dt.dt.year)
    out, rng = {}, np.random.default_rng(2512)
    for nm, k in keys.items():
        k = np.asarray(k)[w.j0:]
        at = np.flatnonzero(np.r_[True, k[1:] != k[:-1]])
        g = lambda r: np.add.reduceat(np.log1p(r), at)  # noqa: E731
        val = np.stack([np.zeros(len(at)), g(w.rb[w.j0:]), g(w.rh[w.j0:])])
        best = val.argmax(0)
        off, ln = at + w.j0, np.diff(np.r_[at, len(k)])
        # plain streams here: no hard stop, switching costs charged
        rr = np.stack([np.zeros(len(k)), w.rb[w.j0:], w.rh[w.j0:]])
        ee = np.stack([np.zeros(len(k)), np.r_[0, w.ex[w.j0:-1]], np.ones(len(k))])

        def acct(ch):
            m = np.repeat(ch, ln)
            r = rr[m, np.arange(len(k))].copy()
            sw = np.flatnonzero(m[1:] != m[:-1]) + 1
            r[sw] -= w.fee[w.j0 + sw] * (ee[m[sw - 1], sw] + ee[m[sw], sw])
            return r
        curve = {}
        for p in (np.arange(.30, 1.001, .05) if nm != "year" else []):
            q = []
            for _ in range(200 if nm != "week" else 100):
                miss = rng.random(len(at)) >= p
                q.append(score(acct(np.where(miss, (best + rng.integers(1, 3, len(at))) % 3, best))))
            curve[round(float(p), 2)] = dict(growth20=round(float(np.median([z["growth20"] for z in q])), 1), end100=round(float(np.median([z["end100"] for z in q]))),
                                             lucky_low=round(float(np.percentile([z["growth20"] for z in q], 10)), 1))
        out[nm] = dict(perfect=score(acct(best)), decisions=len(at), share={n_: round(float((best == i).mean()), 2) for i, n_ in enumerate(("cash", "bot", "hold"))},
                       curve=curve)
        out[nm]["_best"], out[nm]["_at"] = best, off
    return out


def warmup(coins, coin, before):
    z = np.load(Path(coins) / f"{coin}.npz")
    k = z["t"] < L.to_min(before)
    s = pd.DataFrame(dict(d=z["t"][k] // DAY, open=z["o"][k], high=z["h"][k], low=z["l"][k], close=z["c"][k]))
    return s.groupby("d").agg(dict(open="first", high="max", low="min", close="last"))


def load_mvrv(folder, coin):
    d = pd.read_csv(Path(folder) / f"{coin.lower()}.csv", usecols=["time", "CapMVRVCur"], low_memory=False)
    d = d[d.time < L.HOLDOUT].dropna()
    return pd.Series(d.CapMVRVCur.to_numpy(float), index=(pd.to_datetime(d.time) - pd.Timestamp("1970-01-01")).dt.days.to_numpy())


def verdict(w, name, v, rs, B, runs=RUNS):
    """Lines 1 to 3 for one version."""
    s, n = score(rs[0]), (len(w.T) - w.j0) // 6
    days = np.random.default_rng(12345).integers(30, n - 30, runs).tolist()
    with ProcessPoolExecutor(4) as ex:
        rnd = np.array(list(ex.map(moved, [(v, d, name) for d in days], chunksize=25)))
    beats = float((s["growth20"] > rnd).mean() * 100)
    ok = [s["growth20"] >= 1.1 * B["bot"]["growth20"] and s["growth20"] > B["hold"]["growth20"], s["growth20"] > B["mix"]["growth20"], beats >= 95]
    return s, round(beats, 1), round(float(np.median(rnd)), 1), ok


def main():
    ap = argparse.ArgumentParser()
    for k in ("coins", "exness", "mvrv"):
        ap.add_argument("--" + k, required=True)
    ap.add_argument("--exam")
    ap.add_argument("--locked", default="")
    a = ap.parse_args()
    ex = L.load_m1("BTC", Path(a.exness) / N.FILES["BTC"])
    k = ex.t < L.to_min(L.HOLDOUT)
    m = L.M1("BTC", *(q[k] for q in (ex.t, ex.o, ex.h, ex.l, ex.c, ex.spr)))
    warm, mv = warmup(a.coins, "BTC", "2018-02-10"), load_mvrv(a.mvrv, "BTC")
    w = World(m, warm, mv, START)
    if a.exam:
        return exam(a, w, mv)
    L.BTC_SWAP_MODE = "real_pct"
    ref = {(t["t"], t["side"]) for t in X.frozen(m, "BTC")}
    same = len(ref & set(w.trades))
    print("engine check:", same, "of", len(ref), "frozen trades,", len(w.trades), "here")
    assert same >= len(ref) - 1
    em = X.load_coin(a.coins, "ETH")
    e = World(em, warmup(a.coins, "ETH", X.START), load_mvrv(a.mvrv, "ETH"), START)
    fee = World(m, warm, mv, START, swap=True)
    out = dict(test_id="2026-12-25_BTC_CHOOSER_v1", script="backtests/btc_chooser_v1.py", start=START, end="2025-12-31", risk_pct=RISK * 100, cases={})
    W.update(btc=w, modes=dict(btc={v: w.choose(*v) for v in VS}))
    B = {n: score(r) for n, r in benches(w).items()}
    BF = {n: score(r) for n, r in benches(fee).items()}
    BE = {n: score(r) for n, r in benches(e).items()}
    yr = w.year[w.j0:]
    half = [yr < 2022, yr >= 2022]
    bh = [score(benches(w)["bot"][h])["growth20"] for h in half]
    for n in B:
        print(f"{n:<8}{B[n]}  fee {BF[n]['growth20']}  ETH {BE[n]['growth20']}")
    print("bot halves", bh)
    H = hindsight(w)
    best = {r: H[r] for r in RHYTHMS}
    for nm, h in H.items():
        print(nm, h["perfect"], h["decisions"], h["share"], {p: (q["growth20"], q["end100"]) for p, q in h["curve"].items()})
    rows = {}
    for v in VS:
        rs = w.run(W["modes"]["btc"][v], v[1])
        s, beats, med, ok = verdict(w, "btc", v, rs, B)
        hs = [score(rs[0][h])["growth20"] for h in half]
        md = W["modes"]["btc"][v]
        hit = float((md[best[v[1]]["_at"]] == best[v[1]]["_best"]).mean())
        se = score(e.run(e.choose(*v), v[1])[0])
        sf = score(fee.run(fee.choose(*v), v[1])[0])
        rows["|".join(v)] = dict(s, beats=beats, random_median=med, halves=hs, eth=se["growth20"], fee=sf["growth20"], switches=rs[1], stops=rs[2], hit=round(hit, 3),
                                 share={n: round(float((md[w.j0:] == i).mean()), 2) for i, n in enumerate(("cash", "bot", "hold"))}, ok=ok)
    for v in VS:
        r, o = rows["|".join(v)], rows["|".join((v[0], "month" if v[1] == "week" else "week"))]
        r["ok"] = [bool(q) for q in r["ok"] + [r["halves"][0] > bh[0] and r["halves"][1] > bh[1], o["growth20"] > B["bot"]["growth20"], r["eth"] > BE["bot"]["growth20"]]]
        print(v, {k_: q for k_, q in r.items()})
    lock = sorted((k_ for k_, r in rows.items() if all(r["ok"])), key=lambda k_: -rows[k_]["growth20"])[:3]
    for h in H.values():
        h.pop("_best"), h.pop("_at")
    out.update(benchmarks=B, benchmarks_fee=BF, benchmarks_eth=BE, bot_halves=bh, hindsight=H, versions=rows, locked=lock)
    OUT.write_text(json.dumps(out, indent=1))
    print("LOCKED:", lock or "none")


def exam(a, teacher, mv):
    d = pd.read_csv(a.exam)
    d = d[d.timestamp < L.to_min(START) * 60]
    t, c = d.timestamp.to_numpy() // 60, d.close.to_numpy(float)
    m = L.M1("COIN", t, *(d[k].to_numpy(float) for k in ("open", "high", "low")), c, c * L.COSTS["COIN"]["spread_pct"] / 100)
    none = pd.DataFrame(columns=["open", "high", "low", "close"], dtype=float)
    out = {}
    for x in (1.0, 4.0):
        w = World(m, none, mv, "2013-01-01", cost_x=x)
        name = f"exam{x:g}"
        B = {n: score(r) for n, r in benches(w).items()}
        print(name, B)
        vs = [tuple(v.split("|")) for v in a.locked.split(",")]
        W[name] = w
        W.setdefault("modes", {})[name] = {v: w.choose(*v, teacher=teacher) for v in vs}
        out[name] = dict(benchmarks=B, versions={"|".join(v): verdict(w, name, v, w.run(W["modes"][name][v], v[1]), B) for v in vs})
        print(out[name]["versions"])
    OUT.with_name(OUT.stem + "_exam.json").write_text(json.dumps(out, indent=1, default=bool))


if __name__ == "__main__":
    main()
