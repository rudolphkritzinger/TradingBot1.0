"""How many single markets would look good in 2023-2025 by luck? Moves every group's trades to other dates and counts again.

Usage: python research/transfer_luck.py --data /tmp/tr
"""
import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backtests"))
import niche_lib as L  # noqa: E402
import transfer_v1 as X  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--data", required=True, type=Path)
ms = [m for m in X.load(ap.parse_args().data, lambda g: X.CUT, X.END) if m.group not in X.KNOWN]
span, real, sims = (X.END - X.CUT) // X.DAY, [], []
shifts = np.arange(14, span - 14, 5)
for m in ms:
    d, net = m.trades(X.EXACT), m.net(4)
    if len(d) < 20:
        continue
    good = np.flatnonzero(m.ok)
    new = X.CUT + (d.t.to_numpy()[None, :] - X.CUT + shifts[:, None] * X.DAY) % (span * X.DAY)
    i = np.minimum(np.searchsorted(m.T[good], new), len(good) - 1)
    r = net[good[i], ((1 - d.side.to_numpy()) // 2).astype(int)[None, :].repeat(len(shifts), 0)]
    real.append(L.pf_of(d.r))
    sims.append([L.pf_of(q[~np.isnan(q)]) for q in r])
real, sims = np.array(real), np.array(sims)
for bar in (1.0, 1.2, 1.5, 2.0):
    n = (sims > bar).sum(0)
    print(f"PF above {bar}: real {int((real > bar).sum())} of {len(real)} markets; by luck {n.mean():.0f} on average (90% range {np.percentile(n, 5):.0f} to {np.percentile(n, 95):.0f})")
