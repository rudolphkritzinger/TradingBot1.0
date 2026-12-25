"""Extra looks at search round 19, on 2020 to 2025 only: how much of the daily swing is only two prices taken at slightly different moments, and what was earned per year. Not a new test.

Usage:  python research/dated_round19_details.py --deribit /tmp/deribit --long /tmp/long
"""
import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backtests"))
import dated_round19 as Q  # noqa: E402

ap = argparse.ArgumentParser()
for k in ("deribit", "long"):
    ap.add_argument(f"--{k}", type=Path, required=True)
S = Q.Dated(ap.parse_args(), Q.C.OLD)
for p, (name, sets) in Q.C.PLAYERS.items():
    x = S.line(p, sets[0])[0].to_numpy()
    out = []
    for n in (1, 7, 30, 91):
        y = np.add.reduceat(x, np.arange(0, len(x) - n + 1, n))
        y = y[:len(x) // n]
        out.append(round(float(y.mean() / y.std() * (365 / n) ** .5), 2))
    z = x[(x != 0)]
    print(f"{name}: gain for the risk from steps of 1, 7, 30 and 91 days {out}; one day against the next {np.corrcoef(z[1:], z[:-1])[0, 1]:.2f}; from 2022 on {365 * 100 * x[731:].mean():.1f}% a year above cash")
