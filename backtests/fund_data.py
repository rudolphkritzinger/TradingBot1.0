"""Daily prices of all US exchange-traded funds that could be found, closed ones included, for search round 10. Nothing from 2026 is kept.

Plain English: 2005 to 2015 comes from a snapshot of November 2017, so funds that closed before then are missing. 2016 to 2025 comes from Alpaca, closed funds included.

Usage:  python backtests/fund_data.py --out /tmp/funds --long /tmp/long        (after long_data.py, which downloads the snapshot)
"""
import argparse
import concurrent.futures as cf
import re
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
import requests

import transfer_data as TD

FUND = re.compile(r"\bETF\b|\bETN\b|ISHARES|SPDR|PROSHARES|VANGUARD|INVESCO|POWERSHARES|WISDOMTREE|VANECK|MARKET VECTORS|FIRST TRUST|GLOBAL X|SELECT SECTOR|EXCHANGE.TRADED|INDEX FUND|SCHWAB|DIREXION|GUGGENHEIM|IPATH|UNITED STATES (?:OIL|NATURAL GAS|GASOLINE|COMMODITY|12|BRENT)|GOLD (?:TRUST|SHARES)|SILVER TRUST|CURRENCYSHARES", re.I)
# borrowed money, bets on a fall, fear funds, single stocks, coins (the coins are tested apart)
OUT = re.compile(r"ULTRA|[-+]?[1-4](?:\.\d+)?X\b|\bX[2-4]\b|\bBULL\b|\bBEAR\b|\bSHORT\b(?!.{0,3}(?:TERM|DURATION|MATURITY|TREASURY|INTERMEDIATE))|INVERSE|\bVIX\b|LEVERAGED|DOUBLE|TRIPLE|DAILY|BITCOIN|ETHER|CRYPTO|BLOCKCHAIN|\bCOIN\b|SOLANA|\bXRP\b|OPTION INCOME|COVERED CALL|ACQUISITION|\bLP\b UNIT|PREFERRED STOCK|DEPOSITARY SHARES|NOTES? DUE", re.I)


COMPANIES = {"SCHW", "IVZ", "PATH", "EMC", "INFO", "LAZR"}                                 # companies whose names look like funds, or whose ticker a fund took over

# ordinary funds, big in 2005 to 2015, that the name list misses (closed, renamed or oddly named)
MISSED = "UNG RSX AMJ CSJ CIU INP PIN HEWG ADRE FM JJC JJG TOTL CRED HYLD".split()


def names():
    d = []
    for s in ("active", "inactive"):
        r = requests.get("https://paper-api.alpaca.markets/v2/assets", params=dict(status=s, asset_class="us_equity"), headers=TD.KEYS, timeout=60)
        r.raise_for_status()
        d += [(x["symbol"], x["name"] or "", s, x["exchange"]) for x in r.json()]
    d = pd.DataFrame(d, columns="symbol name status exchange".split()).drop_duplicates("symbol")
    d = d[(d.symbol.str.fullmatch(r"[A-Z]{1,5}") & (d.exchange != "OTC") | d.symbol.str.fullmatch(r"[A-Z]{3,4}")) & d.name.str.contains(FUND)]
    d = d[~d.name.str.contains(OUT) & ~d.symbol.isin(COMPANIES | set(MISSED))]
    return pd.concat([d, pd.DataFrame(dict(symbol=MISSED, name="added by hand", status="inactive", exchange=""))], ignore_index=True)


def bars(syms):
    out, tok = [], None
    while True:
        p = dict(symbols=",".join(syms), timeframe="1Day", start="2016-01-01", end="2025-12-31", limit=10000, adjustment="all", feed="sip")
        j = TD.get(TD.ALPACA, params=p | ({"page_token": tok} if tok else {}), headers=TD.KEYS).json()
        out += [(s, x["t"][:10], x["c"], x["c"] * x["v"]) for s, b in (j.get("bars") or {}).items() for x in b]
        tok = j.get("next_page_token")
        if not tok:
            return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--long", required=True, type=Path)
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    n = names()
    n.to_csv(a.out / "names.csv", index=False)
    print("funds by name:", n.status.value_counts().to_dict(), flush=True)
    z, c, v = zipfile.ZipFile(a.long / "funds.zip"), {}, {}
    have = {re.sub(r"ETFs/|\.us\.txt", "", f).upper(): f for f in z.namelist() if f.startswith("ETFs/")}
    for s in sorted(set(have) & set(n.symbol)):
        try:
            d = pd.read_csv(z.open(have[s]), parse_dates=["Date"], index_col=0)
        except (pd.errors.EmptyDataError, KeyError):
            continue
        c[s], v[s] = d.Close[:"2017-11-10"], (d.Close * d.Volume)[:"2017-11-10"]
    pd.DataFrame(c).to_pickle(a.out / "old_close.pkl")
    pd.DataFrame(v).to_pickle(a.out / "old_money.pkl")
    print("snapshot:", len(c), "funds;", len(have) - len(set(have) & set(n.symbol)), "files without a matching fund name", flush=True)
    S = list(n.symbol)
    with cf.ThreadPoolExecutor(6) as pool:
        rows = [x for r in pool.map(bars, [S[i:i + 40] for i in range(0, len(S), 40)]) for x in r]
    d = pd.DataFrame(rows, columns="s t c m".split())
    d["t"] = pd.to_datetime(d.t)
    last, live = d.groupby("s").t.max(), set(n.symbol[n.status == "active"])
    old = [s for s, t in last.items() if s in live and t < pd.Timestamp("2025-12-01")]   # still trading today but no bars late in 2025: the bars belong to a dead company
    d = d[~d.s.isin(old)]
    print("dropped, ticker of a dead company now used by a new fund:", len(old), " ".join(old[:60]))
    for k, f in (("c", "new_close"), ("m", "new_money")):
        w = d.pivot_table(index="t", columns="s", values=k, aggfunc="last")
        if k == "c":                                              # a ticker used again after a pause of 20 days or more: only its last life is the fund
            day = pd.Series(np.arange(len(w)), w.index)
            alive = pd.DataFrame(True, w.index, w.columns)
            for s in w:
                q = day[w[s].notna()]
                g = np.flatnonzero(np.diff(q) > 20)
                if len(g):
                    alive.loc[alive.index < q.index[g[-1] + 1], s] = False
            print("tickers with a second life:", int((~alive).any().sum()))
        w.where(alive).to_pickle(a.out / f"{f}.pkl")
    print("Alpaca:", d.s.nunique(), "funds", d.t.min().date(), d.t.max().date(), "bars", len(d))
