"""Extra looks at search round 23, practice years only: the players without costs, in both stretches. Changes nothing in the verdict.

Usage:  python research/flow_round23_details.py --flow /tmp/flow --perps /tmp/perps --long /tmp/long
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backtests"))
import flow_round23 as Q  # noqa: E402

ap = argparse.ArgumentParser()
for k in ("flow", "perps", "long"):
    ap.add_argument(f"--{k}", type=Path, required=True)
a = ap.parse_args()
for span in (Q.EARLY, Q.C.OLD):
    S = Q.Flow(a, span)
    for p in Q.C.PLAYERS:
        x = S.line(p, (7,), 0)[0]
        print(span[0][:4], p, "gain for the risk without costs %.2f; the opposite bet with costs %.2f" % (Q.C.pay(x), Q.C.pay(-x - (x - S.line(p, (7,), 1)[0]))))
