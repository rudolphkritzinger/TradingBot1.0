"""Measure real US stock spreads from Alpaca's recorded quotes (2025 only). A cost check, not a strategy test.

Usage: python research/stock_picker/spread_check.py ALPACA_DIR OUT_CSV
ALPACA_DIR holds the unpacked raw daily bars. Needs an Alpaca key in the APCA_* variables, or a proxy that adds it.
Takes about 3 minutes: Alpaca's free plan allows 200 requests a minute.

Five fixed days, 14 random stocks from each size group at 10:30 and 15:50 New York, plus the 20 stocks with the biggest
volume jump of each day at 09:36 (the "stocks in play" of the opening range breakout paper). The volume jump uses the whole
day's volume, so it is only good for measuring cost, never for picking trades.
"""
import os, sys, time
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import pandas as pd
import requests
from picker_test1 import is_stock

DAYS = ["2025-03-12", "2025-05-14", "2025-07-16", "2025-09-17", "2025-11-12"]
GROUPS = {"$0.3-1M": (3e5, 1e6), "$1-5M": (1e6, 5e6), "$5-20M": (5e6, 2e7), "$20-100M": (2e7, 1e8), "over $100M": (1e8, np.inf)}
HEADERS = {"APCA-API-KEY-ID": os.environ.get("APCA_API_KEY_ID", "none"),
           "APCA-API-SECRET-KEY": os.environ.get("APCA_API_SECRET_KEY", "none")}


def daily(folder):
    b = pd.read_parquet(f"{folder}/bars", filters=[("date", ">=", pd.Timestamp("2025-01-01")), ("date", "<=", pd.Timestamp("2025-12-31"))])
    names = pd.read_parquet(f"{folder}/assets.parquet").drop_duplicates("symbol", keep="last").set_index("symbol")["name"]
    keep = {t for t in b.ticker.unique() if names.get(t) and is_stock(t, names.get(t))}
    b = b[b.ticker.isin(keep)].sort_values(["ticker", "date"])
    g = b.groupby("ticker")
    b["pc"] = g.close.shift()
    b["tr"] = np.maximum(b.high, b.pc) - np.minimum(b.low, b.pc)
    b["dollar"] = b.close * b.volume
    g = b.groupby("ticker")
    b["dv20"] = g.dollar.transform(lambda x: x.rolling(20).median().shift())
    b["atr"] = g.tr.transform(lambda x: x.rolling(14).mean().shift())
    b["v14"] = g.volume.transform(lambda x: x.rolling(14).mean().shift())
    return b


def sample(b):
    rng, jobs = np.random.default_rng(7), []
    for d in DAYS:
        x = b[(b.date == d) & (b.pc >= 2)]
        for name, (lo, hi) in GROUPS.items():
            s = x[(x.dv20 >= lo) & (x.dv20 < hi)].sample(14, random_state=int(rng.integers(1e9)))
            jobs += [(d, t, name, r.ticker, r.atr) for r in s.itertuples() for t in ("10:30", "15:50")]
        p = x[(x.open > 5) & (x.v14 >= 1e6) & (x.atr > 0.5)].assign(jump=lambda q: q.volume / q.v14).nlargest(20, "jump")
        jobs += [(d, "09:36", "in play", r.ticker, r.atr) for r in p.itertuples()]
    return jobs


def quote(job):
    end = pd.Timestamp(f"{job[0]} {job[1]}", tz="America/New_York").tz_convert("UTC")
    ask = dict(start=(end - pd.Timedelta(minutes=5)).isoformat(), end=end.isoformat(), limit=1, sort="desc", feed="sip")
    for _ in range(8):
        r = requests.get(f"https://data.alpaca.markets/v2/stocks/{job[3]}/quotes", params=ask, headers=HEADERS, timeout=30)
        if r.status_code != 429:
            break
        time.sleep(8)
    r.raise_for_status()
    q = (r.json().get("quotes") or [{}])[0]
    return (*job, q.get("bp", np.nan), q.get("ap", np.nan))


if __name__ == "__main__":
    folder, out = sys.argv[1:3]
    with ThreadPoolExecutor(8) as ex:
        o = pd.DataFrame(ex.map(quote, sample(daily(folder))), columns=["day", "time", "group", "ticker", "atr", "bid", "ask"])
    o.to_csv(out, index=False)
    o = o[(o.bid > 0) & (o.ask > o.bid)]
    o["spread_pct"] = (o.ask - o.bid) / ((o.ask + o.bid) / 2) * 100
    o["share_of_orb_stop"] = (o.ask - o.bid) / (0.10 * o.atr)
    print(o.groupby(["group", "time"]).spread_pct.agg(["size", "median", "mean"]).round(3))
    print("in play, spread as a share of a 10%-of-ATR stop:", o[o.group == "in play"].share_of_orb_stop.quantile([.25, .5, .75]).round(2).tolist())
