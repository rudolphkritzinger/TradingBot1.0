"""Why the refined fee gap missed its check on 2023 to 2025: fees, prices, costs and interest, year by year. Changes nothing in the verdict.

Usage:  python research/fee_gap_v2_details.py --twins ... --perps ... --long ... --data ... --coins ...   (folders as in backtests/twin_round22b.py)
"""
import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backtests"))
import twin_round22b as B  # noqa: E402

ap = argparse.ArgumentParser()
for k in ("twins", "perps", "long", "data", "coins"):
    ap.add_argument(f"--{k}", type=Path, required=True)
S = B.Gap(ap.parse_args(), B.C.NEW)
names, gap, held = S.wanted(.20)
r = S.cm[names].pct_change(fill_method=None) - S.um[names].pct_change(fill_method=None)
parts = dict(fees=(held * gap.fillna(0)).sum(axis=1), prices=(held * r.fillna(0)).sum(axis=1), costs=-held.diff().abs().sum(axis=1) * (2 * B.T.PERP + B.DEPOSIT), interest=-held.abs().sum(axis=1) * S.cash)
for k, v in parts.items():
    print(k, "% a year of the money on one side:", (100 * v.groupby(v.index.year).sum()).round(1).loc[2020:].to_dict())
x = sum(parts.values())
print("same total as the test:", bool(np.allclose(x.iloc[S.lo:], S.line("feegap", (.20,))[0], atol=1e-12)))
print("largest losing days since 2023:", (100 * x["2023":].nsmallest(5)).round(2).to_dict())
d = x["2023":].idxmin()
print("coins on that day:", (100 * (held * (r.fillna(0) + gap.fillna(0))).loc[d]).round(2).nsmallest(3).to_dict())
print("starts a year:", ((held != 0) & (held.shift() == 0)).sum(axis=1).groupby(held.index.year).sum().loc[2020:].to_dict())
