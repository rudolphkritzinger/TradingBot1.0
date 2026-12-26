"""Extra looks at search round 45: which coins earn, without the best coins, ETH alone, long against short side, and a plain recalculation. Decides nothing.

Usage:  python -W ignore research/ratio_round45_details.py /tmp/ratio /tmp/chain/bars5.npz [--new after the check]
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backtests"))
import ratio_round45 as R  # noqa: E402
import two_stretch as T  # noqa: E402

spans = [R.NEW] if "--new" in sys.argv else [R.FIRST, R.SECOND]
D = R.Ratios(Path(sys.argv[1]), spans[-1][1])
for s in spans:
    b = R.Book(D, s, R.bitcoin(sys.argv[2], s[1]))
    print(s)
    for k in (("breakout", 20), ("average", 100), ("push", 30)):
        W = b.W[k]
        P = np.vstack([np.zeros((1, W.shape[1])), W[:-1]])
        g = pd.Series(((P * D.r.fillna(0).to_numpy()) - np.abs(np.diff(P, axis=0, prepend=0)) * R.COST)[b.on].sum(0) * 100, D.names).sort_values()
        drop = [D.names.index(c) for c in g.index[-2:]]
        V = W.copy()
        V[:, drop] = 0
        only = np.zeros_like(W)
        only[:, D.names.index("ETHBTC")] = W[:, D.names.index("ETHBTC")]
        up, down = np.clip(W, 0, None), np.clip(W, None, 0)
        f = lambda X: round(T.pay(b.run(X, 1, 0)), 2)  # noqa: B023,E731
        print(k, "best", g.tail(4).round(1).to_dict(), "worst", g.head(3).round(1).to_dict(), "| coins that earned: %d of %d" % ((g > 0).sum(), (g != 0).sum()), "| all", f(W), "without the two best", f(V), "ETH alone", f(only), "own the coin", f(up), "against the coin", f(down))
    # plain: once a day, 100-day average, straight from the files, in a simple loop
    if s == R.SECOND:
        tot = []
        for d in b.days:
            x = 0.0
            for p in D.pick[d.year]:
                q = plain.setdefault(p, pd.Series(np.load(Path(sys.argv[1]) / f"{p}.npy")[:, 4], pd.to_datetime(np.load(Path(sys.argv[1]) / f"{p}.npy")[:, 0], unit="s")).resample("D").last()) if "plain" in globals() else None
                if q is None:
                    globals()["plain"] = {}
                    q = pd.Series(np.load(Path(sys.argv[1]) / f"{p}.npy")[:, 4], pd.to_datetime(np.load(Path(sys.argv[1]) / f"{p}.npy")[:, 0], unit="s")).resample("D").last()
                h = q[:d]
                if len(h) < 101 or h.index[-1] != d or h.iloc[-1] / h.iloc[-4] < .3:
                    continue
                side = np.sign(h.iloc[-2] / h.iloc[-101:-1].mean() - 1)
                vol = h.iloc[-32:-1].pct_change().std()
                x += side * min(.02 / vol, 1) / 12 * (h.iloc[-1] / h.iloc[-2] - 1)
            tot.append(x)
        print("plain recalculation of Average on this stretch, without costs:", round(T.pay(np.nan_to_num(tot)), 2), "alike with the program's", round(float(np.corrcoef(np.nan_to_num(tot), b.line(("average", 100), 0))[0, 1]), 2))
