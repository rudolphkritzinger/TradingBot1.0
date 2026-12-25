"""Traded prices of Bitcoin and ETH options from Deribit's public price address, for search round 16. Nothing after 2025 is asked for.

Plain English: every Friday some options end. On an earlier Friday we note what the options for that end date were trading at, hour by hour. Only options that still pay
nothing at today's price are kept (puts below it, calls above it).

Usage:  python backtests/deribit_data.py --out /tmp/deribit --coins /tmp/coins        (coin_data.py first)
"""
import argparse
import concurrent.futures as cf
import json
import time
from pathlib import Path

import numpy as np
import pandas as pd
import requests

URL, LAST = "https://www.deribit.com/api/v2/public/", pd.Timestamp("2025-12-31")
START = dict(BTC="2017-09-01", ETH="2019-07-05")
DAY = pd.Timedelta(days=1)
S = requests.Session()


def ask(method, url=URL, **q):
    for n in range(8):
        try:
            r = S.get(url + method, params=q, timeout=60)
            if r.status_code == 200:
                return r.json()["result"]
            if r.status_code == 400 and "too_many" not in r.text:
                return None
        except requests.RequestException:
            pass
        time.sleep(1.5 * (n + 1))
    raise SystemExit(f"no answer: {method} {q}")


def ms(t):
    return int(pd.Timestamp(t).timestamp() * 1000)


def bars(name, a, b, step):
    """Price bars that had trades, from a up to and including b."""
    assert b <= LAST + DAY
    r = ask("get_tradingview_chart_data", instrument_name=name, start_timestamp=ms(a), end_timestamp=ms(b), resolution=step)
    if not r or not r.get("ticks"):
        return pd.DataFrame(columns=["t", "o", "h", "l", "c", "v"])
    d = pd.DataFrame(dict(t=pd.to_datetime(r["ticks"], unit="ms"), o=r["open"], h=r["high"], l=r["low"], c=r["close"], v=r["volume"]))
    return d[(d.v > 0) & (d.t <= LAST + DAY)]


def coin(cur, out, pool, coins):
    # hourly price of the never-ending future, in pieces, and the official end prices
    f = out / f"{cur}_hour.pkl"
    if not f.exists():
        first = pd.Timestamp("2018-08-14") if cur == "BTC" else pd.Timestamp("2019-03-14")
        cuts = list(pd.date_range(first, LAST, freq="60D"))
        d = pd.concat(pool.map(lambda x: bars(f"{cur}-PERPETUAL", x, min(x + 60 * DAY, LAST), "60"), cuts)).drop_duplicates("t").set_index("t")
        d.to_pickle(f)
    f = out / f"{cur}_end.pkl"
    if not f.exists():
        rows, skip = [], int((pd.Timestamp.now() - LAST).days) - 1         # start at the end of 2025
        while True:
            r = ask("get_delivery_prices", index_name=f"{cur.lower()}_usd", offset=skip, count=1000)
            rows += r["data"]
            skip += len(r["data"])
            if skip >= r["records_total"] or not r["data"]:
                break
        d = pd.Series({pd.Timestamp(x["date"]): x["delivery_price"] for x in rows}).sort_index()
        z = np.load(coins / f"{cur}.npz")                                  # before those start: the average spot price of the half hour before 08:00, which is how they are made
        m = z["t"] % 1440
        k = (m >= 450) & (m < 480)
        early = pd.Series(z["c"][k], pd.to_datetime(z["t"][k] // 1440, unit="D")).groupby(level=0).mean()
        both = d.index.intersection(early.index)
        print(cur, "official end prices from", d.index[0].date(), "; spot differs from them by %.2f%% on average" % (100 * (early[both] / d[both] - 1).abs().mean()))
        d = d.combine_first(early).sort_index()
        d[:LAST].to_pickle(f)
    end = pd.read_pickle(out / f"{cur}_end.pkl")
    f = out / f"{cur}_list.pkl"
    if not f.exists():
        r = ask("get_instruments", url="https://history.deribit.com/api/v2/public/", currency=cur, kind="option", expired="true", count=10000)
        d = pd.DataFrame([dict(name=x["instrument_name"], strike=x["strike"], kind=x["option_type"], end=pd.Timestamp(x["expiration_timestamp"], unit="ms"), made=pd.Timestamp(x["creation_timestamp"], unit="ms")) for x in r])
        d[d.end <= LAST].to_pickle(f)
    d = pd.read_pickle(f)
    d["day"] = d.end.dt.normalize()
    d = d[d.day.dt.dayofweek == 4]
    fridays, jobs = sorted(x for x in d.day.unique() if x >= pd.Timestamp(START[cur])), []
    month_ends = {x for x in fridays if (x + 7 * DAY).month != x.month}
    for e in fridays:
        starts = [e - 7 * DAY]
        if e in month_ends:
            starts.append(max((x for x in month_ends if x < e), default=None))
        for i, s in enumerate(starts):
            if s is None or s not in end.index:
                continue
            p, lo, hi = end[s], *((.70, 1.35) if i == 0 else (.45, 2.1))
            k = d[(d.day == e) & (d.made <= s + DAY / 2) & (((d.kind == "put") & (d.strike >= lo * p) & (d.strike <= 1.03 * p)) | ((d.kind == "call") & (d.strike <= hi * p) & (d.strike >= .97 * p)))]
            jobs += [(n, s, e, "week" if i == 0 else "month", q, t) for n, q, t in zip(k.name, k.strike, k.kind)]
    print(cur, len(fridays), "end dates,", len(jobs), "options to ask for", flush=True)
    f = out / f"{cur}_start.pkl"
    if not f.exists():
        t0 = time.time()

        def one(j):
            b = bars(j[0], j[1] + pd.Timedelta(hours=8), j[1] + pd.Timedelta(hours=23), "60")
            return b.assign(name=j[0], start=j[1], end=j[2], tenor=j[3], strike=j[4], kind=j[5])
        got = [b for b in pool.map(one, jobs) if len(b)]
        pd.concat(got).reset_index(drop=True).to_pickle(f)
        print(cur, "options with trades on the start day:", len(got), f"{time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--coins", required=True, type=Path)
    a = ap.parse_args()
    out = a.out
    out.mkdir(parents=True, exist_ok=True)
    with cf.ThreadPoolExecutor(6) as pool:
        for c in ("BTC", "ETH"):
            coin(c, out, pool, a.coins)
