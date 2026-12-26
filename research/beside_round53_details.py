"""What stands behind round 53: a second calculation, the bots alone, single years, what each part adds, worst days and how closely each mix moves with the Bitcoin bot.

Usage:  python research/beside_round53_details.py --perps /tmp/perps --long /tmp/long --data /tmp/s1 --coins /tmp/coins --exness /mnt/project-files
"""
import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backtests"))
import beside_round53 as B  # noqa: E402
import two_stretch as T  # noqa: E402

ap = argparse.ArgumentParser()
for k in ("perps", "long", "data", "coins", "exness"):
    ap.add_argument(f"--{k}", type=Path, required=True)
a = ap.parse_args()


def loop(x, names, scale=1.0):
    """The same account, day by day in money. Returns growth a year above cash and the worst drop, in %."""
    money = top = 1.0
    drop = 0.0
    for row in x[["fund", *names]].to_numpy():
        money += money * scale * (row[0] + sum(r * B.SIZE[n] for r, n in zip(row[1:], names)))
        top = max(top, money)
        drop = max(drop, 1 - money / top)
    return 100 * (money ** (365.25 / len(x)) - 1), 100 * drop


ALL = ("bot", "eth", "carry", "helper")
for w in B.SPANS:
    x = B.lines(a, w)
    x.index = pd.to_datetime(x.index, unit="D")
    print("==", w, x.index[0].date(), x.index[-1].date())
    for label, names in (("fund", ()), ("fund + bot", ("bot",)), ("fund + all three", ALL[1:]), ("fund + bot + all three", ALL)):
        lo, hi = 0.0, 5.0
        for _ in range(40):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if loop(x, names, mid)[1] <= 20 else (lo, mid)
        y = x.fund + sum((x[n] * B.SIZE[n] for n in names), 0 * x.fund)
        print("%-24s plain %.1f%% drop %.1f%% | at a 20%% drop %.1f%% (size %.2f) | with bot %.2f with fund %.2f | worst day %.1f%% on %s | years %s" % (label, *loop(x, names), loop(x, names, lo)[0], lo, y.corr(x.bot), y.corr(x.fund), 100 * y.min(), y.idxmin().date(), {k: round(100 * float((1 + v).prod() - 1), 1) for k, v in y.groupby(y.index.year)}))
    for n in ("bot", "eth"):
        print("  %s alone at a 20%% drop: %.1f%%" % (n, T.fit(x[n].to_numpy())[0]))
    print("  added a year, % of the account, by part:", {n: {k: round(100 * float(v), 1) for k, v in (x[n] * B.SIZE.get(n, 1)).groupby(x.index.year).sum().items()} for n in ("fund", *ALL)})
    print("  parts moving together:\n", x.corr().round(2).to_string())
    cash = B.T3.close(B.T3.load(a.data / B.SPANS[w][0], "BIL"), B.T3.close(B.T3.load(a.data / B.SPANS[w][0], "BIL"), range(B.T3.day(str(x.index[0].date())), B.T3.day(str(x.index[-1].date())) + 1)).index).pct_change().fillna(0).to_numpy()
    for label, names in (("fund", ()), ("fund + bot", ("bot",)), ("fund + all three", ALL[1:]), ("fund + bot + all three", ALL)):
        g, d = loop(x.assign(fund=x.fund + cash), names)
        print("  in plain money, interest and dividends included: %-24s %.1f%% a year, worst drop %.1f%%" % (label, g, d))
