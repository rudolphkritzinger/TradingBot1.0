"""Extra looks at search round 21, practice years only (1990 to 2009). They change nothing in the verdict.

Usage:  python research/rates_round21_details.py <pysystemtrade>/data/futures
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backtests"))
import rates_round21 as Q  # noqa: E402

G = Q.G
M = Q.Rates(Path(sys.argv[1]), G.OLD)
print("risk pay without costs | with | double, main setting")
L0 = {}
for p in G.PLAYERS:
    n = G.PLAYERS[p][2][0]
    L0[p] = M.line(p, n, 0)[0]
    print(f"  {p:8s}", *[round(G.pay(M.line(p, n, k)[0]), 2) for k in (0, 1, 2)], "| 1990s", round(G.pay(L0[p][:"1999"]), 2), "2000s", round(G.pay(L0[p]["2000":]), 2), "(both without costs)")

# The strong against weak bonds player once more, in plain loops
names, n = Q.BONDS, 250
r, v, live, cost, roll = (x[names].to_numpy() for x in (M.r, M.vol, M.live, M.cost, M.roll))
days, held, wait, out = M.days, np.zeros(len(names)), [np.zeros(len(names))] * 2, []
want = np.zeros(len(names))
for i in range(len(days)):
    new = wait[0]
    t = np.abs(new - held) + 2 * roll[i] * np.abs(new)
    out.append(sum(new[j] * r[i, j] for j in range(len(names)) if r[i, j] == r[i, j]) - sum(t[j] * cost[i, j] for j in range(len(names)) if cost[i, j] == cost[i, j]))
    held = new
    if i and days[i].month != days[i - 1].month:
        s = {}
        for j in range(len(names)):
            w = r[max(0, i - n + 1):i + 1, j]
            if live[i, j] and v[i, j] > 0 and np.isfinite(w).sum() >= int(n * .8):
                s[j] = np.nansum(w) / v[i, j]
        want = np.zeros(len(names))
        if len(s) >= G.LEAST:
            k, order = max(1, round(len(s) / 3)), sorted(s, key=s.get)
            for j in order[-k:]:
                want[j] = min(Q.MOST, Q.RISK / k / v[i, j])
            for j in order[:k]:
                want[j] = -min(Q.MOST, Q.RISK / k / v[i, j])
    wait = [wait[1], want]
x = M.line("bstrong", 250)[0]
print("plain loops differ by at most", float(np.abs(np.array(out)[M.lo:] - x.to_numpy()).max()))
