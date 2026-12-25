"""Hourly traded prices of Bitcoin and ETH futures that end on a fixed date, from Deribit's public price address, for search round 19. Nothing after 2025 is asked for.

Plain English: once a day, at 08:00 UTC, we note what each future traded at in the hour before. That is the moment of Deribit's official price, so future and coin are compared at the same time.

Usage:  python backtests/deribit_data.py --out /tmp/deribit --coins /tmp/coins, then
        python backtests/dated_data.py --out /tmp/deribit
"""
import argparse
import concurrent.futures as cf
from pathlib import Path

import pandas as pd

from deribit_data import DAY, LAST, ask, bars

HISTORY = "https://history.deribit.com/api/v2/public/"               # the only complete list of ended futures

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    for cur in ("BTC", "ETH"):
        rows = [x for x in ask("get_instruments", HISTORY, currency=cur, kind="future", expired="true") if x.get("settlement_period") == "month"]
        jobs = []
        for x in rows:
            end = pd.Timestamp(x["expiration_timestamp"], unit="ms")
            if end > LAST or end < pd.Timestamp("2017-10-01"):
                continue
            start = max(pd.Timestamp(x["creation_timestamp"], unit="ms").normalize(), pd.Timestamp("2017-08-25"))
            jobs += [(x["instrument_name"], end, t, min(t + 60 * DAY, end)) for t in pd.date_range(start, end, freq="60D")]
        with cf.ThreadPoolExecutor(6) as pool:
            got = list(pool.map(lambda j: bars(j[0], j[2], j[3], "60").assign(name=j[0], end=j[1].normalize()), jobs))
        d = pd.concat([g for g in got if len(g)])
        d = d[d.t.dt.hour == 7].assign(day=lambda z: z.t.dt.normalize()).drop_duplicates(["name", "day"])
        d[["name", "end", "day", "c", "v"]].rename(columns=dict(c="price", v="coins")).to_pickle(a.out / f"{cur}_dated.pkl")
        print(cur, d.name.nunique(), "futures,", len(d), "daily prices,", d.day.min().date(), "to", d.day.max().date())
