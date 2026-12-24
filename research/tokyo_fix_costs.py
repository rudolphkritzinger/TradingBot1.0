"""How much cost can the Tokyo payday trade carry? Same trade as T1 in backtests/tokyo_fix_v1.py, so no new tries.

Plain English: the trade gains about 0.05% on average. This shows what is left at several spreads, and year by year how
paydays compare with ordinary nights.

Run:  python research/tokyo_fix_costs.py --data <folder with the monthly USDJPY parquet files>
"""
import argparse
import sys
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backtests"))
from pattern_lib import Minutes, pf, walk  # noqa: E402
from tokyo_fix_v1 import STOP, business_day, night, paydays  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--data", required=True, type=Path)
ap.add_argument("--out", type=Path, help="also write every night to this csv, for tokyo_fix_real_costs.py")
args = ap.parse_args()
m = Minutes(args.data)
pay, rows, d = paydays(2005, 2025), [], date(2005, 1, 4)
while d <= date(2025, 12, 30):
    if business_day(d) and (n := night(m, d, 9)) and night(m, d, 6):
        rows.append((str(d), d.year, d in pay, walk(m, n[0], n[1], 1, STOP)[0], m.o[n[0]]))
    d += timedelta(days=1)
t = pd.DataFrame(rows, columns=["date", "y", "pay", "r", "px"])
if args.out:
    t.rename(columns={"pay": "payday"}).to_csv(args.out, index=False)
for a, b in ((2005, 2017), (2018, 2021), (2022, 2025), (2024, 2025)):
    q = t[t.y.between(a, b) & t.pay]
    pips = 100 * q.px.mean()
    print(f"{a}-{b}: {len(q)} trades, average gain {q.r.mean() * 100:.4f}% = {q.r.mean() * pips:.1f} pips at {q.px.mean():.0f} yen")
    for c in (0, .006, .012, .018, .024, .036, .048):
        x = (q.r - c / 100) / STOP
        print(f"   cost {c:.3f}% ({c / 100 * pips:.1f} pips): PF {pf(x):.2f}, total {x.sum():+.1f}R")
g = t.groupby(["y", "pay"]).r.agg(["mean", "std", "size"]).unstack()
e = pd.DataFrame(dict(payday_pct=g["mean"][True] * 100, other_pct=g["mean"][False] * 100))
e["extra_pct"] = e.payday_pct - e.other_pct
print(e.round(3).to_string())
for a, b in ((2005, 2017), (2018, 2021), (2022, 2025), (2024, 2025)):
    q = t[t.y.between(a, b)]
    p, o = q[q.pay].r, q[~q.pay].r
    print(f"{a}-{b}: paydays beat other nights by {(p.mean() - o.mean()) * 100:.4f}%, t = {(p.mean() - o.mean()) / np.sqrt(p.var() / len(p) + o.var() / len(o)):.1f}")
