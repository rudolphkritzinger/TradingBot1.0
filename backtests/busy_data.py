"""Prices of US companies inside the trading day, for search round 38. Nothing from 2026 is ever asked for.

Plain English: first the opening five minutes of every heavily traded company, dead companies included, on every day. From those we see which 40 were unusually busy that morning,
and which opened far from yesterday's close. Only for those we fetch the whole day, minute by minute.

Sources: daily bars from /mnt/project-files/stock-data/alpaca (unpacked into --raw), minute bars and quotes from Alpaca (all US exchanges, prices as really paid that day).
Usage:  python backtests/busy_data.py --raw /tmp/stk/raw --out /tmp/busy --years 2016 2020 --step list | open | day | spread
"""
import argparse
import json
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "stock_picker"))

URL = "https://data.alpaca.markets/v2/stocks/"
BUSY, GAP, QUIET = 40, .3, 40                                          # how many to fetch: busiest; opened this many usual days' ranges away; calmest of those


def ask(kind, **q):
    out, token = {}, None
    while True:
        u = URL + kind + "?" + "&".join(f"{k}={v}" for k, v in {**q, "limit": q.get("limit", 10000), "feed": "sip", **({"page_token": token} if token else {})}.items())
        for k in range(8):
            r = subprocess.run(["curl", "-s", "-m", "60", u], capture_output=True, text=True).stdout
            if r.startswith("{") and f'"{kind}"' in r[:50000] + r[-200:]:
                break
            time.sleep(3 * (k + 1))
        else:
            raise SystemExit("no answer: " + r[:300])
        r = json.loads(r)
        for s, b in (r[kind] or {}).items():
            out.setdefault(s, []).extend(b)
        token = r.get("next_page_token")
        if not token or "limit" in q:
            return out


def clock(day, hhmm):
    return pd.Timestamp(f"{day} {hhmm}", tz="America/New_York").tz_convert("UTC").strftime("%Y-%m-%dT%H:%M:%SZ")


def company_list(raw, out):
    """Per company and day, what was known the evening before: usual volume, usual daily range (as a share of the price), the last close, and whether short selling is restricted."""
    import panel
    from picker_test1 import is_stock
    from stock_data import NOT_REAL
    b, info, _ = panel.build(str(raw))
    b = b[(b.date <= "2025-12-31") & b.company.isin({c for c, t, n in zip(info.index, info.ticker, info.name) if is_stock(t, n)})].sort_values(["company", "date"], ignore_index=True)
    b.attrs = {}
    prev = b.groupby("company").close.shift()
    spin = pd.read_parquet(raw / "actions_spin_off.parquet").dropna(subset=["source_symbol", "ex_date"])
    spun = {(x, str(d)[:10]) for x, d in zip(spin.source_symbol, spin.ex_date)} | NOT_REAL
    hit = np.array([k in spun for k in zip(b.ticker, b.date.dt.strftime("%Y-%m-%d"))])
    before = (prev / b.step).where(~hit, b.open)                       # yesterday's close in today's prices, after splits and dividends; a spin-off is not a fall
    b["range"] = (np.maximum(b.high, before) - np.minimum(b.low, before)) / b.close
    fell = (b.low <= .9 * before).astype(float)
    g = b.assign(fell=fell).groupby("company")
    b["usual_volume"] = g.volume.transform(lambda x: x.shift().rolling(14).mean())
    b["usual_range"] = g.range.transform(lambda x: x.shift().rolling(14).mean())
    b["no_short"] = g.fell.shift().fillna(0) > 0                       # fell 10% yesterday: brokers may only sell short on an uptick today
    b["before"] = before
    b = b[(b.usual_volume >= 7e5) & (b.open > 3) & b.usual_range.notna() & b.before.notna()]
    b[["date", "ticker", "company", "open", "close", "before", "usual_volume", "usual_range", "no_short"]].to_parquet(out / "list.parquet")
    print(len(b), "company days;", b.groupby(b.date.dt.year).size().div(b.groupby(b.date.dt.year).date.nunique()).round().to_dict())


def openings(day, tickers):
    r = ask("bars", symbols=",".join(tickers), timeframe="5Min", start=clock(day, "09:30"), end=clock(day, "09:34"), adjustment="raw")
    return [(day, s, x["o"], x["h"], x["l"], x["c"], x["v"], x["vw"]) for s, b in r.items() for x in b[:1]]


