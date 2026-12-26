"""Index dips v2: the full backtest and stress tests of team C's third player. Plan: results/plans/2026-12-26_IndexDips_v2_and_TeamC_guard_plan.md

Plain English: buy the Nasdaq 100 or S&P 500 the day after its lowest close in five days, if the long trend is up. Sell at the first close above the
5-day average, or at the stop. Version A is the rule of the paper race. Version B obeys our own risk rules: not in the first 15 minutes of the US session and
never open over a weekend. Judged on 2000 to June 2018, years this idea has never seen here. Prices after 2025 are cut off on load.

Usage:  python backtests/index_dips_v2.py --data /tmp/dips --fetch       (free daily prices from Kaggle, 5-minute bars from Alpaca)
        python backtests/index_dips_v2.py --data /tmp/dips               (the test; writes the results files)
"""
from __future__ import annotations

import argparse
import json
import subprocess
import time
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

import niche_lib as L
from results_format import SCHEMA, compute_stats, make_variation, write_results

ROOT = Path(__file__).resolve().parents[1]
KAGGLE = "https://www.kaggle.com/api/v1/datasets/download/guillemservera/sp500-nasdaq-spy-qqq-ohlcv-data"
BARS = "https://data.alpaca.markets/v2/stocks/bars"
END = "2025-12-31"
JUDGE = ("2000-01-01", "2018-06-30")
FILES = {"NAS100": ("QQQ_split_adj.csv", "QQQ"), "US500": ("SPY.csv", "SPY")}
SIDE_COST, NIGHT_FEE = .0002, .0002
RULE = dict(low=5, long=200, stop=1.5, out=5)
NEAR = [dict(low=4), dict(low=6), dict(long=150), dict(long=250), dict(stop=1.0), dict(stop=2.0), dict(out=4), dict(out=6)]
SKIP_MIN, FRIDAY_UTC = 15, 19


def fetch(d):
    import requests
    d.mkdir(parents=True, exist_ok=True)
    subprocess.run(["curl", "-sfL", "-o", str(d / "sp.zip"), KAGGLE], check=True)
    zipfile.ZipFile(d / "sp.zip").extractall(d / "sp")
    s = requests.Session()
    s.headers.update({"APCA-API-KEY-ID": "x", "APCA-API-SECRET-KEY": "x"})        # the proxy signs the request
    for t in ("QQQ", "SPY"):
        rows, page = [], None
        while True:
            q = dict(symbols=t, timeframe="5Min", start="2016-01-01", end=END, limit=10000, adjustment="split", feed="sip", **({"page_token": page} if page else {}))
            for _ in range(6):
                r = s.get(BARS, params=q, timeout=60)
                if r.ok:
                    break
                time.sleep(5)
            r.raise_for_status()
            j = r.json()
            rows += [(b["t"], b["o"], b["h"], b["l"], b["c"]) for b in j["bars"].get(t, [])]
            page = j.get("next_page_token")
            if not page:
                break
        pd.DataFrame(rows, columns=list("tohlc")).to_csv(d / f"{t}_5m.csv.gz", index=False)


def daily(d, name):
    x = pd.read_csv(d / "sp" / FILES[name][0], parse_dates=["date"], index_col="date").sort_index()[:END]
    x = x[["open", "high", "low", "close"]].astype(float)
    x.columns = list("ohlc")
    x["h"], x["l"] = x[list("ohlc")].max(axis=1), x[list("ohlc")].min(axis=1)
    return x


def intraday(d, name):
    """5-minute bars with New York time, and the daily table of the regular session made from them."""
    x = pd.read_csv(d / f"{FILES[name][1]}_5m.csv.gz")
    utc = pd.to_datetime(x.t, utc=True)
    ny = utc.dt.tz_convert("America/New_York")
    x["day"], x["min"], x["utc_h"] = ny.dt.tz_localize(None).dt.normalize(), ny.dt.hour * 60 + ny.dt.minute, utc.dt.hour
    x = x[(x["min"] >= 570) & (x["min"] < 960)]
    # half days: the session ends when the exchange does, 13:00
    n = x.groupby("day")["min"].transform("count")
    last = x[x["min"] < 780].groupby("day")["min"].count()
    late = x[x["min"] >= 785].groupby("day")["min"].count().reindex(last.index).fillna(0)
    half = set(late[late < 30].index)
    x = x[~(x.day.isin(half) & (x["min"] >= 780)) & (n > 20)]
    g = x.groupby("day")
    return x.reset_index(drop=True), pd.DataFrame(dict(o=g.o.first(), h=g.h.max(), l=g.l.min(), c=g.c.last()))


