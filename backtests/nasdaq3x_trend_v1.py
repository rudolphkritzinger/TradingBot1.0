"""3x Nasdaq only while the Nasdaq is above its average: 24 versions, judged as whole accounts, 1986 to 2025.

Plain English: once a day, ask if the Nasdaq-100 is above its average. If yes, own a fund that moves three times as much.
If no, sell it and wait in cash. Everything is compared with simply owning the plain Nasdaq.
Plan (committed before the run): results/plans/2026-12-23_Nasdaq3x_Trend_v1_plan.md. Prices after 2025-12-31 are cut off on load.

Usage: python backtests/nasdaq3x_trend_v1.py --data DIR --fetch      download the free prices (Kaggle, Alpaca)
       python backtests/nasdaq3x_trend_v1.py --data DIR --gate       data checks only, no strategy result
       python backtests/nasdaq3x_trend_v1.py --data DIR              the test
"""
from __future__ import annotations

import argparse
import itertools
import json
import subprocess
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "2026-12-23_Nasdaq3x_Trend_v1.json"
END, YEAR = "2025-12-31", 252
SETS = ["christophervtan/ndx-3x-dataset", "guillemservera/sp500-nasdaq-spy-qqq-ohlcv-data",
        "natashk/effective-federal-funds-rate"]
LENGTHS, SIZES, BANDS = [100, 150, 200, 250], ["3x", "2x", "calm"], [0.0, 0.02]
VS = list(itertools.product(LENGTHS, SIZES, BANDS))
HEAD = (200, "3x", 0.0)
FEE = 0.0095             # fund's yearly cost
SWAP_SPREAD = 0.0040     # what the fund pays above the Fed's overnight rate; checked against the real fund by --gate
COST = 0.0005            # per side, share of the amount traded
CASH_CUT = 0.0025        # cash earns the Fed's overnight rate less this
CALM_VOL, CALM_STEP, RUNS = 0.30, 0.25, 1000


def fetch(d: Path):
    for s in SETS:
        z = d / (s.split("/")[1] + ".zip")
        subprocess.run(["curl", "-sfL", "-o", str(z), "https://www.kaggle.com/api/v1/datasets/download/" + s], check=True)
        zipfile.ZipFile(z).extractall(d / s.split("/")[1])
    for s, adj in itertools.product(("TQQQ", "QQQ", "SPY"), ("all", "raw")):
        url = (f"https://data.alpaca.markets/v2/stocks/{s}/bars?timeframe=1Day&start=2024-04-01&end={END}"
               f"&limit=1000&adjustment={adj}&feed=sip")
        subprocess.run(["curl", "-sf", "-o", str(d / f"{s}_alpaca_{adj}.json"), url], check=True)


