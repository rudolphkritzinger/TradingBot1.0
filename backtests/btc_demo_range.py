"""Normal range of 30-trade results for the BTC trend bot (step 9 demo pass bar, Part B).

Reads the frozen setting's in-sample trades from results/runs/2026-12-15_BTC_TRENDH4_v1b.json,
draws 30 trades at random (with replacement) 20,000 times, and reports the spread of total R
and worst drop. Also reports rolling 30-trade windows in the real order, for comparison.
No new strategy test: no price data, no new settings. Writes results/2026-12-20_BTC_TrendH4_demo_range.md.

Run: python backtests/btc_demo_range.py            (30 trades)
     python backtests/btc_demo_range.py --trades 60 (amber re-check)
"""
import argparse
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / "results/runs/2026-12-15_BTC_TRENDH4_v1b.json"
SETTING, DRAWS, SEED = "n20_k4_sma200", 20000, 1


def worst_drop(x):
    c = np.concatenate([[0.0], np.cumsum(x)])
    return float(np.max(np.maximum.accumulate(c) - c))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--trades", type=int, default=30, help="demo trades to judge (30 at first, 60 on an amber re-check)")
    N = ap.parse_args().trades
    OUT = ROOT / ("results/2026-12-20_BTC_TrendH4_demo_range.md" if N == 30 else f"results/BTC_TrendH4_demo_range_{N}.md")
    run = json.loads(RUN.read_text())
    var = next(v for v in run["variations"] if v["id"] == SETTING)
    r = np.array([t[3] for t in var["trades"]], dtype=float)
    rng = np.random.default_rng(SEED)
    draws = [rng.choice(r, N) for _ in range(DRAWS)]
    tot = np.array([d.sum() for d in draws])
    dd = np.array([worst_drop(d) for d in draws])
    roll = [r[i:i + N] for i in range(len(r) - N + 1)]
    rtot = np.array([w.sum() for w in roll])
    rdd = np.array([worst_drop(w) for w in roll])
    p = lambda a, q: round(float(np.percentile(a, q)), 1)
    lines = [
        f"# BTC trend H4: normal range of {N} demo trades (step 9 pass bar, Part B)",
        "",
        f"Source trades: `{RUN.relative_to(ROOT)}`, setting `{SETTING}`, {len(r)} trades, Feb 2018 to Dec 2025, "
        f"real swap. Script: `backtests/btc_demo_range.py` (seed {SEED}, {DRAWS} random draws of {N} trades).",
        "",
        f"| {N}-trade result | Worst 5% | Worst 10% | Worst 25% | Middle (median) |",
        "|---|---|---|---|---|",
        f"| Total R, random draws | {p(tot,5)} | {p(tot,10)} | {p(tot,25)} | {p(tot,50)} |",
        f"| Worst drop R, random draws | {p(dd,95)} | {p(dd,90)} | {p(dd,75)} | {p(dd,50)} |",
        f"| Total R, real order (rolling) | {p(rtot,5)} | {p(rtot,10)} | {p(rtot,25)} | {p(rtot,50)} |",
        f"| Worst drop R, real order (rolling) | {p(rdd,95)} | {p(rdd,90)} | {p(rdd,75)} | {p(rdd,50)} |",
        "",
        f"Share of {N}-trade stretches that lost money: {100*(tot<0).mean():.0f}% (random draws), "
        f"{100*(rtot<0).mean():.0f}% (real order).",
        "",
        "The bar uses the random draws: they are wider (harsher on the bot's luck) than the real order, where "
        "winning trades bunch up in trends.",
    ]
    OUT.write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
