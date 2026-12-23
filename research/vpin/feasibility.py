"""VPIN feasibility study: data checks, a rough copy of the paper's test, and expected move against cost.

Plain English: before building anything, this asks (1) can we rebuild VPIN from free Binance data, (2) do Binance and
Exness clocks and prices line up, (3) does a high VPIN come before bigger moves, also when we already know how wild and
busy the market is, and (4) are those moves big enough to pay Exness's costs.

It places no trades and looks at the SIZE of later moves, never their direction. Predictive questions use only the
paper's own window (18 Apr 2020 to 30 Dec 2022). 2018-Apr 2020 and 2023-2025 stay unseen for VPIN. 2026: not loaded,
except the spread column of the Exness file for today's cost.

Usage: python research/vpin/vpin_lib.py --out /tmp/vpin
       python research/vpin/feasibility.py --vpin /tmp/vpin --exness <BTCUSDm M1 csv> [--aggcheck]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import vpin_lib as V  # noqa: E402

W0, W1 = "2020-04-18", "2022-12-31"
BLK = 480
OUT = HERE.parents[1] / "results" / "2026-12-23_BTC_VPIN_feasibility.json"


def mins(s):
    return int(pd.Timestamp(s).timestamp() // 60)


def year(t):
    return pd.to_datetime(np.asarray(t) * 60, unit="s").year


def ols(y, X, lags=9):
    """OLS with Newey-West t-values (they allow for neighbouring rows being alike)."""
    b = np.linalg.lstsq(X, y, rcond=None)[0]
    e = y - X @ b
    inv = np.linalg.inv(X.T @ X)
    u = X * e[:, None]
    S = u.T @ u
    for k in range(1, lags + 1):
        g = u[k:].T @ u[:-k]
        S += (1 - k / (lags + 1)) * (g + g.T)
    se = np.sqrt(np.diag(inv @ S @ inv))
    return b, b / se, 1 - e.var() / y.var()


# ---------- 1. clocks and prices ----------
def load_exness(path):
    x = pd.read_csv(path, sep="\t")
    x.columns = [c.strip("<>").lower() for c in x.columns]
    ts = pd.to_datetime(x["date"] + " " + x["time"], format="%Y.%m.%d %H:%M:%S")
    x["t"] = (ts - pd.Timestamp("1970-01-01")) // pd.Timedelta(minutes=1)
    return x


def alignment(d, x):
    x = x[x.t < mins("2026-01-01")]
    m = x[["t", "close"]].merge(d[["t", "c"]], on="t")
    rows = {}
    for y in range(2018, 2026):
        k = m[year(m.t) == y]
        full = np.arange(k.t.iloc[0], k.t.iloc[-1] + 1)
        a = np.log(k.set_index("t").close.reindex(full)).diff().values
        b = np.log(k.set_index("t").c.reindex(full)).diff().values
        cor = {}
        for lag in (-60, -2, -1, 0, 1, 2, 60):          # lag > 0: Exness moves later than Binance
            p, q = (a[lag:], b[:len(b) - lag]) if lag > 0 else (a[:lag], b[-lag:]) if lag < 0 else (a, b)
            g = np.isfinite(p) & np.isfinite(q)
            cor[lag] = round(float(np.corrcoef(p[g], q[g])[0, 1]), 3)
        gap = (k.close / k.c - 1) * 100
        rows[y] = dict(corr_by_lag_min=cor, gap_pct_median=round(float(gap.median()), 3),
                       gap_pct_5=round(float(gap.quantile(.05)), 3), gap_pct_95=round(float(gap.quantile(.95)), 3),
                       shared_minutes_pct=round(len(k) / len(full) * 100, 1))
    return rows


def costs(x):
    s = x[(x.t >= mins("2021-01-01")) & (x.spread > 0)]
    pct = s.spread * 0.01 / s.close * 100
    g = pct.groupby(year(s.t))
    return {int(y): dict(spread_pct_median=round(float(v.median()), 4), spread_pct_95=round(float(v.quantile(.95)), 4))
            for y, v in g}


# ---------- 2. the paper's question ----------
def blocks(d, v):
    """One row per 8-hour block. x-columns are known at the block's start; y-columns happen inside it."""
    t = np.arange(mins(W0) - 40 * 1440, mins(W1), BLK)
    c = pd.Series(d.c.values, d.t.values).reindex(np.arange(t[0] - 1, t[-1] + BLK)).ffill().values
    vol = pd.Series(d.vol.values, d.t.values).reindex(np.arange(t[0], t[-1] + BLK)).fillna(0).values.reshape(len(t), BLK)
    r = np.diff(np.log(c)).reshape(len(t), BLK) * 100                        # 1-minute returns, %
    rv = (r ** 2).sum(1)
    bv = np.pi / 2 * BLK / (BLK - 1) * (np.abs(r[:, 1:]) * np.abs(r[:, :-1])).sum(1)
    sgn = np.sign(r[np.arange(len(t)), np.abs(r).argmax(1)])
    b = pd.DataFrame({"t": t, "ret": r.sum(1), "rv": rv, "jump": sgn * np.sqrt(np.abs(rv - bv)), "vol": vol.sum(1)})
    b["vpin"] = V.at(v, t)                                                   # honest: known at the start
    start = np.r_[np.full(15, v.t_end.iloc[0]), v.t_end.values[:-15]]        # rough start of each 16-parcel window
    b["vpin_avg_start"] = pd.Series(v.vpin.values).groupby(start // BLK).mean().reindex(t // BLK).values
    b["vpin_avg_end"] = pd.Series(v.vpin.values).groupby(v.t_end.values // BLK).mean().reindex(t // BLK).values
    return b


def paper_test(b):
    out = {}
    w = (b.t >= mins(W0)).values
    dt = pd.to_datetime(b.t * 60, unit="s")
    D = np.column_stack([np.ones(len(b))] + [(dt.dt.dayofweek == k).astype(float) for k in range(6)]
                        + [(dt.dt.hour == h).astype(float) for h in (8, 16)])
    lag = lambda s, k: s.shift(k).values
    # A. like the paper: jump size on 6 lags of VPIN and of itself, no control for wildness
    for name, y in (("signed_jump", b.jump), ("jump_size", b.jump.abs())):
        for vn in ("vpin_avg_start", "vpin_avg_end"):
            X = np.column_stack([lag(b[vn], k) for k in range(1, 7)] + [lag(y, k) for k in range(1, 7)] + [D])
            g = w & np.isfinite(X).all(1)
            be, tv, r2 = ols(y.values[g], X[g])
            sd = b[vn][g].std()
            out[f"{name}|{vn}"] = dict(effect_of_1sd_pct=[round(float(z * sd), 4) for z in be[:6]],
                                       t=[round(float(z), 2) for z in tv[:6]], r2=round(float(r2), 4), n=int(g.sum()))
    # B. does VPIN add anything to what past wildness and volume already say?
    lr, lv = np.log(b.rv), np.log(b.vol)
    base = [lag(lr, 1), lr.shift(1).rolling(3).mean().values, lr.shift(1).rolling(21).mean().values,
            lag(lv, 1), lv.shift(1).rolling(21).mean().values]
    lvp = np.log(b.vpin.values)
    absr = np.log(b.ret.abs().clip(lower=0.01)).values
    big = (b.ret.abs() > b.ret.abs().shift(1).rolling(270, min_periods=60).quantile(.9)).astype(float).values
    for name, y in (("wildness", lr.values), ("move_size", absr), ("big_move_top10pct", big)):
        g = w & np.isfinite(np.column_stack(base + [lvp])).all(1)
        X0, X1 = np.column_stack(base + [D])[g], np.column_stack(base + [lvp, D])[g]
        only = np.column_stack([lvp, D])[g]
        yy = y[g]
        _, t_only, r_only = ols(yy, only)
        _, _, r0 = ols(yy, X0)
        be, tv, r1 = ols(yy, X1)
        tr = (year(b.t.values[g]) < 2022)                                    # fit 2020-21, check on 2022
        f = lambda X: 1 - ((yy[~tr] - X[~tr] @ np.linalg.lstsq(X[tr], yy[tr], rcond=None)[0]) ** 2).sum() / \
            ((yy[~tr] - yy[tr].mean()) ** 2).sum()
        out["adds|" + name] = dict(r2_vpin_only=round(float(r_only), 4), t_vpin_only=round(float(t_only[0]), 2),
                                   r2_without=round(float(r0), 4), r2_with=round(float(r1), 4),
                                   t_vpin=round(float(tv[5]), 2), oos_2022_without=round(float(f(X0)), 4),
                                   oos_2022_with=round(float(f(X1)), 4), n=int(g.sum()))
    k = w & np.isfinite(lvp)
    out["corr_vpin_past_wildness"] = round(float(pd.Series(lvp[k]).rank().corr(lr.shift(1)[k].reset_index(drop=True).rank())), 3)
    return out


# ---------- 3. expected move against cost ----------
def moves(d, v, roundtrip):
    t = np.arange(mins("2020-04-20"), mins(W1) - 1440, 60)                   # every hour
    px = pd.Series(d.c.values, d.t.values).reindex(np.arange(t[0] - 45 * 1440, t[-1] + 1441)).ffill()
    base = px.index[0]
    lp = np.log(px.values) * 100
    at = lambda m: lp[m - base - 1]                                          # last price before minute m
    h = pd.DataFrame({"t": t, "vpin": V.at(v, t)})
    hist = np.arange(t[0] - 90 * 1440, t[-1] + 1, 60)
    rank = pd.Series(V.at(v, hist)).rolling(90 * 24, min_periods=30 * 24).rank(pct=True)
    h["q"] = rank.values[-len(t):]
    r2 = pd.Series(np.r_[0, np.diff(lp)] ** 2).fillna(0).cumsum().values
    h["past"] = np.sqrt(r2[t - base - 1] - r2[t - base - 1 - 1440])          # wildness of the last 24 h
    h["pastq"] = pd.qcut(h.past, 10, labels=False)
    out = {"share_of_hours_high": round(float((h.q >= .8).mean()), 3)}
    rng = np.random.default_rng(1)
    for H in (4, 8, 24):
        mv = np.abs(at(t + H * 60) - at(t))
        hi, lo = h.q.values >= .8, h.q.values < .8
        cell = pd.DataFrame({"mv": mv, "hi": hi, "p": h.pastq}).groupby(["p", "hi"]).mv.mean().unstack()
        wgt = pd.Series(h.pastq[hi]).value_counts(normalize=True).sort_index()
        same = float((cell[False] * wgt).sum())
        # luck range: reshuffle whole weeks
        wk = (t // (7 * 1440)); ids = np.unique(wk); idx = {i: np.flatnonzero(wk == i) for i in ids}
        rat, rat2 = [], []
        for _ in range(400):
            j = np.concatenate([idx[i] for i in rng.choice(ids, len(ids))])
            a, hh, pp = mv[j], hi[j], h.pastq.values[j]
            rat.append(a[hh].mean() / a[~hh].mean())
            m1, m0 = np.bincount(pp[hh], minlength=10), np.bincount(pp[~hh], minlength=10)
            s0 = np.bincount(pp[~hh], a[~hh], minlength=10) / np.maximum(m0, 1)
            use = m0 > 0
            rat2.append(a[hh & use[pp]].mean() / ((s0 * m1)[use].sum() / m1[use].sum()))
        mean_hi = float(mv[hi].mean())
        out[f"{H}h"] = dict(high_vpin_move_pct=round(mean_hi, 3), other_move_pct=round(float(mv[lo].mean()), 3),
                            same_wildness_other_pct=round(same, 3), ratio=round(mean_hi / float(mv[lo].mean()), 3),
                            ratio_95=[round(float(z), 3) for z in np.percentile(rat, [2.5, 97.5])],
                            ratio_same_wildness=round(mean_hi / same, 3),
                            ratio_same_95=[round(float(z), 3) for z in np.percentile(rat2, [2.5, 97.5])],
                            move_over_cost=round(mean_hi / roundtrip, 1),
                            breakeven_hit_rate=round(50 + 50 * roundtrip / mean_hi, 2))
    return out


def aggcheck(d):
    """Three single days: rebuild the 1-minute buyer volume from every aggregate trade and compare with the candles."""
    out = {}
    for day in ("2020-06-15", "2022-11-09", "2025-03-03"):
        a = V.checked_csv(f"{V.BASE}/data/spot/daily/aggTrades/BTCUSDT/BTCUSDT-aggTrades-{day}.zip")
        ts = a[5].astype(np.int64)
        mn = np.where(ts > 1e14, ts // 60_000_000, ts // 60_000)
        buy = a[2].where(~a[6].astype(str).str.lower().eq("true"), 0.0)       # m = buyer was the passive side
        g = pd.DataFrame({"v": a[2], "b": buy, "p": a[1]}).groupby(mn).agg(v=("v", "sum"), b=("b", "sum"), p=("p", "last"))
        j = g.join(d.set_index("t")[["vol", "taker_buy", "c"]], how="inner")
        out[day] = dict(aggtrades=len(a), minutes=len(j), max_volume_gap=float((j.v - j.vol).abs().max().round(6)),
                        max_buy_gap=float((j.b - j.taker_buy).abs().max().round(6)), max_close_gap=float((j.p - j.c).abs().max()))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--vpin", required=True)
    ap.add_argument("--exness", required=True)
    ap.add_argument("--aggcheck", action="store_true")
    a = ap.parse_args()
    d = V.load(Path(a.vpin) / "BTCUSDT.npy")
    x = load_exness(a.exness)
    res = dict(date="2026-12-23", window=[W0, "2022-12-30"], strategy_tries_added=0)
    T = pd.to_datetime(d.t * 60, unit="s")
    k = (T >= W0) & (T < W1) & ~((T.dt.month == 12) & (T.dt.day == 31))
    res["trade_count"] = dict(paper=2128975213, binance_spot=int(d.trades[k].sum()), days=int((d.t[k] // 1440).nunique()))
    res["missing_minutes"] = {y: int(n) for y, n in pd.Series(year(np.setdiff1d(np.arange(d.t.iloc[0], d.t.iloc[-1] + 1), d.t))).value_counts().sort_index().items()}
    res["alignment"] = alignment(d, x)
    res["costs"] = costs(x)
    rt = res["costs"][2025]["spread_pct_median"] + 0.02
    last = x.iloc[-1]
    res["costs"]["latest_spread_pct"] = round(float(last.spread * .01 / last.close * 100), 4)
    res["costs"]["roundtrip_used_pct"] = round(rt, 4)
    for m in ("bvc", "taker"):
        v = V.vpin(d, m)
        b = blocks(d, v)
        z = b[b.t >= mins(W0)]
        res[m] = dict(vpin_8h_avg=dict(mean=round(float(z.vpin_avg_end.mean()), 3), sd=round(float(z.vpin_avg_end.std()), 3)),
                      paper_test=paper_test(b), moves=moves(d, v, rt))
    if a.aggcheck:
        res["aggtrade_check"] = aggcheck(d)
    OUT.write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