def morning(out, years):
    """Everything known at 9:35: the opening range, how unusual its turnover is, and the distance from yesterday's close."""
    L = pd.read_parquet(out / "list.parquet")
    O = pd.concat([pd.read_parquet(f) for f in sorted(out.glob("open_*.parquet"))])
    O["date"] = pd.to_datetime(O.date)
    M = O.merge(L, on=["date", "ticker"], suffixes=("", "_day")).sort_values(["company", "date"], ignore_index=True)
    M["money"] = M.v * M.vw
    M["busy"] = M.money / M.groupby("company").money.transform(lambda x: x.shift().rolling(14, min_periods=10).mean())
    M["gap"] = (M.o / M.before - 1) / M.usual_range
    M["ok"] = (M.usual_volume >= 1e6) & (M.o > 5) & (M.usual_range * M.before > .5) & M.busy.notna() & (M.gap.abs() < 20)
    return M[M.date.dt.year.between(*years)]


def picks(M):
    M = M[M.ok]
    a = M[M.busy >= 1].sort_values("busy", ascending=False).groupby("date").head(BUSY)
    b = M[M.gap.abs() >= GAP].copy()
    b = pd.concat([b[b.gap.abs() >= k].sort_values("busy").groupby("date").head(QUIET // 2) for k in (GAP, .5, .8)])
    return pd.concat([a, b])[["date", "ticker"]].drop_duplicates()


def whole_day(day, tickers):
    r = ask("bars", symbols=",".join(tickers), timeframe="1Min", start=clock(day, "09:30"), end=clock(day, "15:59"), adjustment="raw")
    rows = []
    for s, b in r.items():
        t = (pd.DatetimeIndex([x["t"] for x in b]).tz_convert("America/New_York"))
        rows += [(day, s, m, x["o"], x["h"], x["l"], x["c"], x["v"]) for m, x in zip(t.hour * 60 + t.minute - 570, b)]
    return rows


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", type=Path)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--years", type=int, nargs=2, default=(2016, 2020))
    ap.add_argument("--step", required=True)
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    assert max(a.years) <= 2025, "2026 is sealed"
    if a.step == "list":
        company_list(a.raw, a.out)
    elif a.step in ("open", "day"):
        P = pd.read_parquet(a.out / "list.parquet") if a.step == "open" else picks(morning(a.out, a.years))
        P = P[P.date.dt.year.between(*a.years)]
        how, cols = (openings, list("ohlcv")) if a.step == "open" else (whole_day, ["minute", *"ohlcv"])
        cols = ["date", "ticker", *cols, "vw"] if a.step == "open" else ["date", "ticker", *cols]
        for month, x in P.groupby(P.date.dt.strftime("%Y-%m")):
            f = a.out / f"{a.step}_{month}.parquet"
            if f.exists():
                continue
            with ThreadPoolExecutor(5) as pool:
                rows = [r for z in pool.map(lambda q: how(q[0].strftime("%Y-%m-%d"), sorted(q[1].ticker)), x.groupby("date")) for r in z]
            pd.DataFrame(rows, columns=cols).to_parquet(f)
            print(month, len(rows), flush=True)
    elif a.step == "spread":                                           # the gap between buying and selling price for 600 random busy stocks, at a random minute of the first hour after 9:35
        M = morning(a.out, a.years)
        S = M[M.ok & (M.busy >= 1)].sort_values("busy", ascending=False).groupby("date").head(20).sample(600, random_state=1)
        when = np.random.default_rng(1).integers(0, 60, 600)

        def one(q):
            r, m = q
            d = r.date.strftime("%Y-%m-%d")
            t = pd.Timestamp(clock(d, "09:35")) + pd.Timedelta(minutes=int(m))
            z = ask("quotes", symbols=r.ticker, start=t.strftime("%Y-%m-%dT%H:%M:%SZ"), end=(t + pd.Timedelta(seconds=20)).strftime("%Y-%m-%dT%H:%M:%SZ"), limit=400).get(r.ticker, [])
            z = [(x["ap"] - x["bp"]) / r.o for x in z if x["ap"] > x["bp"] > 0]
            return (r.date, r.ticker, m, r.o, r.usual_range, float(np.median(z)) if z else np.nan)

        with ThreadPoolExecutor(5) as pool:
            z = pd.DataFrame(list(pool.map(one, zip(S.itertuples(), when))), columns="date ticker minute price usual_range spread".split())
        z.to_csv(a.out / "spread.csv", index=False)
        print(z.spread.describe(percentiles=[.25, .5, .75, .9]).to_string(), "\nby price", z.groupby(pd.cut(z.price, [0, 10, 20, 50, 100, 1e4])).spread.agg(["median", "mean", "size"]).to_string(),
              "\nshare of the usual range: %.3f" % (z.spread / z.usual_range).median(), "\nfirst 10 minutes against the rest", z.groupby(z.minute < 10).spread.median().to_dict())
