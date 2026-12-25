"""End-of-day SPY option prices for search round 9: 2010 to 2019 from one free source, 2019 to 2025 from another. Nothing from 2026 is kept.

Plain English: the price at which you could buy and sell each insurance contract at the close of each day.

Usage:  python backtests/option_data.py --out /tmp/opt --year 2010        (one year at a time; years can run side by side)
"""
import argparse
import json
import subprocess
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

KAGGLE = "https://www.kaggle.com/api/v1/datasets/download/"
SETS = dict(a="dudesurfin/spy-options-eod-volatility-surface-2010-2023", b="shankerabhigyan/s-and-p500-options-spy-implied-volatility-2019-24")
COLS = "day exp strike put bid ask delta".split()


def keep(d):
    """Contracts a rule could hold: up to 13 months away, not absurdly far from the price."""
    left = d.exp - d.day
    return d[(left >= 0) & (left <= 400) & ((left <= 130) | ((d.put == 0) & (left > 130))) & (d.ask > 0)]


def first(z, year):
    d = pd.read_parquet(z.open(f"spy_eod_{year}.parquet"))
    d.columns = [c.strip().strip("[]") for c in d]
    day, exp = (pd.to_datetime(d[c].str.strip()).to_numpy().astype("datetime64[D]").astype(int) for c in ("QUOTE_DATE", "EXPIRE_DATE"))
    out = [pd.DataFrame(dict(day=day, exp=exp, strike=d.STRIKE, put=p, bid=d[f"{s}_BID"], ask=d[f"{s}_ASK"], delta=d[f"{s}_DELTA"].abs())) for p, s in ((0, "C"), (1, "P"))]
    spot = pd.Series(d.UNDERLYING_LAST.to_numpy(), day).groupby(level=0).last()
    return pd.concat(out), spot


def second(z, year):
    """The file is one huge line of days; it is read piece by piece."""
    dec, buf, out, f = json.JSONDecoder(), "", [], z.open(f"spy_options_data_{year % 100}.json")
    num = lambda x, k: np.array([float(r[k]) for r in x])  # noqa: E731
    date = lambda x, k: np.array([r[k] for r in x], "datetime64[D]").astype(int)  # noqa: E731
    while True:
        more = f.read(1 << 24).decode()
        buf += more
        while True:
            j = buf.find("]")
            i = buf.rfind("[", 0, max(j, 0))                       # some years are a list of days, others name each day
            if j < 0:
                break
            if i < 0:                                             # the bracket that closes the whole file
                buf = buf[j + 1:]
                continue
            x = dec.decode(buf[i:j + 1])
            buf = buf[j + 1:]
            if x:
                out.append(keep(pd.DataFrame(dict(day=date(x, "date"), exp=date(x, "expiration"), strike=num(x, "strike"), put=np.array([r["type"] == "put" for r in x]).astype(int), bid=num(x, "bid"), ask=num(x, "ask"), delta=np.abs(num(x, "delta"))))))
        if not more:
            break
    return pd.concat(out), None


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--year", required=True, type=int)
    ap.add_argument("--source", choices=("a", "b"))
    a = ap.parse_args()
    s = a.source or ("a" if a.year < 2020 else "b")
    f = a.out / f"{s}.zip"
    if not f.exists():
        subprocess.run(["curl", "-sfL", "-o", str(f), KAGGLE + SETS[s]], check=True)
    d, spot = (first if s == "a" else second)(zipfile.ZipFile(f), a.year)
    d = keep(d)[COLS].astype(dict(day="int32", exp="int32", put="int8", strike="float32", bid="float32", ask="float32", delta="float32")).sort_values(["day", "exp", "put", "strike"])
    d = d.drop_duplicates(["day", "exp", "put", "strike"])
    assert d.day.max() < 20454, "2026 must not be kept"
    d.to_parquet(a.out / f"spy_{s}_{a.year}.parquet")
    if spot is not None:
        spot.to_pickle(a.out / f"spot_{s}_{a.year}.pkl")
    print(s, a.year, len(d), "days", d.day.nunique(), "no bid %.3f" % (d.bid <= 0).mean(), "ask below bid", int((d.ask < d.bid).sum()), flush=True)