def levels(x, low, long, stop, out):
    pc = x.c.shift().fillna(x.c)
    tr = np.maximum(x.h - x.l, np.maximum((x.h - pc).abs(), (x.l - pc).abs()))
    return x.assign(atr=tr.rolling(14).mean(), low=x.c.rolling(low).min(), avg=x.c.rolling(long).mean(), out=x.c.rolling(out).mean(), stop=stop, wd=x.index.dayofweek)


def week_ends(x):
    """True on the last trading day of a week that the bot can know beforehand: a Friday."""
    return x.wd.to_numpy() == 4


def trades(x, weekend_flat, times=1.0, fee=0.0, every=False):
    """Daily bars. every=True trades each allowed close, dip or not (for the random runs, overlapping)."""
    o, h, lo, c = (x[k].to_numpy() for k in "ohlc")
    atr, low, avg, out, wd, fri = x.atr.to_numpy(), x.low.to_numpy(), x.avg.to_numpy(), x.out.to_numpy(), x.wd.to_numpy(), week_ends(x)
    k, r, i = x.stop.iloc[0], [], 0
    while i < len(x) - 1:
        if not (wd[i] < 3 and c[i] > avg[i] and atr[i] > 0 and (every or c[i] <= low[i])):
            i += 1
            continue
        j = i + 1
        entry, stop = o[j], o[j] - k * atr[i]
        while True:
            if lo[j] <= stop:
                px, why = (min(o[j], stop) if j > i + 1 else stop), "stop"
                break
            if c[j] > out[j]:
                px, why = c[j], "above average"
                break
            if (weekend_flat and fri[j]) or j == len(x) - 1:
                px, why = c[j], "weekend" if j < len(x) - 1 else "end of data"
                break
            j += 1
        nights = (x.index[j] - x.index[i + 1]).days
        res = (px - entry - (entry + px) * SIDE_COST * times - nights * fee * entry) / (entry - stop)
        r.append(dict(date=x.index[i + 1], end=x.index[j], r=res, why=why, nights=nights, stop_pct=100 * (1 - stop / entry), entry=entry, exit=px))
        i = i + 1 if every else j
    return pd.DataFrame(r)


def trades_5m(b, x, weekend_flat, times=1.0):
    """The bot's clock on 5-minute bars: in at 09:45, average checked on the last bar before the close, out on Friday at 19:00 UTC."""
    o, h, lo, c, mi, uh = (b[k].to_numpy() for k in ("o", "h", "l", "c", "min", "utc_h"))
    first = np.searchsorted(b.day.to_numpy(), x.index.to_numpy())
    last = np.r_[first[1:], len(b)] - 1
    dc, atr, low, avg, wd, k = x.c.to_numpy(), x.atr.to_numpy(), x.low.to_numpy(), x.avg.to_numpy(), x.wd.to_numpy(), x.stop.iloc[0]
    n_out = OUT_N
    r, i = [], 0
    while i < len(x) - 1:
        if not (wd[i] < 3 and dc[i] > avg[i] and atr[i] > 0 and dc[i] <= low[i]):
            i += 1
            continue
        j, s = i + 1, first[i + 1]
        if weekend_flat:
            while mi[s] < 570 + SKIP_MIN:
                s += 1
        entry = o[s]
        stop = entry - k * atr[i]
        px = None
        while px is None:
            for q in range(s, last[j] + 1):
                if lo[q] <= stop:
                    px, why = (min(o[q], stop) if q > s else stop), "stop"
                    break
                if weekend_flat and wd[j] == 4 and uh[q] >= FRIDAY_UTC:
                    px, why = o[q], "weekend"
                    break
                if q == last[j]:                                   # the bot decides just before the bell, on the price of that moment
                    if o[q] > (dc[j - n_out + 1:j].sum() + o[q]) / n_out:
                        px, why = c[q], "above average"
            if px is None:
                j += 1
                if j == len(x):
                    j, px, why = j - 1, c[last[-1]], "end of data"
                else:
                    s = first[j]
        r.append(dict(date=x.index[i + 1], end=x.index[j], r=(px - entry - (entry + px) * SIDE_COST * times) / (entry - stop), why=why,
                      nights=(x.index[j] - x.index[i + 1]).days, stop_pct=100 * (1 - stop / entry), entry=entry, exit=px))
        i = j
    return pd.DataFrame(r)


OUT_N = RULE["out"]


def both(data, a, b, rule=RULE, **kw):
    out = []
    for name in FILES:
        t = trades(levels(data[name], **rule), **kw)
        t["mkt"] = name
        out.append(t[(t.date >= a) & (t.date <= b)])
    return pd.concat(out).sort_values(["date", "mkt"]).reset_index(drop=True)


