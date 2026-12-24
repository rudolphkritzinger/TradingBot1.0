"""Real Exness dollar-yen spread, from Exness's own tick history (bid and ask).

Plain English: the spread is what you pay to get in and out. This measures it on every Tokyo bank night at the moment the
payday trade opens (00:55 UTC minus 9 hours, or the first price after the weekend) and at the moment it closes.
Only the gap between bid and ask is used. No profit is worked out here.

Files: https://www.exness.com/tick-history/  (ticks.ex2archive.com/ticks/USDJPYm/2025/11/Exness_USDJPYm_2025_11.zip)
Run:   python research/exness_spread.py --data <folder with the zip files> --out <spreads.csv>
"""
import argparse
import re
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backtests"))
from tokyo_fix_v1 import business_day, paydays  # noqa: E402


def one(path):
    sym, y, mth = re.match(r"Exness_(.+)_(\d{4})_(\d\d)\.zip", path.name).groups()
    d = pd.read_csv(path, usecols=["Timestamp", "Bid", "Ask"])
    t = pd.to_datetime(d.Timestamp, format="mixed", utc=True).dt.tz_localize(None).to_numpy("datetime64[ms]")
    sp = (d.Ask - d.Bid).to_numpy() * 100                       # in pips
    pct = (d.Ask / d.Bid - 1).to_numpy() * 100
    rows = []
    for day in pd.date_range(f"{y}-{mth}-01", periods=31):
        if day.month != int(mth) or not business_day(day.date()):
            continue
        fix = np.datetime64(day + pd.Timedelta(minutes=55), "ms")
        i, j = np.searchsorted(t, fix - np.timedelta64(540, "m")), np.searchsorted(t, fix)
        if j >= len(t) or i == 0 or t[i] >= fix - np.timedelta64(60, "m"):
            continue                                            # the night starts in last month's file, or a hole
        near = lambda k: slice(k, max(k + 1, int(np.searchsorted(t, t[k] + np.timedelta64(60, "s")))))
        rows.append((sym, str(day.date()), day.dayofweek, sp[i], np.median(sp[near(i)]), sp[j], np.median(sp[near(j)]),
                     pct[i], pct[j], sp[i:j].max(), str(t[i])))
    hours = pd.Series(sp).groupby(pd.DatetimeIndex(t).hour).median()
    return rows, (sym, f"{y}-{mth}", hours)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    a = ap.parse_args()
    with Pool(3) as p:
        res = p.map(one, sorted(a.data.glob("Exness_*.zip")), chunksize=1)
    s = pd.DataFrame([r for x, _ in res for r in x], columns=["symbol", "date", "weekday", "entry", "entry_1min", "exit", "exit_1min",
                                                              "entry_pct", "exit_pct", "worst_overnight", "entry_time"])
    pay = {str(d) for d in paydays(2022, 2026)}
    s["payday"] = s.date.isin(pay)
    s["year"] = s.date.str[:4]
    s["round_trip_pct"] = (s.entry_pct + s.exit_pct) / 2        # buy at the ask, sell at the bid: half of each spread
    s.to_csv(a.out, index=False)
    q = s[s.payday]
    print("Paydays, pips:")
    print(q.groupby(["symbol", "year"])[["entry", "entry_1min", "exit", "exit_1min", "worst_overnight", "round_trip_pct"]]
          .agg(["median", "mean", "max"]).round(4).to_string())
    print("Entry spread, Mondays (after the weekend) against other days:")
    print(q.assign(monday=q.weekday == 0).groupby(["symbol", "monday"])[["entry", "exit", "round_trip_pct"]].agg(["median", "mean", "max", "size"]).round(4).to_string())
    print("Median spread by UTC hour, latest month:")
    for sym, mth, h in [x for _, x in res if x[1] == "2026-11"]:
        print(sym, mth, h.round(2).to_dict())
