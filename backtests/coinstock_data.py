"""Five-minute prices of US shares that live from Bitcoin (miners, exchanges, big owners), for search round 48. From Alpaca, 2026 never asked for.

Usage:  python backtests/coinstock_data.py --out /tmp/coinstock --start 2017-10-01 --end 2022-12-31        (2023 to 2025 only after something is locked)
"""
import argparse
import concurrent.futures as cf
import time
from pathlib import Path

import pandas as pd
import requests

import transfer_data as TD

# every share I know of that lived mainly from Bitcoin at some time, failed ones included
NAMES = "MARA RIOT MSTR COIN HUT BITF CLSK HIVE CAN EBON BTBT BTCM GREE SDIG CORZ BTDR CIFR IREN WULF ARBK SI BKKT SOS MIGI DGHI GRYP LGHL ANY".split()


def ask(symbol, step, start, end, adjustment):
    out, page = [], None
    while True:
        p = dict(timeframe=step, start=start, end=end, limit=10000, feed="sip", adjustment=adjustment, **({"page_token": page} if page else {}))
        for k in range(6):
            r = requests.get(f"https://data.alpaca.markets/v2/stocks/{symbol}/bars", params=p, headers=TD.KEYS, timeout=60)
            if r.status_code != 429:
                break
            time.sleep(5)
        r.raise_for_status()
        j = r.json()
        out += j.get("bars") or []
        page = j.get("next_page_token")
        if not page:
            return pd.DataFrame(out)


def one(symbol, start, end):
    b = ask(symbol, "5Min", start, end, "raw")
    if not len(b):
        return None, None
    t = pd.to_datetime(b.t).dt.tz_convert("America/New_York")
    m = t.dt.hour * 60 + t.dt.minute
    b = b.assign(day=t.dt.tz_localize(None).dt.normalize(), bar=(m - 570) // 5)[(m >= 570) & (m < 960)][["day", "bar", "o", "c", "v"]]      # 09:30 to 16:00 in New York
    d = ask(symbol, "1Day", start, end, "all")
    d["day"] = pd.to_datetime(d.t.str[:10])
    return b, d.set_index("day")[["o", "c"]]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--start", required=True)
    ap.add_argument("--end", required=True)
    a = ap.parse_args()
    if a.end >= "2026":
        raise SystemExit("2026 stays locked.")
    a.out.mkdir(parents=True, exist_ok=True)
    with cf.ThreadPoolExecutor(6) as ex:
        got = dict(zip(NAMES, ex.map(lambda s: one(s, a.start, a.end), NAMES)))
    got = {s: v for s, v in got.items() if v[0] is not None}
    pd.to_pickle(got, a.out / f"bars_{a.start[:4]}.pkl")
    print({s: (str(v[0].day.min().date()), v[0].day.nunique()) for s, v in got.items()})


if __name__ == "__main__":
    main()
