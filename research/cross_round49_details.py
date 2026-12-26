"""Details for the report of round 49: each player by year, and a plain recalculation of one player that doesn't use the program's own sizing code.

Usage:  python research/cross_round49_details.py <pysystemtrade>/data/futures
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backtests"))
import cross_round49 as C  # noqa: E402

folder = Path(sys.argv[1])
for name, span in (("old 1", C.OLD[0]), ("old 2", C.OLD[1]), ("check", C.CHECK)):
    B = C.Book(folder, span)
    y = B.days.year
    for n, s in C.PLAYERS.items():
        x = B.line((n, s[0]))
        print(name, n, "pay %.2f" % (x.mean() / x.std() * 365 ** .5), {int(k): round(float(100 * x[y == k].sum()), 1) for k in sorted(set(y))})
    if name == "check":                                               # plain version: one loop, equal risk, no costs
        S, r = B.S, B.S.r[C.SHARES].fillna(0).to_numpy()
        b = B.bet(("shares", 250))[1].to_numpy()
        v, on = S.v[C.SHARES].to_numpy(), S.on[C.SHARES].to_numpy()
        w = np.zeros((len(S.days), len(C.SHARES)))
        now = np.zeros(len(C.SHARES))
        for i, d in enumerate(S.days):
            if d.dayofweek == 4:
                m = on[i].sum()
                now = np.array([min(C.P.RISK / v[i, j] / max(m, 1) ** .5, C.P.MOST) if on[i, j] else 0 for j in range(len(C.SHARES))]) * (b[i] if np.isfinite(b[i]) else 0)
            w[i] = np.where(on[i], now, 0)
        plain = pd.Series([0, 0] + [float(w[i - 2] @ r[i]) for i in range(2, len(r))], S.days)
        mine = pd.Series(B.line(("shares", 250), 0), B.days).reindex(S.days)
        print("plain recalculation, sum %.4f, program %.4f, largest daily difference %.1e" % (plain[S.lo:].sum(), mine[S.lo:].sum(), (plain - mine)[S.lo:].abs().max()))
