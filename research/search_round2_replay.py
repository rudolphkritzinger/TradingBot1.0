"""Second opinion on the version locked in search round 2: every practice trade worked out again in plain loops, from the raw prices.

Plain English: takes each trade the search listed, checks with separate code that the signal was really there at that hour (using only finished hours),
and works out the result again. It can't find new trades, it only checks the listed ones.   python research/search_round2_replay.py --data /tmp/s1
"""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

ap = argparse.ArgumentParser()
ap.add_argument("--data", type=Path, required=True)
data = ap.parse_args().data
W, HOLD, COST = 24, 12, .0015                                      # Bitcoin's move over 24 hours, hold 12 hours


def load(name):
    z = np.load(data / "practice" / f"{name}.npz")
    return pd.DataFrame({k: z[k] for k in "ohlc"}, index=pd.to_datetime(z["t"], unit="s"))


def zscore(c, end):
    """Move over the W bars that finished before position `end`, against the 720 windows that ended W bars earlier."""
    lc = np.log(c[end - W - 720 - W:end])
    moves = lc[W:] - lc[:-W]
    return moves[-1] / moves[-1 - W - 719:-W].std(ddof=1)


btc, coins, wrong_signal, wrong_result, n = load("BTC"), {}, 0, [], 0
for when, name, side, r in json.loads((data / "practice_trades_2.json").read_text())["I2"]:
    d = coins.setdefault(name, load(name))
    t = pd.Timestamp(when)
    i, b = d.index.get_loc(t), btc.index.get_loc(t)
    x, z = zscore(btc.c.to_numpy(), b), zscore(d.c.to_numpy(), i)
    n += 1
    wrong_signal += not (abs(x) > 2 and np.sign(x) == side and z * side < abs(x) / 2)
    days = d[d.index < t.normalize()]
    days = days[days.index >= t.normalize() - pd.Timedelta(days=30)].groupby(lambda q: q.date()).agg(dict(h="max", l="min", c="last")).tail(20)
    risk = 2 * ((days.h - days.l) / days.c).mean()
    entry, out = d.o.iloc[i], None
    stop = entry * (1 - side * risk)
    for j in range(i, i + HOLD):
        bar = d.iloc[j]
        if (bar.l <= stop) if side > 0 else (bar.h >= stop):
            out = stop if j == i or side * (bar.o - stop) > 0 else bar.o
            break
    out = d.o.iloc[i + HOLD] if out is None else out
    wrong_result.append(abs((side * (out / entry - 1) - COST) / risk - r))
e = np.array(wrong_result)
print(n, "trades;", wrong_signal, "without a signal;", int((e > .001).sum()), "with a different result; biggest difference", round(float(e.max()), 4), "R")

import sys                                                         # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backtests"))
import search_round2 as R                                          # noqa: E402
R.setup()
S, facts = R.S, {}
for years, part, a, b in (("2018 to 2022", "practice", S.START["I"], S.CUT), ("2023 to 2025, opened once by the check", "sealed", S.CUT, S.END)):
    if part == "sealed" and not S.CHECKED.exists():
        continue
    g, c = S.make("I", S.GRID["I"][2], data / part, a, b).run()[1:3]
    facts[years] = dict(trades=len(g), pf=round(S.pf(g - c), 2), pf_without_costs=round(S.pf(g), 2), average_move_pct=round(float(np.mean(g * COST / c)) * 100, 2), cost_pct=COST * 100)
(S.RESULTS / "2026-12-25_Search_Round2_costs.json").write_text(json.dumps(facts, indent=1) + "\n")
print(facts)
