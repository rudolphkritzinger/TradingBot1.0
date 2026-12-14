"""Diagnostics for the 5 failed US500 intraday tests (no new rules are tested here).

Plain English: for every one of the 120 settings already tried, re-run it with zero costs to see
whether the idea had any edge before spread and slippage, and how much of each trade the costs
eat. Also measures whether US500 30-minute moves tend to continue or reverse in 2024-25.
Build period only (Dec 2023 to Dec 2025); 2026 is never loaded.

Usage: python research/why_ideas_fail.py data/US500m_M1_202312140000_202612141141.csv
"""
import itertools
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backtests"))
from results_format import compute_stats  # noqa: E402
import us500_orb_backtest as orb  # noqa: E402
import us500_gap_fade_backtest as gf  # noqa: E402
import us500_last_half_hour_backtest as lh  # noqa: E402
import us500_drive_pullback_backtest as dp  # noqa: E402
import us500_overnight_range_backtest as on  # noqa: E402


def rows(name, combos, fn):
    out = []
    for c in combos:
        net = fn(c, 1.0)
        gross = fn(c, 0.0)
        cost_r = float(np.mean(gross) - np.mean(net)) if net and gross else 0.0  # trade sets can differ slightly
        out.append((name, c, compute_stats(net), compute_stats(gross), cost_r))
    return out


def main(csv):
    dates, wds, bars = orb.load_days(csv)
    end = next(i for i, d in enumerate(dates) if d >= orb.OOS_START)
    bars = bars[:end]
    res = []
    # ORB
    combos = [dict(box=b, target=t, stop_frac=s) for b, t, s in itertools.product(*orb.GRID.values())]
    res += rows("ORB", combos, lambda c, m: [t[3] for t in orb.run(dates, wds, bars, dict(orb.PLAN, **c, cost_mult=m), end)[0]])
    # gap fade
    gi = gf.day_info(dates, bars, end)
    combos = [dict(zip(gf.GRID, v)) for v in itertools.product(*gf.GRID.values())]
    res += rows("Gap fade", combos, lambda c, m: [t[3] for t in gf.run(bars, gi, dict(gf.PLAN, **c, cost_mult=m), end)])
    # last half hour
    li = lh.signals(dates, bars, end)
    meds = {k: lh.medians(li, k, end) for k in ("pc10", "op10", "r12")}
    combos = [dict(zip(lh.GRID, v)) for v in itertools.product(*lh.GRID.values())]
    res += rows("Last half hour", combos, lambda c, m: [t[3] for t in lh.run(bars, li, meds, dict(lh.PLAN, **c, cost_mult=m), end)])
    # drive pullback
    di = dp.day_info(bars, end)
    combos = [dict(zip(dp.GRID, v)) for v in itertools.product(*dp.GRID.values())]
    res += rows("Drive pullback", combos, lambda c, m: [t[3] for t in dp.run(bars, di, dict(dp.PLAN, **c, cost_mult=m), end)])
    # overnight range
    oi = on.day_info(bars, on.overnight_levels(csv, dates, end), end)
    combos = [dict(zip(on.GRID, v)) for v in itertools.product(*on.GRID.values())]
    res += rows("Overnight range", combos, lambda c, m: [t[3] for t in on.run(bars, oi, dict(on.PLAN, **c, cost_mult=m), end)])

    print("test             settings  gross PF>1  gross PF>=1.2  net PF>1  median gross PF  median net PF  median cost/trade (R)")
    for name in dict.fromkeys(r[0] for r in res):
        rr = [r for r in res if r[0] == name]
        g = np.array([r[3]["pf"] for r in rr]); n = np.array([r[2]["pf"] for r in rr]); cst = np.array([r[4] for r in rr])
        print(f"{name:16s} {len(rr):8d} {int((g > 1).sum()):11d} {int((g >= 1.2).sum()):14d} {int((n > 1).sum()):9d} "
              f"{np.median(g):16.2f} {np.median(n):14.2f} {np.median(cst):21.3f}")
    g = np.array([r[3]["pf"] for r in res]); n = np.array([r[2]["pf"] for r in res])
    print(f"ALL              {len(res):8d} {int((g > 1).sum()):11d} {int((g >= 1.2).sum()):14d} {int((n > 1).sum()):9d} "
          f"{np.median(g):16.2f} {np.median(n):14.2f} {np.median([r[4] for r in res]):21.3f}")
    print("median avg gross R per trade:", round(float(np.median([r[3]['avg_r'] for r in res])), 3))

    # do 30-min moves continue or reverse? (variance ratio: >1 continue, <1 reverse)
    px = bars[:, :, 0].astype(float) / 100
    for step in (5, 15, 30, 60):
        r1 = np.diff(px[:, ::1], axis=1).ravel()
        rk = np.diff(px[:, ::step], axis=1).ravel()
        vr = rk.var() / (step * r1.var())
        print(f"variance ratio {step:2d}-min vs 1-min (9:30-16:00, 2024-25): {vr:.2f}")
    # 30-min move vs next 30-min move, all half hours
    h = px[:, ::30]
    a, b = np.diff(h, axis=1)[:, :-1].ravel(), np.diff(h, axis=1)[:, 1:].ravel()
    print(f"same direction next 30 min: {np.mean(np.sign(a) == np.sign(b)) * 100:.1f}%  corr {np.corrcoef(a, b)[0, 1]:.3f}")
    print(f"median |30-min move| points: {np.median(np.abs(np.diff(h, axis=1))):.2f}; cost per round trip 0.80")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "data/US500m_M1_202312140000_202612141141.csv")
