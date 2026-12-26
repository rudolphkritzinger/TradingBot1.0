"""Numbers behind the plan for a bot with all of team C's players: growth at three worst drops, a harsh case and the sizes needed.

Plain English: describes July 2020 to 2025, years already seen. Not a test: nothing is picked here and 2026 prices are not read.
The harsh case puts four setbacks together: double trading costs, index dips as weak as on 2000 to 2018, funding fees as low as in
2026 (2.7% a year for Bitcoin, https://axeladlerjr.com/bitcoin-cash-and-carry-strategy/) and index dips never larger than half the account.

Usage:  python research/team_c_plan_sizes.py --out /tmp/replay      (prices from: paper_race_run.py --out /tmp/replay --until 2025-12 --fetch)
"""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

import paper_race_run as P                                            # also puts backtests/ on the path
import team_round13 as R
import team_round4 as U
import team_round5 as V

ROOT = Path(__file__).resolve().parents[1]
ap = argparse.ArgumentParser()
ap.add_argument("--out", type=Path, required=True)
a = ap.parse_args()
R.helper = lambda a, stop, times=1: pd.Series(dtype=float)          # team C has no helper
MIXES = {"all five": ["bot", "eth", "carry", "altfees", "dips"], "four, without other coins' fees": ["bot", "eth", "carry", "dips"],
         "three, Bitcoin + ETH + their fees": ["bot", "eth", "carry"], "Bitcoin + ETH only": ["bot", "eth"]}
LOW_FEES, SMALL_DIPS = .027, .5                                       # a year; share of the account
D = json.loads((ROOT / "results/2026-12-26_IndexDips_v2.json").read_text())
WEAK = D["A as raced"]["stats"]["avg_r"] / D["report_5m_2016_2025"]["A as raced"]["from_july_2018"]["avg_r"]
SIZE = P.LOCK["runners"]["team C"]["size"]
pool4 = V.U_POOL


def harsh(*args):
    days, r, on, ent = pool4(*args)
    d = pd.to_datetime(r.index, unit="D")
    seen, r = (d >= "2020-07-01") & (d < "2026-01-01"), r.copy()
    x = seen & (r.dips != 0)
    r.loc[x, "dips"] -= (1 - WEAK) * r.dips[x].mean()
    for k in ("carry", "altfees"):
        x = seen & (on[k].fillna(0) > 0)
        r.loc[x, k] -= r[k][x].mean() - LOW_FEES / 365
    return days, r, on, ent


def look(times, pool, cap):
    V.U_POOL = pool
    b = P.book(a.out, "2020-07-01", "2025-12", times)
    iv, have, on, r, cost, kind, caps = b.arr
    caps = caps.copy()
    caps[2] = cap
    rows, out = {}, np.empty(len(b.rows))
    for name, m in MIXES.items():
        idx, arr = b.idx(m), (iv, have, on, r, cost, kind, caps)
        q = {}
        for drop in (.10, .20, .30):
            g, dd = V.fit(idx, arr, b.rows, drop, out)
            q[f"growth_at_{int(100 * drop)}_drop"], q[f"drop_at_{int(100 * drop)}"] = round(g, 1), round(dd, 1)
            if drop == .20:
                y = pd.Series(np.r_[1, out], [b.dates[0] - pd.Timedelta(days=1), *b.dates[:len(out)]])
                q["years"] = {str(t): round(100 * v, 1) for t, v in y.groupby(y.index.year).last().pct_change().dropna().items()}
        rows[name] = q
    return rows


found = {"as on the years seen": look(1, pool4, 2.0), "same, index dips at most half the account": look(1, pool4, SMALL_DIPS), "harsh case": look(2, harsh, SMALL_DIPS)}
for k, v in found.items():
    for n, q in v.items():
        print(f"{k:42s} {n:36s}", q)
(ROOT / "results/2026-12-26_TeamC_plan_sizes.json").write_text(json.dumps(found, indent=1) + "\n")
