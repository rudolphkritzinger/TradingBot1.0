"""Why did Tokyo v2 score lower than v1 on the same years? A look after the fact, not part of the plan and not tries.

Lines up each payday of 2022-2025 on Oanda minutes and on Exness ticks, and splits the result by weekend and by version.
Run:  python research/tokyo_v2_reconcile.py --oanda <folder> --exness <folder>
"""
import argparse
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backtests"))
from pattern_lib import pf  # noqa: E402
from tokyo_fix_v2 import SLIP, VERSIONS, month_exness, nights_oanda, paydays  # noqa: E402

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--oanda", required=True, type=Path)
    ap.add_argument("--exness", required=True, type=Path)
    a = ap.parse_args()
    with Pool(4) as p:
        e = pd.DataFrame([r for x in p.map(month_exness, sorted(a.exness.glob("Exness_USDJPYm_202[2-5]_*.zip")), chunksize=1) for r in x]).set_index("d")
    o = nights_oanda(a.oanda, 2022, 2025).set_index("d")
    pay = paydays(2022, 2025)
    j = o.join(e, lsuffix="_o", rsuffix="_e", how="inner")
    j = j[[d in pay for d in j.index]]
    k = "long0.01"
    print(f"{len(j)} paydays on both, correlation {j[k + '_o'].corr(j[k + '_e']):.4f}, average gap Oanda minus Exness {(j[k + '_o'] - j[k + '_e']).mean() * 100:.4f}%")
    print("largest gaps:", (j[k + "_o"] - j[k + "_e"]).abs().nlargest(4).mul(100).round(3).to_dict())
    print("closed marks agree:", (j.closed_o == j.closed_e).mean())
    for name, q in (("not after a weekend", j[~j.closed_e]), ("after a weekend", j[j.closed_e])):
        print(f"{name}: {len(q)}, average gain Exness after spread {q[k + '_e'].mean() * 100:.4f}%, Oanda before costs {q[k + '_o'].mean() * 100:.4f}%")
    p = e[[d in pay for d in e.index]]
    for v, (label, skip, stop) in VERSIONS.items():
        q = p[~p.closed] if skip else p
        r = (q[f"long{stop}"] - SLIP) / stop
        print(f"{v} on Exness 2022-2025 (information): n {len(r)}, PF {pf(r):.2f}, total {r.sum():+.1f}R, no slippage PF {pf(q[f'long{stop}'] / stop):.2f}, "
              f"years {r.groupby([d.year for d in r.index]).sum().round(1).to_dict()}, stops {(q[f'why{stop}'] == 'stop').sum()}")
    nights = e[~e.closed & ~pd.Series([d in pay for d in e.index], index=e.index)]
    x, y = p[~p.closed]["long0.01"], nights["long0.01"]
    print(f"R4 paydays {x.mean() * 100:.4f}% against ordinary nights {y.mean() * 100:.4f}%, t = {(x.mean() - y.mean()) / np.sqrt(x.var() / len(x) + y.var() / len(y)):.1f}")
