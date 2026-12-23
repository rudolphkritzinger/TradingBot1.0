"""VPIN from Binance's public 1-minute BTCUSDT candles (no strategy, no trades).

Plain English: VPIN asks "how one-sided was the recent trading?". We cut trading into parcels of equal volume, measure in
each parcel how far buying and selling were out of balance, and average the last 16 parcels. 0 = balanced, 1 = one-sided.

Everything here only looks backwards: a VPIN value is stamped with the END of the minute that completed its last parcel.

Usage: python research/vpin/vpin_lib.py --out /tmp/vpin          (downloads candles to 2025-12, about 1 minute; never 2026)
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import hashlib
import io
import math
import re
import time
import urllib.request
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

BASE = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision"
LAST = "2025-12"                     # 2026 stays out
COLS = ["t", "o", "h", "l", "c", "vol", "quote", "trades", "taker_buy"]
BUCKETS_PER_DAY, N_BUCKETS, ADV_DAYS, SIGMA_DAYS = 50, 16, 30, 30


_Z = np.linspace(-6, 6, 24001)
_CDF = np.array([0.5 * (1 + math.erf(z / math.sqrt(2))) for z in _Z])


def ndtr(z):
    """Normal CDF (no scipy needed)."""
    return np.interp(z, _Z, _CDF)


def get(url, tries=5):
    for k in range(tries):
        try:
            return urllib.request.urlopen(url, timeout=90).read()
        except Exception:
            if k == tries - 1:
                raise
            time.sleep(2 ** k)


def checked_csv(url):
    raw = get(url)
    if hashlib.sha256(raw).hexdigest() != get(url + ".CHECKSUM").decode().split()[0]:
        raise ValueError("checksum mismatch " + url)
    z = zipfile.ZipFile(io.BytesIO(raw))
    return pd.read_csv(z.open(z.namelist()[0]), header=None, low_memory=False)


def download(out, symbol="BTCUSDT"):
    pref = f"data/spot/monthly/klines/{symbol}/1m"
    months = sorted(set(re.findall(r"1m-(\d{4}-\d\d)\.zip</Key>", get(f"{BASE}?prefix={pref}/").decode())))

    def one(m):
        a = checked_csv(f"{BASE}/{pref}/{symbol}-1m-{m}.zip")[[0, 1, 2, 3, 4, 5, 7, 8, 9]].to_numpy(float)
        a[:, 0] = np.where(a[:, 0] > 1e14, a[:, 0] / 6e7, a[:, 0] / 6e4) // 1      # microseconds from 2025
        return a

    with cf.ThreadPoolExecutor(12) as pool:
        a = np.concatenate(list(pool.map(one, [m for m in months if m <= LAST])))
    _, first = np.unique(a[:, 0], return_index=True)
    np.save(out / f"{symbol}.npy", a[first])
    return a[first]


def load(path):
    d = pd.DataFrame(np.load(path), columns=COLS)
    d["t"] = d.t.astype(np.int64)
    return d


def buy_share(d, method):
    """Share of each minute's volume that was buying.
    bvc   = bulk volume classification (Easley et al. 2012): normal CDF of price change / its usual size
    taker = Binance's own record of who crossed the spread (no guessing)."""
    if method == "taker":
        return np.divide(d.taker_buy, d.vol, out=np.full(len(d), 0.5), where=d.vol.values > 0)
    dp = d.c.diff().fillna(0.0)
    sigma = dp.rolling(SIGMA_DAYS * 1440, min_periods=1440).std().shift(1)
    return pd.Series(ndtr((dp / sigma).fillna(0).values)).fillna(0.5).values


def vpin(d, method="bvc", n=N_BUCKETS):
    """Returns a frame, one row per completed volume parcel: t_end (UTC minute when it is known), vpin, bucket."""
    day = d.t // 1440
    dayvol = d.groupby(day).vol.sum()
    dayvol = dayvol.reindex(range(dayvol.index[0], dayvol.index[-1] + 1))
    size = dayvol.rolling(ADV_DAYS, min_periods=10).mean().shift(1) / BUCKETS_PER_DAY      # only past days
    s = day.map(size).values
    ok = np.isfinite(s)
    t, w = d.t.values[ok], d.vol.values[ok] / s[ok]             # w = parcels filled in this minute
    b = w * buy_share(d, method)[ok]
    u, cb = np.cumsum(w), np.cumsum(b)
    edges = np.arange(1, int(u[-1]) + 1)
    buys = np.diff(np.interp(edges, np.r_[0, u], np.r_[0, cb]), prepend=0.0)
    imbalance = np.abs(2 * buys - 1)
    out = pd.DataFrame({"t_end": t[np.searchsorted(u, edges)] + 1, "imb": imbalance})
    out["vpin"] = out.imb.rolling(n).mean()
    return out.dropna().reset_index(drop=True)


def at(v, minutes):
    """Latest VPIN known at each UTC minute (never a later one)."""
    k = np.searchsorted(v.t_end.values, minutes, side="right") - 1
    return np.where(k >= 0, v.vpin.values[np.maximum(k, 0)], np.nan)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--symbol", default="BTCUSDT")
    a = ap.parse_args()
    Path(a.out).mkdir(parents=True, exist_ok=True)
    x = download(Path(a.out), a.symbol)
    print(a.symbol, pd.Timestamp(int(x[0, 0]) * 60, unit="s"), "to", pd.Timestamp(int(x[-1, 0]) * 60, unit="s"), len(x))
