"""Daily prices of US preferred shares and small listed bonds, for search round 33. Nothing from 2026 is kept.

Plain English: a preferred share pays a fixed dividend, like a bond that trades on the exchange at about $25. The list comes from Alpaca's list of US listings, dead ones included.
Newer prices (2016 on) come from Alpaca. Older ones (to November 2017) come from a Kaggle file that only holds what still traded in 2017.

Usage:  python backtests/preferred_data.py --zip /tmp/long/funds.zip --out /tmp/pref
"""
import argparse
import concurrent.futures as cf
import re
import zipfile
from pathlib import Path

import pandas as pd

import closed_data as D
import transfer_data as TD

SHARE = re.compile(r"\.PR[A-Z]?$")
WORDS = re.compile(r"PREFERRED|\bPFD\b|\bPRF\b|DEPOSITARY SH|NOTES? DUE|DEBENTURE|SENIOR NOTE|SUBORDINATED NOTE|\bTRUPS\b", re.I)
NOT = re.compile(r"AMERICAN DEPOSITARY|GLOBAL DEPOSITARY|\bADR\b|\bADS\b|ETF|\bETN\b|EXCHANGE.TRADED NOTE|\bLONG\b|\bSHORT\b|INDEX|ISHARES|FUND|WARRANT|RIGHTS?\b|UNITS?\b|LEVERAGED|COMMODITY|CONVERTIBLE|\bCONV\b|WHEN.ISSUED", re.I)
MARKET = "SPY TLT LQD HYG PFF BIL".split()                              # index funds to hedge with, and bills


def issuer(symbol, name):
    """Who has to pay: the letters before .PR, or the first two words of the name."""
    w = re.sub(r"[^A-Z0-9 ]", "", name.upper()).split()
    return " ".join(w[:4 if "OF" in w[:2] else 2]) or symbol.split(".")[0]


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    for k in ("zip", "out"):
        ap.add_argument(f"--{k}", required=True, type=Path)
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    got = {}
    for s in ("active", "inactive"):
        for x in TD.get(D.LIST, params=dict(asset_class="us_equity", status=s), headers=TD.KEYS).json():
            if (SHARE.search(x["symbol"]) or WORDS.search(x["name"])) and not NOT.search(x["name"]) and re.fullmatch(r"[A-Z]+(\.PR[A-Z]?)?", x["symbol"]):
                got.setdefault(x["symbol"], (x["name"], issuer(x["symbol"], x["name"])))
    z = zipfile.ZipFile(a.zip)
    old = {s: t for s in list(got) + MARKET if (t := D.old_table(z, s.replace(".PR", "_") if s[-3:] != ".PR" else s[:-3] + "_")) is not None}
    pd.DataFrame({s: t.Close for s, t in old.items()}).to_pickle(a.out / "old_close.pkl")
    pd.DataFrame({s: t.Close * t.Volume for s, t in old.items()}).to_pickle(a.out / "old_money.pkl")
    names, new = list(got) + MARKET, {}
    with cf.ThreadPoolExecutor(6) as pool:
        for d in pool.map(D.new_table, [names[k:k + 20] for k in range(0, len(names), 20)]):
            new.update(d)
    day = lambda b: pd.to_datetime([x["t"][:10] for x in b])  # noqa: E731
    pd.DataFrame({s: pd.Series([x["c"] for x in b], day(b)) for s, b in new.items()}).sort_index()[:"2025"].to_pickle(a.out / "new_close.pkl")
    pd.DataFrame({s: pd.Series([x["c"] * x["v"] for x in b], day(b)) for s, b in new.items()}).sort_index()[:"2025"].to_pickle(a.out / "new_money.pkl")
    pd.DataFrame(got, ["name", "issuer"]).T.to_csv(a.out / "names.csv")
    print(len(got), "preferred shares and small bonds listed,", len(old) - len(MARKET), "with old prices,", len(new) - len(MARKET), "with new prices")
