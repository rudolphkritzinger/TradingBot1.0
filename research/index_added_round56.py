"""Follow-up to search round 56, asked by Rudolph on 26 December 2026: do companies that just joined the S&P 500 do better? A plain count on the old years only (July 2016 to 2020).

Average result of an equal amount in each new company against the S&P 500 fund and against a fund of small companies, before costs.
Usage:  python research/index_added_round56.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backtests"))
import index_round56 as I  # noqa: E402

d = I.Data(Path("/tmp/news/panel"), Path("/tmp/spx"), "2020-12-31")
c = I.changes(Path("/tmp/spx"))
c = c[(c.side == "Added") & (c.day >= "2016-07-01")]
new500 = {(t, x) for t, x in zip(c.day[c["index"] == 500], c.ticker[c["index"] == 500])}
names = pd.read_pickle("/tmp/news/panel/names.pkl")
tick = {}
for k, n in names.groupby("company"):
    tick[k] = set(n.ticker)
events = [(i, j) for s, i, j in d.events if s == "Added" and any((d.t[i] - t).days in range(-4, 5) and x in tick[d.cols[j]] for t, x in new500)]
print("companies that joined the S&P 500 and have prices:", len(events))


def path(a, b, ref):
    """Result from the close of day a to the close of day b, counted from the first day in the index."""
    out = []
    for i, j in events:
        lo, hi = i + a + 1, i + b + 1
        if lo < 0 or hi > len(d.t):
            continue
        out.append(100 * (np.prod(1 + d.r[lo:hi, j]) - np.prod(1 + ref[lo:hi])))
    x = np.array(out)
    return "average %+.1f%%, middle %+.1f%%, ahead %.0f%%, companies %d, error of the average %.1f" % (x.mean(), np.median(x), 100 * (x > 0).mean(), len(x), x.std() / len(x) ** .5)


for label, a, b in (("10 to 1 days before joining", -11, -1), ("5 to 1 days before joining", -6, -1), ("1 month after", 0, 21), ("3 months after", 0, 63), ("6 months after", 0, 126), ("1 year after", 0, 252)):
    print(label, "| against S&P 500:", path(a, b, d.spy), "| against small companies:", path(a, b, d.small))
