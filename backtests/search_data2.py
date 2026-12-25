"""Extra data for strategy search round 2 (plan: results/plans/2026-12-25_Search_Round2_plan.md). 2026 is never kept.

Plain English: Bitcoin's hourly prices (only used as a signal), what coin traders on borrowed money pay each other every few hours (the "funding" rate, Binance's
public archive) and the VIX, the US stock market's fear gauge. Prices of everything else come from search_data.py. As there, practice (up to 2022) and sealed
(2023 to 2025) go to different folders.

Usage:  python backtests/search_data.py --out /tmp/s1 --part cfd   (then coins)
        python backtests/search_data2.py --out /tmp/s1
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import io
import re
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

import coin_data as CD
import search_data as SD
import transfer_data as TD

VIX = "https://raw.githubusercontent.com/datasets/finance-vix/main/data/vix-daily.csv"     # copy of Cboe's own daily file


def read(url):
    z = zipfile.ZipFile(io.BytesIO(CD.get(url)))
    return z.open(z.namelist()[0])


def listed(prefix, pattern):
    return [m for m in sorted(set(re.findall(pattern, CD.get(f"{CD.BASE}?prefix={prefix}").decode()))) if m <= CD.LAST]


def keep(out, name, t, v):
    """One series: time (UTC seconds) and value."""
    for part, cut in (("practice", SD.CUT), ("sealed", SD.END)):
        k = t < int(cut.timestamp())
        (out / part / "extra").mkdir(parents=True, exist_ok=True)
        np.savez_compressed(out / part / "extra" / f"{name}.npz", t=t[k], v=v[k])
    print(name, len(t), pd.Timestamp(int(t[0]), unit="s"), pd.Timestamp(int(t[t < int(SD.END.timestamp())][-1]), unit="s"), flush=True)


def bitcoin(out, pool):
    if (out / "sealed" / "BTC.npz").exists():
        return
    ms = listed("data/spot/monthly/klines/BTCUSDT/1h/", r"1h-(\d{4}-\d\d)\.zip</Key>")
    a = np.concatenate(list(pool.map(lambda m: pd.read_csv(read(f"{CD.BASE}/data/spot/monthly/klines/BTCUSDT/1h/BTCUSDT-1h-{m}.zip"), header=None, usecols=range(5)).to_numpy(float), ms)))
    sec = np.where(a[:, 0] > 1e14, a[:, 0] / 1e6, a[:, 0] / 1e3).astype(np.int64)
    SD.save(out, "BTC", "Signal only", pd.DataFrame(dict(t=pd.to_datetime(sec, unit="s"), o=a[:, 1], h=a[:, 2], l=a[:, 3], c=a[:, 4])))


def funding(out, pool, coin):
    if (out / "sealed" / "extra" / f"FUND_{coin}.npz").exists():
        return
    base = f"data/futures/um/monthly/fundingRate/{coin}USDT/"
    ms = listed(base, r"fundingRate-(\d{4}-\d\d)\.zip</Key>")
    if not ms:
        return print(coin, "has no funding history")
    d = pd.concat(pool.map(lambda m: pd.read_csv(read(f"{CD.BASE}/{base}{coin}USDT-fundingRate-{m}.zip")), ms)).sort_values("calc_time")
    keep(out, f"FUND_{coin}", (d.calc_time // 1000).to_numpy(np.int64), (d.last_funding_rate / d.funding_interval_hours * 8).to_numpy(float))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True, type=Path)
    out = ap.parse_args().out
    v = pd.read_csv(io.StringIO(TD.get(VIX).text))
    v = v[(v.DATE >= "2002-01-01") & (v.DATE < "2026-01-01")]
    keep(out, "VIX", (pd.to_datetime(v.DATE) - pd.Timestamp(0)).dt.total_seconds().to_numpy(np.int64), v.CLOSE.to_numpy(float))
    with cf.ThreadPoolExecutor(12) as pool:
        bitcoin(out, pool)
        for f in sorted((out / "sealed").glob("*.npz")):
            if str(np.load(f)["meta"]) == "Coins":
                funding(out, pool, f.stem)


if __name__ == "__main__":
    main()