def drop(r):
    c = np.r_[0.0, np.cumsum(r)]
    return float((np.maximum.accumulate(c) - c).max())


def shuffles(r, risk=.0025, runs=10000, seed=7):
    rng = np.random.default_rng(seed)
    out = {}
    for k, draw in (("shuffled", lambda: rng.permutation(r)), ("resampled", lambda: rng.choice(r, len(r)))):
        dd = np.empty(runs)
        for s in range(runs):
            v = np.r_[1, np.cumprod(1 + risk * draw())]
            dd[s] = (1 - v / np.maximum.accumulate(v)).max()
        out[k + "_drop_p95_pct"] = round(100 * float(np.percentile(dd, 95)), 2)
    return out


def judge(data, flat):
    a, b = JUDGE
    t, pool = both(data, a, b, weekend_flat=flat), both(data, a, b, weekend_flat=flat, every=True)
    st = compute_stats(t.r)
    y = t.groupby(t.date.dt.year).r.sum()
    beat, mid = L.beats_pool(t.r, pool.r)
    two = compute_stats(both(data, a, b, weekend_flat=flat, times=2).r)
    near = {}
    for n in NEAR:
        s = compute_stats(both(data, a, b, {**RULE, **n}, weekend_flat=flat).r)
        near[" ".join(f"{k}={v}" for k, v in n.items())] = dict(n=s["n"], pf=s["pf"], tot_r=s["tot_r"])
    mc = shuffles(t.r.to_numpy())
    checks = {"pf_1.2": st["pf"] >= 1.2, "trades_150": st["n"] >= 150, "years_3_of_4": int((y > 0).sum()) >= np.ceil(.75 * len(y)), "dd_15R": st["dd_r"] <= 15,
              "beats_random_95": beat >= 95, "double_costs": two["pf"] > 1, "neighbours_6_of_8": sum(v["tot_r"] > 0 for v in near.values()) >= 6,
              "shuffle_drop_12": max(mc.values()) < 12}
    fee = compute_stats(both(data, a, b, weekend_flat=flat, fee=NIGHT_FEE).r)
    return t, dict(stats=st, years={int(k): round(float(v), 1) for k, v in y.items()}, years_profitable=f"{int((y > 0).sum())}/{len(y)}", random=dict(beats_pct=beat, pf_median=round(mid, 3)),
                   double_costs=two, night_fee=fee, neighbours=near, shuffles=mc, since_2009=compute_stats(t.r[t.date >= "2009-01-01"]),
                   per_market={k: compute_stats(g.r) for k, g in t.groupby("mkt")}, exits=t.why.value_counts().to_dict(),
                   checks={k: bool(v) for k, v in checks.items()}, passed=all(checks.values()))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", type=Path, required=True)
    ap.add_argument("--fetch", action="store_true")
    ap.add_argument("--write", action="store_true", help="write the results files")
    a = ap.parse_args()
    if a.fetch:
        return fetch(a.data)
    data = {n: daily(a.data, n) for n in FILES}
    doc, lists = {}, {}
    for v, flat in (("A as raced", False), ("B as the bot trades", True)):
        lists[v], doc[v] = judge(data, flat)
    five = {n: intraday(a.data, n) for n in FILES}
    rep = {}
    for v, flat in (("A as raced", False), ("B as the bot trades", True)):
        q = []
        for n, (b, x) in five.items():
            t = trades_5m(b, levels(x, **RULE), flat)
            t["mkt"] = n
            q.append(t)
        q = pd.concat(q).sort_values(["date", "mkt"])
        rep[v] = {**compute_stats(q.r), "years": {int(k): round(float(z), 1) for k, z in q.groupby(q.date.dt.year).r.sum().items()},
                  "from_july_2018": compute_stats(q.r[q.date >= "2018-07-01"]), "before": compute_stats(q.r[q.date < "2018-07-01"]), "exits": q.why.value_counts().to_dict(),
                  "same_on_daily_bars": compute_stats(pd.concat([trades(levels(x, **RULE), flat) for _, x in five.values()]).r)}
        q.to_csv(a.data / f"trades_5m_{v[0]}.csv", index=False)
    doc["report_5m_2016_2025"] = rep
    print(json.dumps(doc, indent=1, default=float))
    if a.write:
        (ROOT / "results" / "2026-12-26_IndexDips_v2.json").write_text(json.dumps(doc, indent=1, default=float) + "\n")


if __name__ == "__main__":
    main()
