"""Download 1-minute coin prices from Binance's public archive for the coin tests.

Plain English: fetches one zip per coin per month, checks each against Binance's own checksum, and stores
one compact file per coin. It never downloads 2026, so the hold-out year cannot leak into a test.

Usage: python backtests/coin_data.py --out /tmp/coins [--coins BTC,ETH]
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import hashlib
import io
import re
import time
import urllib.request
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

BASE = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision"
COINS = ["BTC", "ETH", "EOS", "XRP", "TRX", "ADA", "ETC", "NEO", "BNB"]
LAST = "2025-12"


def get(url, tries=4):
    for k in range(tries):
        try:
            return urllib.request.urlopen(url, timeout=60).read()
        except Exception:
            if k == tries - 1:
                raise
            time.sleep(2 ** k)


def months(coin):
    x = get(f"{BASE}?prefix=data/spot/monthly/klines/{coin}USDT/1m/").decode()
    return [m for m in sorted(re.findall(r"1m-(\d{4}-\d\d)\.zip</Key>", x)) if m <= LAST]


def month(coin, ym):
    url = f"{BASE}/data/spot/monthly/klines/{coin}USDT/1m/{coin}USDT-1m-{ym}.zip"
    raw = get(url)
    if hashlib.sha256(raw).hexdigest() != get(url + ".CHECKSUM").decode().split()[0]:
        raise ValueError(f"checksum mismatch {coin} {ym}")
    z = zipfile.ZipFile(io.BytesIO(raw))
    a = pd.read_csv(z.open(z.namelist()[0]), header=None, usecols=[0, 1, 2, 3, 4, 5]).to_numpy(float)
    ts = a[:, 0]
    minute = np.where(ts > 1e14, ts / 60_000_000, ts / 60_000).astype(np.int64)    # microseconds from 2025
    return minute, a[:, 1:]


def fetch(coin, out, pool):
    parts = list(pool.map(lambda ym: month(coin, ym), months(coin)))
    t = np.concatenate([p[0] for p in parts])
    px = np.concatenate([p[1] for p in parts])
    t, first = np.unique(t, return_index=True)
    np.savez(out / f"{coin}.npz", t=t, o=px[first, 0], h=px[first, 1], l=px[first, 2], c=px[first, 3],
             v=px[first, 4])
    return len(parts), t


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--coins", default=",".join(COINS))
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    with cf.ThreadPoolExecutor(16) as pool:
        for coin in a.coins.split(","):
            n, t = fetch(coin, out, pool)
            print(coin, n, "months", pd.Timestamp(t[0], unit="m"), "to", pd.Timestamp(t[-1], unit="m"), len(t),
                  "bars", flush=True)


if __name__ == "__main__":
    main()
