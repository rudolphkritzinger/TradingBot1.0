"""Special moments in the life of US companies, for search round 20: takeover agreements, share splits, spin-offs and new listings. Nothing from 2026 is kept.

Plain English: adds four more lists to the companies and prices of news_data.py.

Sources: company filings of the kind "material agreement" or "other event" (8-K) from Hugging Face, ZipLime/earnings-calendar, data/events, saved as ev0 to ev2.parquet, revision dbd80c6b;
splits and spin-offs from Alpaca's lists in --raw.
Usage:  news_data.py first, then  python backtests/company_data.py --raw /tmp/stk/raw --news /tmp/news --panel /tmp/news/panel
"""
import argparse
from pathlib import Path

import pandas as pd

END = "2025-12-31"

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    for k in ("raw", "news", "panel"):
        ap.add_argument(f"--{k}", type=Path, required=True)
    a = ap.parse_args()
    names, life = pd.read_pickle(a.panel / "names.pkl"), pd.read_pickle(a.panel / "life.pkl")

    def owner(e, symbol, day, slack=7):
        """The company that carried this ticker on that day, give or take a week."""
        e = e.dropna(subset=[symbol, day]).copy()
        e["ticker"], e["day"] = e[symbol].str.upper().str.replace("-", "."), pd.to_datetime(e[day])
        e = e[(e.day <= END) & (e.day >= "2016-01-01")].merge(names, on="ticker")
        w = pd.Timedelta(days=slack)
        return e[(e.day >= e["min"] - w) & (e.day <= e["max"] + w)].drop_duplicates(["company", "day"])

    f = pd.concat([pd.read_parquet(p, columns=["ticker", "item", "filed_date"], filters=[("item", "in", ["1.01", "8.01"])]) for p in sorted(a.news.glob("ev*.parquet"))])
    f = owner(f, "ticker", "filed_date")
    f[["company", "day"]].to_pickle(a.panel / "agreements.pkl")
    out = {}
    for kind, symbol in (("forward_split", "symbol"), ("reverse_split", "symbol"), ("spin_off", "new_symbol")):
        d = pd.read_parquet(a.raw / f"actions_{kind}.parquet")
        if kind == "reverse_split":                                   # a reverse split often brings a new ticker
            d = pd.concat([d, d.dropna(subset=["new_symbol"]).assign(symbol=lambda z: z.new_symbol)])
        d["times"] = d.new_rate.astype(float) / d[{"spin_off": "source_rate"}.get(kind, "old_rate")].astype(float)
        out[kind] = owner(d, symbol, "ex_date")[["company", "day", "times"]].assign(kind=kind)
        print(kind, out[kind].groupby(out[kind].day.dt.year).size().to_dict())
    pd.concat(out.values()).to_pickle(a.panel / "moments.pkl")
    new = life[life["first"] > "2016-01-20"]
    print("agreement filings", len(f), "; new listings", new.groupby(new["first"].dt.year).size().to_dict())
