"""How much does the demo pass bar (step 9, Part B) prove, and how strong is the evidence for the Bitcoin bot?

Uses only the 427 saved backtest trades of the demo bot's frozen setting. No prices, no new settings, so no new tries.
"No edge" shrinks the winning trades until the average trade is zero, the same way as research/race_odds.py.
Writes results/2026-12-26_Review_demo_gate.json.  Run: python research/review_demo_gate.py
"""
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / "results/runs/2026-12-15_BTC_TRENDH4_v1b.json"
OUT = ROOT / "results/2026-12-26_Review_demo_gate.json"
DRAWS, SEED = 40000, 2


def pf(a):
    return float(a[a > 0].sum() / -a[a < 0].sum())


def shrink(r, mean):
    """Scale the winners so the average trade equals `mean` (losers stay as they are)."""
    win = r > 0
    a = r.copy()
    a[win] *= (mean * len(r) - r[~win].sum()) / r[win].sum()
    return a


def paths(a, n, rng):
    c = rng.choice(a, (DRAWS, n)).cumsum(1)
    peak = np.maximum.accumulate(np.maximum(c, 0), 1)
    return c, peak - c


def main():
    run = json.loads(RUN.read_text())
    trades = next(v for v in run["variations"] if v["id"] == "n20_k4_sma200")["trades"]
    r = np.array([t[3] for t in trades])
    year = np.array([int(t[0][:4]) for t in trades])
    side = np.array([t[1] for t in trades])
    rng = np.random.default_rng(SEED)
    unseen = year >= 2021

    def describe(mask):
        a = r[mask]
        boot = rng.choice(a, (DRAWS, len(a))).mean(1)
        top = np.sort(a)[::-1]
        return {"trades": len(a), "total_r": round(float(a.sum()), 1), "pf": round(pf(a), 2),
                "avg_r": round(float(a.mean()), 3), "t_stat": round(float(a.mean() / a.std(ddof=1) * len(a) ** 0.5), 2),
                "avg_r_95pct_range": [round(float(x), 2) for x in np.percentile(boot, [2.5, 97.5])],
                "best_10_trades_r": round(float(top[:10].sum()), 1), "pf_without_best_10": round(pf(top[10:]), 2)}

    every = np.ones(len(r), bool)
    evidence = {k: describe(m) for k, m in {
        "all": every, "2018_2020": ~unseen, "2021_2025": unseen, "buys": side == 1, "sells": side == -1,
        "buys_2021_2025": (side == 1) & unseen, "sells_2021_2025": (side == -1) & unseen}.items()}

    # the 60-trade lines use the same percentiles as the approved 30-trade lines
    c, dd = paths(r, 60, rng)
    line60 = {"total_r": float(np.percentile(c[:, -1], 25)), "drop_r": float(np.percentile(dd.max(1), 75))}
    gate = {}
    for name, mean in {"backtest": r.mean(), "years_2021_2025": 0.247, "like_2026": 0.132, "no_edge": 0.0, "loses_0.05R": -0.05}.items():
        c, dd = paths(shrink(r, mean), 60, rng)
        t30, d30 = c[:, 29], dd[:, :30].max(1)
        green = (t30 >= -0.2) & (d30 <= 9.6)
        red = (t30 < -10.0) | (d30 > 14.4)
        later = ~green & ~red & (c[:, -1] >= line60["total_r"]) & (dd.max(1) <= line60["drop_r"])
        gate[name] = {"avg_r": round(float(mean), 3), "green_pct": round(100 * green.mean()), "amber_pct": round(100 * (~green & ~red).mean()),
                      "red_pct": round(100 * red.mean()), "green_at_30_or_60_pct": round(100 * (green | later).mean())}

    sd = r.std(ddof=1)
    need = {str(m): int(round(((1.645 + 0.842) * sd / m) ** 2)) for m in (0.35, 0.247, 0.132)}
    OUT.write_text(json.dumps({"source": str(RUN.relative_to(ROOT)), "draws": DRAWS, "seed": SEED, "evidence": evidence, "demo_gate": gate,
                               "line_60": line60, "trades_needed_80pct_power_5pct_one_sided": need}, indent=1) + "\n")
    print(OUT.read_text())


if __name__ == "__main__":
    main()