def load(d: Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Two daily tables, nasdaq and sp500: price index, total return, cash return; nasdaq also has the real 3x fund's return."""
    rd = lambda p: pd.read_csv(d / p, parse_dates=[0], index_col=0).sort_index()[:END]  # noqa: E731

    def alpaca(s, adj):
        b = pd.DataFrame(json.loads((d / f"{s}_alpaca_{adj}.json").read_text())["bars"])
        i = pd.to_datetime(b.t).dt.tz_convert("America/New_York").dt.tz_localize(None).dt.normalize()
        return pd.Series(b.c.to_numpy(), index=pd.DatetimeIndex(i))[:END].pct_change().dropna()

    old = "sp500-nasdaq-spy-qqq-ohlcv-data/"
    ff = rd("effective-federal-funds-rate/FRB_H15.csv").iloc[:, 0] / 100

    def table(px, etf, name):
        div, tail = dividends(etf.adjusted_close.pct_change(), etf.close.pct_change()), alpaca(name, "raw")
        late = dividends(alpaca(name, "all"), tail)
        div = pd.concat([div, late[late.index > div.index[-1]]])
        assert div.groupby(div.index.year).sum().max() < 0.035, "more dividends than possible"
        r = px.pct_change()
        r = pd.concat([r, tail[tail.index > r.index[-1]]])
        t = pd.DataFrame({"price": px.iloc[0] * (1 + r.fillna(0)).cumprod(), "r": r.fillna(0)})
        t["tr"] = t.r + div.reindex(t.index).fillna(0)
        days = t.index.to_series().diff().dt.days.fillna(1)
        t["ff"] = ff.reindex(t.index, method="ffill").shift(1).bfill() * days / 365   # yesterday's rate, calendar days
        t["days"] = days
        return t

    def dividends(adj, plain):
        x = adj - plain                                                     # both from ONE file, or noise looks like dividends
        return x.where((x > 1.5e-4) & (x < 0.02), 0.0)                      # smaller is rounding, larger is a share split

    ndx = rd("ndx-3x-dataset/NDX_raw.csv").Close
    n = table(ndx, rd(old + "QQQ_raw.csv"), "QQQ")
    real = rd("ndx-3x-dataset/TQQQ_raw.csv").Close.pct_change().dropna()
    tail = alpaca("TQQQ", "all")
    n["real3x"] = pd.concat([real, tail[tail.index > real.index[-1]]]).reindex(n.index)
    s = rd(old + "SP500.csv").close["1953-06-01":]
    s = table(s, rd(old + "SPY.csv"), "SPY")
    s.loc[:"1993-01-29", "tr"] += 0.03 / YEAR                               # no daily dividends before SPY: assume 3% a year
    return n, s


def fund(t, lev, fee=FEE, spread=SWAP_SPREAD):
    """Daily return of a fund that moves lev times the index: borrowing and the yearly fee come off."""
    r = lev * t.tr - (lev - 1) * (t.ff + spread * t.days / 365) - fee * t.days / 365
    return r.clip(lower=-1)


def signal(price, n, band):
    avg = price.rolling(n).mean()
    if band == 0:
        return (price > avg).to_numpy()
    up, dn, on, out = (price > avg * (1 + band)).to_numpy(), (price < avg * (1 - band)).to_numpy(), False, []
    for a, b in zip(up, dn):
        on = True if a else False if b else on
        out.append(on)
    return np.array(out)


def weights(t, on, size, lag):
    """Share of the account wanted in the fund, for each day's return. lag=2: seen at one close, traded at the next."""
    w = np.asarray(on, float)
    if size == "calm":
        vol = (t.r.rolling(20).std() * np.sqrt(YEAR)).to_numpy()
        w = w * np.minimum(1.0, CALM_VOL / vol / 3)
    return np.r_[np.zeros(lag), w[:-lag]]


def run(want, fr, cash, cost=COST):
    """Account values. Trades when the wanted share turns on or off, or is off by more than a step ("calm" only)."""
    v, h, out, trades = 1.0, 0.0, np.empty(len(fr)), 0
    step = CALM_STEP / 3
    for i, (w, r, c) in enumerate(zip(want.tolist(), fr.tolist(), cash.tolist())):
        if (w == 0) != (h == 0) or (0 < w < 1 or 0 < h < 1) and abs(w - h) > step:
            v *= 1 - abs(w - h) * cost
            trades += 1
            h = w
        g = 1 + h * r + (1 - h) * c
        h = h * (1 + r) / g if g > 0 else 0.0
        v *= max(g, 0.0)
        out[i] = v
    return out, trades


def stats(v, idx):
    s = pd.Series(np.r_[1.0, v])
    yrs = len(v) / YEAR
    dd = 1 - s / s.cummax()
    g = float(s.iloc[-1] ** (1 / yrs) - 1)
    k = int(dd.to_numpy().argmax())
    vv = pd.Series(v, index=idx)
    y = vv.resample("YE").last().pct_change()
    y.iloc[0] = vv.resample("YE").last().iloc[0] - 1
    under, run_ = (dd > 0).to_numpy(), 0
    longest = 0
    for u in under:
        run_ = run_ + 1 if u else 0
        longest = max(longest, run_)
    return dict(cagr=round(100 * g, 2), dd=round(100 * float(dd.max()), 1), dd_low=str(idx[max(k - 1, 0)])[:10],
                mar=round(g / max(float(dd.max()), 1e-9), 3), x=round(float(s.iloc[-1]), 2), under_water_years=round(longest / YEAR, 1),
                worst_year=round(100 * y.min(), 1), years={str(a.year): round(100 * b, 1) for a, b in y.items()})


def gate(n):
    r = n["real3x"].dropna().index
    t = n.loc[r]
    sim = fund(t, 3)
    a, b = (1 + t.real3x).prod(), (1 + sim).prod()
    yrs = len(t) / YEAR
    print(f"real 3x fund {r[0].date()} to {r[-1].date()}: x{a:.1f} ({a**(1/yrs)-1:.2%} a year); simulated x{b:.1f} ({b**(1/yrs)-1:.2%})")
    print(f"daily match: correlation {np.corrcoef(t.real3x, sim)[0, 1]:.5f}")
    y = pd.DataFrame({"real": t.real3x, "sim": sim}).groupby(r.year).apply(lambda x: (1 + x).prod() - 1)
    print((100 * y).round(1).T.to_string())
    dd = lambda q: (1 - (1 + q).cumprod() / (1 + q).cumprod().cummax()).max()  # noqa: E731
    print(f"worst drop, always held: real {dd(t.real3x):.1%}, simulated {dd(sim):.1%}")


def test(n, s):
    res = {}
    i0 = n.index.searchsorted(pd.Timestamp("1986-10-01"))      # every average is ready
    cash = lambda t: (t.ff - CASH_CUT * t.days / 365).clip(lower=0)  # noqa: E731

    def version(t, start, L, size, band, lag=2, cost=COST, fr=None, on=None, idle=None):
        on = signal(t.price, L, band) if on is None else on
        fr = fund(t, 2 if size == "2x" else 3) if fr is None else fr
        idle = cash(t) if idle is None else idle
        w = weights(t, on, size, lag)[start:]
        v, k = run(w, fr.to_numpy()[start:], idle.to_numpy()[start:], cost)
        o = stats(v, t.index[start:])
        o.update(trades_a_year=round(k / (len(v) / YEAR), 1), share_invested=round(100 * float((w > 0).mean()), 1))
        return o, v

    def hold(t, start, fr):
        v = np.cumprod(1 + fr.to_numpy()[start:])
        return stats(v, t.index[start:]), v

    name = lambda v: f"{v[0]}d_{v[1]}_{'band2' if v[2] else 'plain'}"  # noqa: E731
    res["period"] = [str(n.index[i0].date()), str(n.index[-1].date())]
    res["hold_nasdaq"], vq = hold(n, i0, n.tr)
    res["hold_3x"], v3 = hold(n, i0, fund(n, 3))
    one, v1 = version(n, i0, 200, "3x", 0.0, fr=n.tr)
    res["nasdaq_1x_above_200d"] = one
    res["versions"], curves = {}, {}
    for V in VS:
        res["versions"][name(V)], curves[name(V)] = version(n, i0, *V)
    H, h = res["versions"][name(HEAD)], name(HEAD)
    Q = res["hold_nasdaq"]

    blocks = [("1986", "1995"), ("1996", "2005"), ("2006", "2015"), ("2016", "2025")]
    ix = n.index[i0:]
    cut = lambda v, a, b: (lambda x: stats((x / x.iloc[0]).to_numpy()[1:], x.index[1:]))(pd.Series(v, index=ix)[a:b])  # noqa: E731
    res["blocks"] = {f"{a}-{b}": {"strategy": cut(curves[h], a, b), "nasdaq": cut(vq, a, b), "timed_1x": cut(v1, a, b)} for a, b in blocks}

    # luck: the same calendar slid to a random date
    on = signal(n.price, 200, 0.0)
    rng, live = np.random.default_rng(7), on[i0 - 2:]
    m, luck = len(live), []
    for k in rng.integers(YEAR, m - YEAR, RUNS):
        o = on.copy()
        o[i0 - 2:] = np.roll(live, k)
        luck.append(version(n, i0, *HEAD, on=o)[0])
    lm, lg = np.array([x["mar"] for x in luck]), np.array([x["cagr"] for x in luck])
    res["luck"] = dict(runs=RUNS, beats_mar_pct=round(100 * float((lm < H["mar"]).mean()), 1),
                       beats_cagr_pct=round(100 * float((lg < H["cagr"]).mean()), 1),
                       median_cagr=round(float(np.median(lg)), 2), p95_mar=round(float(np.quantile(lm, .95)), 3))

    j0 = s.index.searchsorted(pd.Timestamp("1955-01-03"))
    res["sp500"] = {"period": [str(s.index[j0].date()), str(s.index[-1].date())], "hold": hold(s, j0, s.tr)[0],
                    "strategy": version(s, j0, *HEAD)[0]}
    res["costs"] = {"double": version(n, i0, *HEAD, cost=2 * COST)[0],
                    "cash_earns_nothing": version(n, i0, *HEAD, idle=n.ff * 0)[0],
                    "same_close_like_published": version(n, i0, *HEAD, lag=1)[0],
                    "no_borrowing_cost_swap_free_cfd": version(n, i0, *HEAD, fr=(3 * n.tr).clip(lower=-1))[0]}
    p0 = n.index.searchsorted(pd.Timestamp("2000-01-03"))
    res["from_2000_like_published"] = version(n, p0, *HEAD, lag=1)[0]
    r0 = n.index.get_loc(n.real3x.first_valid_index())
    res["real_fund_2010_on"] = {
        "strategy_real_fund": version(n, r0, *HEAD, fr=n.real3x.fillna(0))[0], "strategy_simulated": version(n, r0, *HEAD)[0],
        "hold_real_3x": hold(n, r0, n.real3x)[0], "hold_nasdaq": hold(n, r0, n.tr)[0],
        "strategy_same_close_like_published": version(n, r0, *HEAD, lag=1, fr=n.real3x.fillna(0))[0]}

    w = (pd.Series(curves[h]).pct_change(5 * YEAR) - pd.Series(vq).pct_change(5 * YEAR)).dropna()
    g5 = pd.Series(curves[h]).pct_change(5 * YEAR).dropna()
    res["five_year_windows"] = dict(beat_nasdaq_pct=round(100 * float((w > 0).mean()), 1), lost_money_pct=round(100 * float((g5 < 0).mean()), 1))
    # spells above the average
    wh = weights(n, on, "3x", 2)[i0:]
    fr = fund(n, 3).to_numpy()[i0:]
    edge = np.flatnonzero(np.diff(np.r_[0, wh, 0]))
    sp = np.array([np.prod(1 + fr[a:b]) - 1 for a, b in edge.reshape(-1, 2)])
    lg_ = np.log1p(sp)
    res["spells"] = dict(n=len(sp), lost_pct=round(100 * float((sp < 0).mean()), 1),
                         top5_share_of_net_log_growth=round(100 * float(np.sort(lg_)[-5:].sum() / lg_.sum()), 1))
    # a small pot: x% in the strategy, the rest in cash, reset every January
    c, jan = cash(n).to_numpy()[i0:], np.r_[True, ix.year[1:] != ix.year[:-1]]

    def pot(curve, x):
        a, b, out = x, 1 - x, []
        for q, z, y in zip(np.diff(np.r_[1, curve]) / np.r_[1, curve[:-1]], c, jan):
            if y:
                a, b = x * (a + b), (1 - x) * (a + b)
            a, b = a * (1 + q), b * (1 + z)
            out.append(a + b)
        o = stats(np.array(out), ix)
        return {k: o[k] for k in ("cagr", "dd", "mar")}
    res["small_pot"] = {f"{x:.0%}": pot(curves[h], x) for x in (0.05, 0.10, 0.15, 0.20, 0.25)}
    res["small_pot"]["cash_only"] = {k: v for k, v in stats(np.cumprod(1 + c), ix).items() if k in ("cagr", "dd")}
    # added after the first run, for reporting only: the biggest pot whose whole-account drop stays at 12% or less
    res["pot_at_12pct_drop"] = {}
    for k, v in {"hold_nasdaq": vq, "nasdaq_1x_above_200d": v1, h: curves[h], "200d_2x_plain": curves["200d_2x_plain"]}.items():
        x = max(x for x in range(1, 61) if pot(v, x / 100)["dd"] <= 12)
        res["pot_at_12pct_drop"][k] = {"share_pct": x, **pot(v, x / 100)}

    # no look-ahead: cutting the prices off must not change earlier values
    e = n.index.searchsorted(pd.Timestamp("2005-06-30"))
    for V in VS:
        assert np.allclose(version(n.iloc[:e], i0, *V)[1], curves[name(V)][:e - i0]), V

    def bar(V):
        x, k = res["versions"][name(V)], name(V)
        near = [name((L, *V[1:])) for L in (100, 150, 250)] if V[0] == 200 else [name((L, *V[1:])) for L in LENGTHS if L != V[0]]
        wins = sum(cut(curves[k], a, b)["cagr"] > cut(vq, a, b)["cagr"] for a, b in blocks)
        dbl = version(n, i0, *V, cost=2 * COST)[0]
        spx = version(s, j0, *V)[0]
        c_ = {"1_growth": x["cagr"] >= Q["cagr"] + 3, "2_drop": x["dd"] <= Q["dd"],
              "3_for_risk": x["mar"] > Q["mar"] and x["mar"] > one["mar"], "5_blocks": wins >= 3,
              "6_not_fussy": all(res["versions"][z]["mar"] > Q["mar"] for z in near),
              "7_sp500": spx["mar"] > res["sp500"]["hold"]["mar"] and spx["cagr"] > res["sp500"]["hold"]["cagr"],
              "8_double_cost": dbl["cagr"] >= Q["cagr"] + 3 and dbl["dd"] <= Q["dd"]}
        if V == HEAD:
            c_["4_luck"] = res["luck"]["beats_mar_pct"] >= 95
        return c_
    res["checks"] = {name(V): bar(V) for V in VS}
    res["checks"] = {k: {a: bool(b) for a, b in sorted(v.items())} for k, v in res["checks"].items()}
    res["headline"], res["headline_passed"] = h, all(res["checks"][h].values())
    OUT.write_text(json.dumps(res, indent=1))
    pr = lambda k, o: print(f"{k:34s} {o['cagr']:6.2f}%/yr  drop {o['dd']:5.1f}% ({o['dd_low']})  mar {o['mar']:.3f}  x{o['x']:.0f}  water {o['under_water_years']}y")  # noqa: E731
    for k in ("hold_nasdaq", "hold_3x", "nasdaq_1x_above_200d"):
        pr(k, res[k])
    for k, o in res["versions"].items():
        pr(k, o)
        print("     missed:", [a for a, b in res["checks"][k].items() if not b], "trades/yr", o["trades_a_year"])
    for grp in ("sp500", "costs", "real_fund_2010_on"):
        for k, o in res[grp].items():
            if isinstance(o, dict):
                pr(grp + ":" + k, o)
    pr("from_2000_like_published", res["from_2000_like_published"])
    for b, o in res["blocks"].items():
        for k in o:
            pr(b + " " + k, o[k])
    for k in ("luck", "five_year_windows", "spells", "small_pot", "pot_at_12pct_drop"):
        print(k, res[k])
    print("HEADLINE", h, "PASS" if res["headline_passed"] else "FAIL", res["checks"][h])


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", type=Path, required=True)
    ap.add_argument("--fetch", action="store_true")
    ap.add_argument("--gate", action="store_true")
    a = ap.parse_args()
    if a.fetch:
        a.data.mkdir(parents=True, exist_ok=True)
        fetch(a.data)
    else:
        n, s = load(a.data)
        gate(n) if a.gate else test(n, s)
