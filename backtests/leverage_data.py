"""Daily prices of US funds with built-in leverage, in up and down pairs, for search round 37. Nothing from 2026 is kept.

Plain English: a 3x fund moves three times as much as its index, every day anew. Most come in pairs: one for up, one for down. This makes a table of the pairs and their prices.
Older prices (to November 2017) come from a Kaggle file that only holds funds still trading in 2017, newer ones (2016 on) from Alpaca, closed funds included.

Usage:  python backtests/leverage_data.py --zip /tmp/long/funds.zip --out /tmp/lev
"""
import argparse
import concurrent.futures as cf
import zipfile
from pathlib import Path

import pandas as pd

import closed_data as D

PAIRS = """SSO SDS 2|UPRO SPXU 3|SPXL SPXS 3|QLD QID 2|TQQQ SQQQ 3|DDM DXD 2|UDOW SDOW 3|UWM TWM 2|TNA TZA 3|URTY SRTY 3|MVV MZZ 2|UMDD SMDD 3|MIDU MIDZ 3|SAA SDD 2|UYG SKF 2|FAS FAZ 3|FINU FINZ 3|URE SRS 2|DRN DRV 3
DIG DUG 2|ERX ERY 0|GUSH DRIP 0|UYM SMN 2|UXI SIJ 2|UPW SDP 2|RXL RXD 2|UCC SCC 2|UGE SZK 2|ROM REW 2|TECL TECS 3|USD SSG 2|SOXL SOXS 3|BIB BIS 2|LABU LABD 3|NUGT DUST 0|JNUG JDST 0|AGQ ZSL 2|UGL GLL 2|UGLD DGLD 3|USLV DSLV 3
UCO SCO 2|UWTI DWTI 3|UWT DWT 3|BOIL KOLD 2|UGAZ DGAZ 3|UBT TBT 2|TMF TMV 3|UST PST 2|TYD TYO 3|ULE EUO 2|YCL YCS 2|XPP FXP 2|YINN YANG 3|EDC EDZ 3|EET EEV 2|UBR BZQ 2|EFO EFU 2|EZJ EWV 2|DZK DPK 3|RUSL RUSS 0|UPV EPV 2|GASL GASX 3
HIBL HIBS 3|WEBL WEBS 3|DPST WDRW 3|FNGU FNGD 3|BULZ BERZ 3|NRGU NRGD 3|OILU OILD 3|GDXU GDXD 3|BNKU BNKD 3""".replace("\n", "|")
MARKET = ["SPY", "BIL"]

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    for k in ("zip", "out"):
        ap.add_argument(f"--{k}", required=True, type=Path)
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    pairs = [p.split()[:2] for p in PAIRS.split("|")]
    names = [s for p in pairs for s in p] + MARKET
    z = zipfile.ZipFile(a.zip)
    old = {s: t for s in names if (t := D.old_table(z, s)) is not None}
    new = {}
    with cf.ThreadPoolExecutor(6) as pool:
        for d in pool.map(D.new_table, [names[k:k + 15] for k in range(0, len(names), 15)]):
            new.update(d)
    day = lambda b: pd.to_datetime([x["t"][:10] for x in b])  # noqa: E731
    out = dict(old_close={s: t.Close for s, t in old.items()}, old_money={s: t.Close * t.Volume for s, t in old.items()},
               new_close={s: pd.Series([x["c"] for x in b], day(b)) for s, b in new.items()}, new_money={s: pd.Series([x["c"] * x["v"] for x in b], day(b)) for s, b in new.items()})
    for k, v in out.items():
        pd.DataFrame(v).sort_index()[:"2025"].to_pickle(a.out / f"{k}.pkl")
    pd.DataFrame(pairs, columns=["up", "down"]).to_csv(a.out / "pairs.csv", index=False)
    print(len(pairs), "pairs;", len(old) - 2, "funds with old prices,", len(new) - 2, "with new prices")
