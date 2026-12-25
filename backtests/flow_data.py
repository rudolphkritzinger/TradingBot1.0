"""Who was buying: for every Binance coin, how much was bought by people in a hurry and how large the trades were, day by day, for search round 23. Nothing from 2026 is downloaded.

Plain English: in every trade one side is in a hurry and takes the price on offer. Binance notes how much of the day's trade was a buyer in a hurry, and how many trades there were.
Two sets: all dollar futures (2020 to 2025) and all coins priced in Bitcoin (2017 to June 2020). Removed coins are included.

Usage:  python backtests/flow_data.py --out /tmp/flow --part futures   and again with  --part bitcoin
"""
import argparse
import concurrent.futures as cf
import re
from pathlib import Path

import pandas as pd

import perp_data as P

COLS = "t open high low close volume end money trades hurry_coins hurry".split()
SETS = dict(futures=("data/futures/um/monthly/klines", r"[A-Z0-9]+USDT", "2025-12"), bitcoin=("data/spot/monthly/klines", r"[A-Z0-9]+BTC", "2020-06"))

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--part", choices=SETS, required=True)
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    root, name, last = SETS[a.part]

    def one(sym):
        k = [x for x in P.files(f"{root}/{sym}/1d/") if x[-11:-4] <= last]
        if not k:
            return sym, None
        d = pd.concat([P.table(x, COLS) for x in k])
        d["t"] = pd.to_datetime(d.t, unit="ms")
        return sym, d.drop_duplicates("t").set_index("t")

    syms = [s for s in (p.split("/")[-2] for p in P.listing(f"{root}/")) if re.fullmatch(name, s)]
    with cf.ThreadPoolExecutor(60) as pool:
        got = {s: d for s, d in pool.map(one, syms) if d is not None}
    for k in ("open", "high", "low", "close", "money", "trades", "hurry"):
        pd.DataFrame({s: d[k] for s, d in got.items()}).sort_index()[:last].to_pickle(a.out / f"{a.part}_{k}.pkl")
    print(a.part, len(got), "coins,", min(d.index[0] for d in got.values()).date(), "to", max(d.index[-1] for d in got.values()).date())
