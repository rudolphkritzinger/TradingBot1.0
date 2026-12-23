"""After-the-fact look, NOT part of the v3 plan: how does the best-scoring repaired version do on the eight fresh coins?

Plain English: the plan's pick turned out to be the current rules, so the high scorers never got tested on new coins.
This shows how they would have done. It can't turn the test into a pass.
Usage: python research/trend_v3_fresh_coins_look.py --coins /tmp/coins
"""
import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backtests"))
import coins_trend_v1 as X  # noqa: E402
import eth_trend_v2 as E  # noqa: E402
import niche_lib as L  # noqa: E402
import trend_repairs_v3 as V  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--coins", required=True)
a = ap.parse_args()
L.BTC_SWAP_MODE = "real_pct"
BEST = ("close", "none", "no")          # highest neighbour score among the new versions
allt = {V.CUR: [], BEST: []}
better = 0
for c in V.FRESH:
    V.MK[c] = E.Market(X.load_coin(a.coins, c))
    pf = {}
    for v in allt:
        ts = V.run(c, v)
        allt[v] += ts
        pf[v] = E.pf(ts)
        print(f"{c:<5} {V.label(v):<42} n={len(ts):>4} PF={pf[v]:.2f} R={sum(t['r'] for t in ts):+.1f}")
    better += pf[BEST] > pf[V.CUR]
print("better on", better, "of 8")
for v, ts in allt.items():
    ts = sorted(ts, key=lambda t: t["t"])
    by = {y: round(float(sum(t["r"] for t in ts if t["date"][:4] == str(y))) / 8, 1) for y in V.YEARS}
    r = np.sort([t["r"] for t in ts])[::-1]
    print(f"ALL   {V.label(v):<42} n={len(ts)} PF={L.pf_of(r):.2f} at 1/8 risk {r.sum() / 8:+.1f}R, by year {by}")
rp = V.random_longs(BEST, {c: sum(t["coin"] == c for t in allt[BEST]) for c in V.FRESH})
print(f"random long entries, same exits: middle PF {np.median(rp):.2f}, beats {(E.pf(allt[BEST]) > rp).mean() * 100:.1f}%")
