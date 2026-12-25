"""How each member of round 7's checked teams did alone on old prices and in the check years. Information only; run after the check.

Only members of a checked team are shown: for them 2023 to 2025 is already open. The others stay closed.
Usage: python research/team_round7_details.py --data /tmp/s1 --coins /tmp/coins --exness /mnt/project-files
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backtests"))
import team_round3 as T  # noqa: E402
import team_round5 as V  # noqa: E402
import team_round7 as S  # noqa: E402

ap = argparse.ArgumentParser()
for name in ("data", "coins", "exness"):
    ap.add_argument(f"--{name}", type=Path, required=True)
a = ap.parse_args()
teams = [tuple(x["team"]) for x in json.loads(S.CHECKED.read_text())["rows"]]
old = V.books(a, a.data / "practice", T.START, T.CUT)["main"]
new = V.books(a, a.data / "sealed", T.CUT, T.END)["main"]
print("Member: gain a year per unit of size over cash, and gain for the risk taken (gain / yearly swings). Old prices, then 2023 to 2025")
for m in sorted({m for t in teams for m in t}):
    out = []
    for b in (old, new):
        x = (b.arr[3] * b.arr[2])[b.rows, b.cols.index(m)]
        out += [100 * x.mean() * 365.25, x.mean() / x.std() * 365.25 ** .5]
    print(f"{V.NAMES[m]:32s} {out[0]:6.1f}% {out[1]:5.2f}   | {out[2]:6.1f}% {out[3]:5.2f}")
for t in teams:
    print(V.nice(t), "| gain for the risk taken, old and new:", *[round(float((lambda y: y.mean() / y.std() * 365.25 ** .5)(b.curve(t)[1])), 2) for b in (old, new)])
for b in (old, new):
    y = b.curve(("BOT",))[1]
    print("Bitcoin bot", round(float(y.mean() / y.std() * 365.25 ** .5), 2))
