"""Extra looks at search round 17, on September 2017 to 2021 only: why "big rise, monthly" was not locked. Not a new test.

Usage:  python research/option_round17_details.py --deribit /tmp/deribit --long /tmp/long --data /tmp/s1 --coins /tmp/coins --exness /mnt/project-files
"""
import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backtests"))
import option_round17 as Q  # noqa: E402

ap = argparse.ArgumentParser()
for k in ("deribit", "long", "data", "coins", "exness"):
    ap.add_argument(f"--{k}", type=Path, required=True)
a, C = ap.parse_args(), Q.C
S = Q.P.Options(a, C.OLD)
H = S.holding(a)
days = H["BTC"].index.to_numpy()
f = C.team({("mcall", 0): S.line("mcall", (.5,))[0]}, [("mcall", 0)])
x = f(1.0)
m = pd.Series(np.log1p(x)).groupby(days.astype("datetime64[D]").astype("datetime64[M]")).transform("sum").round(12)
print("big rise, monthly: ahead of holding in %.1f%% of reshuffled histories (80%% needed)" % C.O.reshuffled(f, H, days))
print("gain for the risk without its best three months: %.2f" % C.pay(x[~m.isin(sorted(set(m), reverse=True)[:3]).to_numpy()]))
