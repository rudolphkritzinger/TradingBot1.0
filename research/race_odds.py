"""How well can one sealed year, or a shadow race of N trades, tell a real edge from luck?

Draws trades at random from the frozen Bitcoin rules' backtest trades (results/runs/2026-12-15_BTC_TRENDH4_v1b.json),
as they were (real edge), with every winner shrunk so the average is halved (weak edge), and shrunk to break-even (no edge).
No price data, no new settings, so no new tries. Writes results/2026-12-25_Shadow_Race_odds.json.

Run: python research/race_odds.py
"""
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / "results/runs/2026-12-15_BTC_TRENDH4_v1b.json"
OUT = ROOT / "results/2026-12-25_Shadow_Race_odds.json"
SETTING, DRAWS, SEED = "n20_k4_sma200", 20000, 20261225
COUNTS, BARS = (30, 62, 100, 150), (1.0, 1.1, 1.2, 1.3)


def shrink(r, average):
    """Scale the winners down until the average trade is `average` R."""
    win = r > 0
    return np.where(win, r * (average * len(r) - r[~win].sum()) / r[win].sum(), r)


def main():
    run = json.loads(RUN.read_text())
    var = next(v for v in run["variations"] if v["id"] == SETTING)
    r = np.array([t[3] for t in var["trades"]], dtype=float)
    edges = {"real": r, "weak": shrink(r, r.mean() / 2), "none": shrink(r, 0.0)}
    rng = np.random.default_rng(SEED)
    out = {"source": str(RUN.relative_to(ROOT)), "setting": SETTING, "draws": DRAWS, "seed": SEED,
           "average_r": {k: round(float(v.mean()), 3) for k, v in edges.items()},
           "pf": {k: round(float(v[v > 0].sum() / -v[v < 0].sum()), 2) for k, v in edges.items()}, "pass_pct": {}}
    for n in COUNTS:
        for name, x in edges.items():
            d = rng.choice(x, (DRAWS, n))
            pf = np.where(d > 0, d, 0).sum(1) / np.maximum(-np.where(d < 0, d, 0).sum(1), 1e-9)
            out["pass_pct"].setdefault(str(n), {})[name] = {f"pf>={b}": round(100 * float((pf >= b).mean()), 1) for b in BARS}
    lucky = out["pass_pct"]["100"]["none"]["pf>=1.2"] / 100
    out["at_least_one_lucky_pct_100_trades_pf1.2"] = {str(k): round(100 * (1 - (1 - lucky) ** k), 1) for k in (1, 3, 5, 10)}
    OUT.write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
