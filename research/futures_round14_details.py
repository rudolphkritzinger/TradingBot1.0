"""Extra looks at search round 14, on the search years 1990 to 2009 only: what costs did, and a second plain calculation. Not a new test.

Usage:  python research/futures_round14_details.py <pysystemtrade>/data/futures
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backtests"))
import futures_round14 as F  # noqa: E402

M = F.Markets(Path(sys.argv[1]), F.OLD)
for p, (name, names, sets) in F.PLAYERS.items():
    print(f"{name:42s} gain for the risk without costs {F.pay(M.line(p, sets[0], 0)[0]):5.2f}, half costs {F.pay(M.line(p, sets[0], .5)[0]):5.2f}, plan {F.pay(M.line(p, sets[0])[0]):5.2f}")
# second calculation of the currency player, market by market in plain loops, without costs
p, n = "rates", 60
names, s = F.PLAYERS[p][1], M.score(p, n)
r, v, live, d = M.r[names].to_numpy(), M.vol[names].to_numpy(), M.live[names].to_numpy(), M.days
S, w, plan, x = s.to_numpy(), np.zeros(len(names)), [np.zeros(len(names))] * 2, []
for i in range(len(d)):
    x.append(float(np.nansum(plan[0] * np.nan_to_num(r[i]))))         # what was wanted two closes ago earns today
    if d[i].dayofweek == 4:
        ok = [j for j in range(len(names)) if np.isfinite(S[i, j]) and live[i, j] and v[i, j] > 0]
        w = np.zeros(len(names))
        if len(ok) >= F.LEAST:
            q = sorted(ok, key=lambda j: S[i, j])
            k = int(np.round(len(ok) / 3))
            for side, group in ((-1, q[:k]), (1, q[-k:])):
                t = sum(1 / v[i, j] for j in group)
                for j in group:
                    w[j] = side / v[i, j] / t
    plan = [plan[1], w]
print("second calculation differs by at most", np.abs(np.array(x)[M.lo:] - M.line(p, n, 0)[0].to_numpy()).max())
