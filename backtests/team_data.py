"""Prices for the team tests (round 3 on): funding fees and futures prices of Bitcoin and ETH, hourly gold, and daily US funds. 2026 is never kept.

Plain English: extra ingredients next to the hourly coins that search_data.py and search_data2.py already saved.

Usage:  python backtests/search_data.py --out /tmp/s1 --part coins ; python backtests/search_data2.py --out /tmp/s1
        python backtests/coin_data.py --out /tmp/coins --coins BTC
        python backtests/team_data.py --out /tmp/s1
"""
import argparse
import concurrent.futures as cf
import io
import re
from pathlib import Path

import numpy as np
import pandas as pd

import coin_data as CD
import search_data as SD
import search_data2 as D2
import transfer_data as TD

FUNDS = ("QQQ", "SPY", "TLT", "BIL")


def futures(out, pool, coin):
    """Daily closing price of the never-ending future (00:00 UTC)."""
    base = f"data/futures/um/monthly/klines/{coin}USDT/1d/"
    ms = D2.listed(base, r"1d-(\d{4}-\d\d)\.zip</Key>")
    rows = []
    for d in pool.map(lambda m: pd.read_csv(D2.read(f"{CD.BASE}/{base}{coin}USDT-1d-{m}.zip"), header=None, usecols=[0, 4], dtype=str), ms):
        rows.append(d[d[0].str.isdigit()].astype(float))              # some files have a header line
    a = pd.concat(rows).to_numpy()
    sec = np.where(a[:, 0] > 1e14, a[:, 0] / 1e6, a[:, 0] / 1e3).astype(np.int64)
    D2.keep(out, f"PERP_{coin}", sec, a[:, 1])


def gold(out, pool):
    if (out / "sealed" / "XAUUSD.npz").exists():
        return
    url, files = f"{TD.HF}/api/datasets/bunqi/OANDA_XAUUSD_Gold/tree/main/60?limit=1000", []
    while url:
        r = TD.get(url)
        files += [x["path"] for x in r.json()]
        url = r.links.get("next", {}).get("url")
    files = [f for f in files if f.endswith(".parquet") and "2015-01-01" <= re.search(r"_(\d{4}-\d\d-\d\d)_to", f)[1] < str(SD.END.date())]
    d = pd.concat(pool.map(lambda f: pd.read_parquet(io.BytesIO(TD.get(f"{TD.HF}/datasets/bunqi/OANDA_XAUUSD_Gold/resolve/main/{f}").content)), files))
    SD.save(out, "XAUUSD", "Gold", pd.DataFrame(dict(t=pd.to_datetime(d.time.to_numpy(), unit="s"), o=d.open.to_numpy(), h=d.high.to_numpy(), l=d.low.to_numpy(), c=d.close.to_numpy())))


def funds(out):
    for s in FUNDS:
        j = TD.get(TD.ALPACA, params=dict(symbols=s, timeframe="1Day", start="2016-01-01", end=str((SD.END - pd.Timedelta(days=1)).date()), limit=10000, adjustment="all", feed="sip"), headers=TD.KEYS).json()
        d = pd.DataFrame(j["bars"][s])
        assert not j.get("next_page_token")
        d["t"] = pd.to_datetime(d.t).dt.tz_localize(None).dt.normalize()
        SD.save(out, s, "Funds", d)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True, type=Path)
    out = ap.parse_args().out
    with cf.ThreadPoolExecutor(16) as pool:
        for coin in ("BTC", "ETH"):
            futures(out, pool, coin)
            D2.funding(out, pool, coin)
        funds(out)
        gold(out, pool)
