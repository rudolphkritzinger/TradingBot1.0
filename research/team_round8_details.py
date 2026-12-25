"""Which kind of company did best, and how the locked team's members did alone before and after 2013. Information only; run after the check.

Usage: python research/team_round8_details.py --data /tmp/s1 --long /tmp/long
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backtests"))
import team_round8 as S  # noqa: E402

ap = argparse.ArgumentParser()
for name in ("data", "long"):
    ap.add_argument(f"--{name}", type=Path, required=True)
a = ap.parse_args()
old, new = S.Book(a, S.START, S.CUT, given=S.lines(a, S.CUT)), S.Book(a, S.CUT, S.END)
print("Just holding, a year above cash and worst drop, full size: 1990 to 2012 | 2013 to August 2025")
for m in list(S.GROUPS) + ["MKT", "QQQ"]:
    out = []
    for b in (old, new):
        v = np.cumprod(1 + b.R[m if m in ("MKT", "QQQ") else "hold_" + m].to_numpy()[b.rows])
        out.append(f"{100 * (v[-1] ** (365.25 / len(v)) - 1):5.1f}% {100 * (1 - v / np.maximum.accumulate(v)).max():5.1f}%")
    print(f"{m:14s}", " | ".join(out))
print("Members of the locked team alone, a year above cash at full size and gain for the risk taken")
for m in json.loads(S.CHECKED.read_text())["rows"][0]["team"]:
    out = []
    for b in (old, new):
        x = b.R[m].to_numpy()[b.rows]
        out.append(f"{100 * (np.prod(1 + x) ** (365.25 / len(x)) - 1):5.1f}% {S.pay(x):5.2f}")
    print(f"{S.NAMES[m]:42s}", " | ".join(out))
