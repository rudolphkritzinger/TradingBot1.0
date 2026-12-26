"""The locked entries of the paper race: members, fixed size, and what a normal and an unlucky stretch look like. Uses prices up to 2025 only.

Usage:  python research/paper_race_lock.py --perps /tmp/perps --long /tmp/long --data /tmp/s1 --coins /tmp/coins --exness /mnt/project-files
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backtests"))
import team_round13 as R  # noqa: E402
import team_round4 as U  # noqa: E402

RUNNERS = {"helper alone": ("helper",), "first team + helper": R.TEAMS["1 first team"] + ("helper",), "team B + helper": R.TEAMS["3 team B"] + ("helper",), "no coin bot": R.TEAMS["8 no bot, more players"] + ("helper",)}
ADDED = {"team A": R.TEAMS["2 team A"], "team C": R.TEAMS["4 team C"]}      # entered on 26 December 2026, still before the race began; round 13 showed that the helper does not help them
RUNS, BLOCK, YEAR = 20000, 20, 365

ap = argparse.ArgumentParser()
for k in ("perps", "long", "data", "coins", "exness"):
    ap.add_argument(f"--{k}", type=Path, required=True)
ap.add_argument("--added", action="store_true", help="only the two runners entered on 26 December; the first lock file is never rewritten")
a = ap.parse_args()
B = {w: R.books(a, w)["main"] for w in R.SPANS}


def daily(b, t, k):
    out = np.empty(len(b.rows))
    U.run(k, b.idx(t), *b.arr, b.rows, out)
    return out / np.r_[1, out[:-1]] - 1


def size(b, t):
    lo, hi, out = 0.0, 1e4, np.empty(len(b.rows))
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if U.run(mid, b.idx(t), *b.arr, b.rows, out) < .20 else (lo, mid)
    return lo


def stretches(x, n, rng):
    s = (rng.integers(0, len(x), (RUNS, n // BLOCK + 1))[:, :, None] + np.arange(BLOCK)).reshape(RUNS, -1)[:, :n] % len(x)
    y = x[s]
    v = np.cumprod(1 + y, axis=1)
    return 100 * (v[:, -1] - 1), 100 * (1 - v / np.maximum(np.maximum.accumulate(v, axis=1), 1)).max(axis=1), y.mean(axis=1) / y.std(axis=1) * YEAR ** .5


lock = {}
for name, t in (ADDED if a.added else RUNNERS).items():
    k = size(B["old"], t)
    x = np.concatenate([daily(B[w], t, k) for w in R.SPANS])
    pay = float(x.mean() / x.std() * YEAR ** .5)
    rng = np.random.default_rng(1)
    half, year = stretches(x, 182, rng), stretches(x, YEAR, rng)
    none = stretches(x - x.mean(), YEAR, rng)
    weak = stretches(x - x.mean() / 2, YEAR, rng)
    line = pay / 2
    lock[name] = dict(members=list(t), size=k, risk_pay_backtest=pay, out_at_six_months_below_pct=float(np.percentile(half[0], 5)), out_at_any_time_drop_pct=float(np.percentile(year[1], 95)), pass_risk_pay_after_a_year=line,
                      passes_pct=dict(as_good_as_backtest=float(100 * (year[2] >= line).mean()), half_as_good=float(100 * (weak[2] >= line).mean()), no_edge=float(100 * (none[2] >= line).mean())))
    print(name, json.dumps(lock[name], default=float))
day = "2026-12-26" if a.added else "2026-12-25"
(ROOT / "results" / f"{day}_Paper_race_lock{'_added' if a.added else ''}.json").write_text(json.dumps(dict(locked=day, scored_from="2027-01-01", size_from="July 2020 to 2022, 20% worst drop", runners=lock), indent=1) + "\n")
