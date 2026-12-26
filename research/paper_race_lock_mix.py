"""The eighth runner of the paper race: the Nasdaq fund with the Bitcoin bot, the ETH bot, funding fees and the new-coins helper beside it (search round 53). Same method for its
lines as research/paper_race_lock_fund.py. Prices from July 2020 to 2025 only.

Usage:  python research/paper_race_lock_mix.py --perps /tmp/perps --long /tmp/long --data /tmp/s1 --coins /tmp/coins --exness /mnt/project-files
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backtests"))
import beside_round53 as B  # noqa: E402
import team_round3 as T3  # noqa: E402

RUNS, BLOCK, YEAR = 20000, 20, 365
ap = argparse.ArgumentParser()
for name in ("perps", "long", "data", "coins", "exness"):
    ap.add_argument(f"--{name}", type=Path, required=True)
a = ap.parse_args()
parts = []
for w, (folder, start, end) in B.SPANS.items():
    x = B.lines(a, w)
    cash = T3.close(T3.load(a.data / folder, "BIL"), x.index).pct_change().fillna(0)
    parts.append(x.assign(fund=x.fund + cash))                        # the race counts the fund with everything it pays, as for the seventh runner
x = pd.concat(parts)
ALL = ("bot", "eth", "carry", "helper")
less = (x.fund + x.bot * B.SIZE["bot"]).to_numpy()                    # the seventh runner
add = sum(x[n] * B.SIZE[n] for n in ALL[1:]).to_numpy()


def stretches(y, n, rng):
    s = (rng.integers(0, len(y), (RUNS, n // BLOCK + 1))[:, :, None] + np.arange(BLOCK)).reshape(RUNS, -1)[:, :n] % len(y)
    v = np.cumprod(1 + y[s], axis=1)
    return 100 * (v[:, -1] - 1), 100 * (1 - v / np.maximum(np.maximum.accumulate(v, axis=1), 1)).max(axis=1), s


gain = lambda y: y.mean(axis=1) / y.std(axis=1) * YEAR ** .5  # noqa: E731
half, year = stretches(less + add, 182, np.random.default_rng(1)), stretches(less + add, YEAR, np.random.default_rng(2))
s = year[2]
passes = lambda share: float(100 * (gain((less + add - (1 - share) * add.mean())[s]) > gain(less[s])).mean())  # noqa: E731
r = dict(members=["QQQ, whole account, never sold", "Bitcoin bot", "ETH bot", "Bitcoin and ETH funding fees", "new-coins helper"], sizes={n: float(B.SIZE[n]) for n in ALL}, loan_a_year=.01, beats="Nasdaq fund + bot",
         out_at_six_months_below_pct=float(np.percentile(half[0], 5)), out_at_any_time_drop_pct=float(np.percentile(year[1], 95)), passes_pct=dict(as_good_as_backtest=passes(1), half_as_good=passes(.5), no_edge=passes(0)))
print(json.dumps(r, indent=1))
(ROOT / "results" / "2026-12-26_Paper_race_lock_mix.json").write_text(json.dumps(dict(locked="2026-12-26", scored_from="2027-01-01", size_from="written in the plan of round 53 before its test", runners={"Nasdaq fund + four": r}), indent=1) + "\n")
