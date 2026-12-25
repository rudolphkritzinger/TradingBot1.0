"""Extra looks at search round 28: what each group earned, and a second, plain calculation. Changes nothing in the verdict.

Usage:  python research/paid_round28_details.py --futures <pysystemtrade>/data/futures [--new]      (--new only after the check)
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backtests"))
import paid_round28 as Q  # noqa: E402

G = Q.G
S = Q.Paid(Path(sys.argv[sys.argv.index("--futures") + 1]), G.NEW if "--new" in sys.argv else G.OLD)
sp = S.r.SP500.fillna(0).iloc[S.lo:]
for p in ("paid", "kept", "all"):
    n = G.PLAYERS[p][2][0]
    h, r, c = S.held(p, n), S.r[Q.NAMES].fillna(0), S.cost[Q.NAMES].fillna(0)
    each = (h * r - (h.diff().abs().fillna(0) + 2 * S.roll[Q.NAMES] * h.abs()) * c).iloc[S.lo:]
    x = each.sum(axis=1)
    print(p, "%.2f" % G.pay(x), {g: "%.2f (%.1f%% a year)" % (G.pay(each[m].sum(axis=1)), 100 * G.YEAR * each[m].sum(axis=1).mean()) for g, m in Q.GROUPS.items()})
    print("   without bonds %.2f ; by five years" % G.pay(each.drop(columns=Q.GROUPS["bonds"]).sum(axis=1)), {str(k[0].year): round(G.pay(v), 2) for k, v in [(g.index, g) for _, g in x.groupby((x.index.year - x.index.year[0]) // 5)]}, "; best markets", each.sum().sort_values().tail(3).round(2).to_dict(), "worst", each.sum().sort_values().head(3).round(2).to_dict())
    # the same account, day by day and market by market, from the held amounts only
    lo, H, R, C, L = S.lo, h.to_numpy(), r.to_numpy(), c.to_numpy(), S.roll[Q.NAMES].to_numpy()
    y = [sum(H[i, j] * R[i, j] - (abs(H[i, j] - H[i - 1, j]) + 2 * L[i, j] * abs(H[i, j])) * C[i, j] for j in range(H.shape[1])) for i in range(lo, lo + 500)]
    print("   plain calculation, largest difference in the first 500 days: %.1e" % np.abs(np.array(y) - S.line(p, n)[0].to_numpy()[:500]).max())
