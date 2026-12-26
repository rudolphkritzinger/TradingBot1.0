"""Prices of coins in Bitcoin (not in dollars) from Binance's public archive, for search round 45. Nothing from 2026.

Plain English: every December we list the 12 coins that were traded most against Bitcoin, dead ones included, and fetch their 4-hour prices for the next year.

Usage:  python backtests/ratio_data.py --out /tmp/ratio
"""
import argparse
import concurrent.futures as cf
import io
import json
import re
import urllib.error
import urllib.request
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

BASE = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision"
YEARS, TOP, LEAST = range(2018, 2026), 12, 1e-5                        # LEAST: below this price one price step is more than 0.1%
NOT = {"WBTCBTC", "BTCSTBTC", "WBETHBTC", "PAXGBTC", "BCHSVBTC"}       # not coins of their own, gold, or a fork


def get(url):
    for k in range(4):
        try:
            return urllib.request.urlopen(url, timeout=40).read()
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
        except Exception:
            if k == 3:
                raise


def month(pair, step, ym):
    raw = get(f"{BASE}/data/spot/monthly/klines/{pair}/{step}/{pair}-{step}-{ym}.zip")
    if raw is None:
        return None
    z = zipfile.ZipFile(io.BytesIO(raw))
    a = pd.read_csv(z.open(z.namelist()[0]), header=None, usecols=[0, 1, 2, 3, 4, 7]).to_numpy(float)
    a[:, 0] = np.where(a[:, 0] > 1e14, a[:, 0] / 1e6, a[:, 0] / 1e3)   # newer files count in millionths of a second
    return a


def pairs():
    out, mark = set(), ""
    while True:
        x = get(f"{BASE}?delimiter=/&prefix=data/spot/monthly/klines/&marker={mark}").decode()
        out |= set(re.findall(r"<Prefix>data/spot/monthly/klines/([A-Z0-9]+BTC)/</Prefix>", x))
        if "<IsTruncated>true" not in x:
            return sorted(out - NOT)
        mark = re.search(r"<NextMarker>(.*?)</NextMarker>", x)[1]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    out = ap.parse_args().out
    out.mkdir(parents=True, exist_ok=True)
    P = pairs()
    with cf.ThreadPoolExecutor(24) as ex:
        jobs = {(p, y): ex.submit(month, p, "1d", f"{y - 1}-12") for p in P for y in YEARS}
        rank = {y: [] for y in YEARS}
        for (p, y), j in jobs.items():
            a = j.result()
            if a is not None and len(a) >= 20 and a[-1, 4] >= LEAST:
                rank[y].append((a[:, 5].sum(), p))
        pick = {y: [p for _, p in sorted(v, reverse=True)[:TOP]] for y, v in rank.items()}
        (out / "pick.json").write_text(json.dumps(pick, indent=1))
        print({y: (len(rank[y]), pick[y]) for y in YEARS})
        jobs = {(p, m): ex.submit(month, p, "4h", str(m)) for p in sorted({p for v in pick.values() for p in v}) for m in pd.period_range("2017-07", "2025-12", freq="M")}
        got = {}
        for (p, m), j in jobs.items():
            if j.result() is not None:
                got.setdefault(p, []).append(j.result())
    for p, v in got.items():
        a = np.vstack(v)
        a = a[np.argsort(a[:, 0])]
        np.save(out / f"{p}.npy", a[a[:, 0] < 1767225600])
    print("coins:", len(got))


if __name__ == "__main__":
    main()
