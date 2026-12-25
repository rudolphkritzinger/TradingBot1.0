"""Daily prices and funding fees of every Binance dollar futures coin, removed coins included, for search round 12. Nothing from 2026 is downloaded.

Plain English: Binance keeps the files of coins it has removed, so the list is complete. One table per kind: open, high, low, close, dollars traded, and the funding fee of each day.

Usage:  python backtests/perp_data.py --out /tmp/perps
"""
import argparse
import concurrent.futures as cf
import io
import re
import zipfile
from pathlib import Path

import pandas as pd

import coin_data as CD

ROOT, LAST = "data/futures/um/monthly", "2025-12"


def listing(prefix, deep=False):
    """All folder names (or file names) below a prefix of the public archive."""
    out, mark = [], ""
    while True:
        x = CD.get(f"{CD.BASE}?{'' if deep else 'delimiter=/&'}prefix={prefix}&marker={mark}").decode()
        got = re.findall(r"<Key>([^<]+)</Key>" if deep else r"<CommonPrefixes><Prefix>([^<]+)</Prefix>", x)
        out += got
        if "<IsTruncated>true" not in x or not got:
            return out
        mark = got[-1]


def table(key, names):
    z = zipfile.ZipFile(io.BytesIO(CD.get(f"{CD.BASE}/{key}")))
    d = pd.read_csv(z.open(z.namelist()[0]), header=None, dtype=str)
    d = d[pd.to_numeric(d[0], errors="coerce").notna()].iloc[:, :len(names)].astype(float)
    d.columns = names
    return d


def files(prefix):
    return [k for k in listing(prefix, True) if k.endswith(".zip") and k[-11:-4] <= LAST]


def one(sym):
    k = files(f"{ROOT}/klines/{sym}/1d/")
    if not k:
        return sym, None, None
    d = pd.concat([table(x, "t open high low close volume end money".split()) for x in k])
    d["t"] = pd.to_datetime(d.t, unit="ms")
    f = [table(x, ["t", "hours", "rate"]) for x in files(f"{ROOT}/fundingRate/{sym}/")]
    r = None
    if f:
        f = pd.concat(f)
        f["t"] = (pd.to_datetime(f.t, unit="ms") - pd.Timedelta(seconds=60)).dt.floor("D")      # the fee paid at midnight belongs to the day that just ended
        r = f.groupby("t").rate.sum()
    return sym, d.drop_duplicates("t").set_index("t"), r


def fetch(out):
    """Every coin up to the month LAST."""
    out.mkdir(parents=True, exist_ok=True)
    syms = [s for s in (p.split("/")[-2] for p in listing(f"{ROOT}/klines/")) if re.fullmatch(r"[A-Z0-9]+USDT", s)]
    print(len(syms), "contracts", flush=True)
    with cf.ThreadPoolExecutor(48) as pool:
        got = [x for x in pool.map(one, syms) if x[1] is not None]
    for k in ("open", "high", "low", "close", "money"):
        pd.DataFrame({s: d[k] for s, d, _ in got}).sort_index()[:LAST].to_pickle(out / f"{k}.pkl")
    pd.DataFrame({s: r for s, _, r in got if r is not None}).sort_index()[:LAST].to_pickle(out / "fee.pkl")
    print(len(got), "coins with prices,", sum(r is not None for *_, r in got), "with fees")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True, type=Path)
    fetch(ap.parse_args().out)
