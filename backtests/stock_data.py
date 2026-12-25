"""Daily prices of the 500 most traded US companies of each month, dead companies included, for search round 11. Nothing from 2026 is kept.

Plain English: takes the stored prices of all US stocks, joins renames, adds splits and dividends back (code of the stock picker test), and keeps every company that was ever
among the 500 most traded. Each day is split in two: the move from last close to open, and from open to close.

Usage:  unpack /mnt/project-files/stock-data/alpaca/alpaca_daily_raw_part1.tar and _part2.tar into one folder, then
        python backtests/stock_data.py --raw /tmp/stk/raw --out /tmp/stocks.npz
"""
import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "stock_picker"))
import panel  # noqa: E402
from picker_test1 import is_stock  # noqa: E402

TOP = 500
# spin-offs, splits and pay-outs that the lists miss: the fall (or jump) was not a loss, so the night move is set to zero
NOT_REAL = {("HTZ", "2016-07-01"), ("EVHC", "2016-12-02"), ("BTI", "2017-02-14"), ("DB", "2017-03-21"), ("DLPH", "2017-12-05"), ("EQT", "2018-11-13"), ("AABA", "2019-09-24"), ("IR", "2020-03-02"),
            ("ARNC", "2020-04-01"), ("DD", "2025-11-03"), ("YUM", "2016-11-01"), ("ETP", "2017-05-01"), ("DVMT", "2018-12-24"), ("B", "2019-01-02"), ("FOX", "2019-03-19"), ("FOXA", "2019-03-19"),
            ("RTX", "2020-04-03"), ("ITUB", "2021-10-04"), ("AMC", "2022-08-22"), ("LH", "2023-07-03")}
BAD_OPEN = ["2023-01-24"]                                    # New York opening prices of this day were wrong and trades were cancelled: use the close
LAST_LOSS = {"SIVB": -.99, "SBNY": -.99}                     # banks that never opened again on the exchange: a holder lost almost everything

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    b, info, days = panel.build(a.raw)
    b = b[b.date < "2026-01-01"]
    good = {c for c, t, n in zip(info.index, info.ticker, info.name) if is_stock(t, n)}
    b = b[b.company.isin(good)].copy()
    prev = b.close.shift().where(b.company.eq(b.company.shift()))
    bad = b.date.isin(pd.to_datetime(BAD_OPEN))
    b.loc[bad, "open"] = b.close[bad]
    b["night"] = b.open / prev * b.step - 1
    b["day"] = b.close / b.open - 1
    spin = pd.read_parquet(f"{a.raw}/actions_spin_off.parquet").dropna(subset=["source_symbol", "ex_date"])
    spun = {(x, str(d)[:10]) for x, d in zip(spin.source_symbol, spin.ex_date)} | NOT_REAL
    hit = np.array([k in spun for k in zip(b.ticker, b.date.dt.strftime("%Y-%m-%d"))])
    print("spin-off nights set to zero:", int(hit.sum()))
    b.loc[hit, "night"] = 0.0
    b["money"] = b.close * b.volume
    wide = {k: b.pivot(index="date", columns="company", values=k) for k in ("night", "day", "money", "close")}
    med = wide["money"].rolling(126, min_periods=100).median()
    price = wide["close"]
    month = med.index.to_series().dt.month
    end = month.ne(month.shift(-1)).to_numpy()
    rank = med.where(price > 5)[end].rank(axis=1, ascending=False)
    keep = rank.columns[(rank <= TOP).any()]
    T = info.loc[keep]
    night, day = wide["night"][keep].copy(), wide["day"][keep].copy()
    for c, t in T.ticker.items():
        if t in LAST_LOSS:
            i = night.index.get_loc(day[c].last_valid_index()) + 1
            night.iloc[i, night.columns.get_loc(c)], day.iloc[i, day.columns.get_loc(c)] = LAST_LOSS[t], 0.0
            print("last loss booked:", t, night.index[i].date())
    np.savez(a.out, t=night.index.to_numpy().astype("datetime64[D]").astype(int), ticker=T.ticker.to_numpy(str), night=night.to_numpy(np.float32), day=day.to_numpy(np.float32), money=wide["money"][keep].to_numpy(np.float32),
             price=price[keep].to_numpy(np.float32), rank=rank[keep].reindex(night.index).to_numpy(np.float32))
    print(len(keep), "companies,", len(night), "days,", night.index[0].date(), "to", night.index[-1].date(), "; ended before the last day:", int((T.z < days[-1]).sum()))
