"""Finds blank-cheque companies (SPACs) in the stored prices of all US stocks, by how they trade, for search round 32. Nothing from 2026 is kept.

Plain English: a blank-cheque company holds about $10 a share in cash until it buys a business. So its share starts near $10 and hardly moves. That fingerprint of the first 20
trading days finds them without names, and it also finds those that later merged, collapsed or closed. Names can't do that, because they change after a merger.

Usage:  unpack /mnt/project-files/stock-data/alpaca/alpaca_daily_raw_part1.tar and _part2.tar into one folder, then
        python backtests/shell_data.py --raw /tmp/spac/raw/raw --out /tmp/spac
"""
import argparse
import sys
from pathlib import Path

import pandas as pd

import transfer_data as TD

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "stock_picker"))
import panel  # noqa: E402

FIRST = 20                                                             # trading days that make the fingerprint

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    for k in ("raw", "out"):
        ap.add_argument(f"--{k}", type=Path, required=True)
    a = ap.parse_args()
    b, info, _ = panel.build(a.raw)
    b = b[b.date < "2026-01-01"].copy()
    b["r"] = b.close / b.close.shift().where(b.company.eq(b.company.shift())) * b.step - 1
    h = b[b.groupby("company").cumcount() < FIRST]
    g = h.groupby("company")
    q = pd.DataFrame(dict(first=g.date.first(), n=g.size(), low=g.close.min(), high=g.close.max(), swing=g.r.std(), paid=(h.step != 1).groupby(h.company).sum(), ticker=g.ticker.first()))
    fund = info.name.str.contains(r"\bETF|\bfund|\btrust,? series|municipal", case=False)
    q = q[(q["first"] > "2016-01-10") & (q.n == FIRST) & (q.low > 9.3) & (q.high < 10.7) & (q.swing < .01) & (q.paid == 0) & ~q.ticker.str.fullmatch(r".{4}[UWR]") & ~fund.reindex(q.index).fillna(False)]
    b = b[b.company.isin(q.index)].copy()
    g = b.groupby("company")
    before, after = g.close.shift(), g.close.shift(-1)                   # one wrong price: far off both its neighbours, which agree with each other
    wrong = (b.step == 1) & ((b.close / before - 1).abs() > .15) & ((b.close / after - 1).abs() > .15) & ((after / before - 1).abs() < .05)
    b.loc[wrong, "close"] = before[wrong]
    b["r"] = b.close / g.close.shift() * b.step - 1
    print("wrong single prices repaired:", int(wrong.sum()))
    b["money"] = b.close * b.volume
    for k in ("close", "r", "money"):
        b.pivot(index="date", columns="company", values=k).to_pickle(a.out / f"{k}.pkl")
    q.join(info[["tickers", "name"]]).to_csv(a.out / "list.csv")
    j = {s: TD.get(TD.ALPACA, params=dict(symbols=s, timeframe="1Day", start="2016-01-01", end="2025-12-31", limit=10000, adjustment="all", feed="sip"), headers=TD.KEYS).json()["bars"][s] for s in ("SPY", "BIL")}
    pd.DataFrame({s: pd.Series([x["c"] for x in v], pd.to_datetime([x["t"][:10] for x in v])) for s, v in j.items()}).to_pickle(a.out / "index.pkl")
    print(len(q), "companies, by first year:", q["first"].dt.year.value_counts().sort_index().to_dict())
