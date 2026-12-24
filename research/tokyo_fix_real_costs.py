"""The 280 payday trades of 2022-2025 again, with the Exness spread measured on each night. Same trades, so no new tries.

Run:  python research/tokyo_fix_real_costs.py --spreads <spreads.csv from exness_spread.py>
"""
import argparse
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backtests"))
from pattern_lib import pf  # noqa: E402

COST, STOP = 0.00012, 0.005
ap = argparse.ArgumentParser()
ap.add_argument("--spreads", required=True, type=Path)
ap.add_argument("--trades", required=True, type=Path, help="csv with date and gross return of T1, written by tokyo_fix_costs.py --out")
a = ap.parse_args()
s = pd.read_csv(a.spreads)
s = s[s.symbol == "USDJPYm"].set_index("date").round_trip_pct / 100
t = pd.read_csv(a.trades)
t = t[t.payday & t.date.between("2022-01-01", "2025-12-31")].set_index("date")
t["cost"] = s.reindex(t.index)
print(f"{len(t)} trades, spread found for {t.cost.notna().sum()}, average cost {t.cost.mean() * 100:.4f}%, median {t.cost.median() * 100:.4f}%")
t = t.dropna()
for name, c in (("assumed 0.012%", COST), ("measured", t.cost), ("measured + 0.005% slippage a side", t.cost + 0.0001), ("measured, doubled", 2 * t.cost)):
    r = (t.r - c) / STOP
    y = r.groupby(t.index.str[:4]).sum().round(1).to_dict()
    print(f"{name:34s} PF {pf(r):.2f}  total {r.sum():+.1f}R  years {y}")
