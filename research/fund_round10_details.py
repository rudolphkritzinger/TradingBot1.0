"""Extra look at search round 10, old prices only (2006 to 2015): does picking the strongest beat picking at random, in which years did it lose, and what did it hold?

Usage:  python research/fund_round10_details.py --funds /tmp/funds --long /tmp/long
"""
import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backtests"))
import fund_round10 as R  # noqa: E402
import option_round9 as O  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--funds", type=Path, required=True)
ap.add_argument("--long", type=Path, required=True)
F = R.Funds(ap.parse_args(), R.OLD)
real = {v: O.pay(F.line(v)[0]) for v in R.VERSIONS}
rnd = {v: [O.pay(F.line(v, 1, np.random.default_rng(s))[0]) for s in range(40)] for v in R.VERSIONS}
print("gain for the risk, middle of the 24 versions: strongest %.2f, random order %.2f" % (np.median(list(real.values())), np.median([np.median(x) for x in rnd.values()])))
print("versions in which the strongest beat the middle random list:", sum(real[v] > np.median(rnd[v]) for v in real), "of 24")
yr = F.index[F.start + 1:].year
for v in (("all", 10, "equal"), ("6", 5, "equal")):
    x, log = F.line(v)
    print(R.label(v), {int(y): round(100 * float(np.expm1(np.log1p(pd.Series(x)[yr == y]).sum())), 1) for y in sorted(set(yr))}, "share swapped a month %.2f" % (np.mean([q[2] for q in log]) / 2))
print("SPY", {int(y): round(100 * float(np.expm1(np.log1p(F.holding()["SPY"][yr == y]).sum())), 1) for y in sorted(set(yr))})
for d, f, _ in F.line(("6", 5, "equal"))[1]:
    if d[:7] in ("2008-06", "2008-08", "2009-03", "2009-06", "2011-04", "2013-12", "2014-08", "2015-06"):
        print(d, f)
