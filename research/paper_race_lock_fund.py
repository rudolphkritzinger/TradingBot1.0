"""The seventh runner of the paper race: the Nasdaq fund with the Bitcoin bot beside it (search round 51, part B). Same method for its lines as research/paper_race_lock.py.

Usage:  python research/paper_race_lock_fund.py        (data as in backtests/better_fund_round51.py; prices up to 2025 only)
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backtests"))
import better_fund_round51 as F  # noqa: E402

RUNS, BLOCK, YEAR = 20000, 20, 365
a = argparse.Namespace(long=Path("/tmp/long"), funds=Path("/tmp/funds"), data=Path("/tmp/s1"), minutes=Path("/tmp/chain/bs_m1.pkl"))
q = F.funds(a, "2025-12-31")[0].QQQ["2013":]
k = .5 * q[:"2018-03-21"].std() * 252 ** .5 / (F.early_bot(a, 1)["2013":].std() * YEAR ** .5)
bot = F.late_bot(a, 1)
fund = q.reindex(bot.index).fillna(0).to_numpy()
x = fund + k * bot.to_numpy()


def stretches(x, n, rng):
    s = (rng.integers(0, len(x), (RUNS, n // BLOCK + 1))[:, :, None] + np.arange(BLOCK)).reshape(RUNS, -1)[:, :n] % len(x)
    y = x[s]
    v = np.cumprod(1 + y, axis=1)
    return 100 * (v[:, -1] - 1), 100 * (1 - v / np.maximum(np.maximum.accumulate(v, axis=1), 1)).max(axis=1), s


def gain(y):                                                          # gain for the risk of each stretch
    return y.mean(axis=1) / y.std(axis=1) * YEAR ** .5


half, year = stretches(x, 182, np.random.default_rng(1)), stretches(x, YEAR, np.random.default_rng(2))
s = year[2]


def passes(share):
    """How often a year ends with a better gain for the risk than the fund alone, if the bot keeps this share of its old profit."""
    b = bot.to_numpy() - (1 - share) * bot.mean()
    return float(100 * (gain((fund + k * b)[s]) > gain(fund[s])).mean())


r = dict(members=["QQQ, whole account, never sold", "Bitcoin bot beside it"], bot_size=float(k), risk_per_trade_pct=float(.25 * k), beats="fund", out_at_six_months_below_pct=float(np.percentile(half[0], 5)), out_at_any_time_drop_pct=float(np.percentile(year[1], 95)),
         passes_pct=dict(as_good_as_backtest=passes(1), half_as_good=passes(.5), no_edge=passes(0)))
print(json.dumps(r, indent=1))
(ROOT / "results" / "2026-12-26_Paper_race_lock_fund.json").write_text(json.dumps(dict(locked="2026-12-26", scored_from="2027-01-01", size_from="2013 to March 2018, half of the fund's usual swing", runners={"Nasdaq fund + bot": r}), indent=1) + "\n")
