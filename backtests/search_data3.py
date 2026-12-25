"""Hourly prices of nine more currency pairs, for the refining round of the raw materials idea (plan: results/plans/2026-12-25_Raw_Materials_v2_plan.md).

Plain English: same free Oanda source and same two folders as search_data.py: practice (up to 2022) and sealed (2023 to 2025). 2026 is never downloaded.

Usage:  python backtests/search_data.py --out /tmp/s1 --part cfd
        python backtests/search_data3.py --out /tmp/s1
"""
import argparse
import concurrent.futures as cf
import io
import re
from pathlib import Path

import pandas as pd

import search_data as SD
import transfer_data as TD

PAIRS = "USDZAR USDNOK USDMXN AUDJPY NZDJPY CADJPY EURAUD EURNZD EURCAD".split()


def pair(out, pool, name):
    if (out / "sealed" / f"{name}.npz").exists():
        return
    url, files = f"{TD.HF}/api/datasets/bunqi/OANDA_{name}_{name}/tree/main/60?limit=1000", []
    while url:
        r = TD.get(url)
        files += [x["path"] for x in r.json()]
        url = r.links.get("next", {}).get("url")
    files = [f for f in files if f.endswith(".parquet") and re.search(r"_(\d{4})-\d\d-\d\d_to", f)[1] in SD.YEARS]
    d = pd.concat(pool.map(lambda f: pd.read_parquet(io.BytesIO(TD.get(f"{TD.HF}/datasets/bunqi/OANDA_{name}_{name}/resolve/main/{f}").content)), files))
    SD.save(out, name, "Commodity pairs", pd.DataFrame(dict(t=pd.to_datetime(d.time.to_numpy(), unit="s"), o=d.open.to_numpy(), h=d.high.to_numpy(), l=d.low.to_numpy(), c=d.close.to_numpy())))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True, type=Path)
    a = ap.parse_args()
    with cf.ThreadPoolExecutor(16) as files, cf.ThreadPoolExecutor(3) as pairs:
        list(pairs.map(lambda n: pair(a.out, files, n), PAIRS))
