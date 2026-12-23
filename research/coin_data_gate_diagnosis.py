"""Why do the frozen BTC rules find some different trades on Binance prices than on Exness prices?

Plain English: the data check in results/plans/2026-12-23_Coins_TrendH4_plan.md missed its 90% gate. This script
looks for the reason on Bitcoin only. It never touches the other coins.

Usage: python research/coin_data_gate_diagnosis.py --coins /tmp/coins --exness /folder/with/BTCUSDm_csv
"""
import argparse
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backtests"))
import coins_trend_v1 as X  # noqa: E402
import niche_ideas_v1 as N  # noqa: E402
import niche_lib as L  # noqa: E402


def signals(m):
    """Every 4-hour bar with its levels and the side the rules would take (0 = none)."""
    B = N.h4_bars(m)
    f = pd.DataFrame(dict(H=B["H"], L=B["L"], C=B["C"]), index=B["T"])
    f["pc"] = f.C.shift(1)
    f["sma"] = f.C.rolling(200).mean().shift(1)
    f["hh"], f["ll"] = f.H.rolling(20).max().shift(1), f.L.rolling(20).min().shift(1)
    up, dn = (f.H > f.hh) & (f.pc > f.sma), (f.L < f.ll) & (f.pc < f.sma)
    f["side"] = np.where(up == dn, 0, np.where(up, 1, -1))
    return f


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--coins", required=True)
    ap.add_argument("--exness", required=True)
    a = ap.parse_args()
    L.BTC_SWAP_MODE = "real_pct"
    ex = L.load_m1("BTC", Path(a.exness) / N.FILES["BTC"])
    k = ex.t < L.to_min(L.HOLDOUT)
    ex = L.M1("BTC", *(v[k] for v in (ex.t, ex.o, ex.h, ex.l, ex.c, ex.spr)))
    bn = X.load_coin(a.coins, "BTC")

    t, i, j = np.intersect1d(ex.t, bn.t, return_indices=True)
    gap = pd.Series(np.abs(ex.c[i] / bn.c[j] - 1) * 100).groupby(pd.to_datetime(t * 60, unit="s").year)
    print("Price gap Exness vs Binance, 95th percentile, %:", gap.quantile(0.95).round(2).to_dict())

    se, sb = signals(ex), signals(bn)
    both = se.join(sb, rsuffix="_b", how="inner")
    sig = both[both.side != 0]
    print(f"Exness signal bars with the same signal on Binance: {(sig.side == sig.side_b).mean() * 100:.1f}%")

    te, tb = X.frozen(ex, "BTC"), X.frozen(bn, "BTC")
    ke, kb = {(q["t"], q["side"]) for q in te}, {(q["t"], q["side"]) for q in tb}
    for lo, hi in ((2018, 2020), (2021, 2025)):
        s = {q for q in ke if lo <= L.min_to_ts(q[0]).year <= hi}
        print(f"{lo}-{hi}: {len(s & kb)}/{len(s)} Exness trades also on Binance = {len(s & kb) / len(s) * 100:.1f}%")
    why = Counter()
    for t0, side in ke - kb:
        if sb.side.get(t0) == side:
            why["same signal, but Binance version was still in another trade"] += 1
        else:
            why["price did not cross the same level or filter on Binance"] += 1
    print("Missing trades:", dict(why))

    for name, ts in (("Exness", te), ("Binance", tb)):
        print(name, pd.Series([q["r"] for q in ts]).groupby([q["date"][:4] for q in ts]).sum().round(1).to_dict())
    m = [pd.Series([q["r"] for q in ts]).groupby([q["date"][:7] for q in ts]).sum() for ts in (te, tb)]
    print("Month-by-month result correlation:", round(pd.concat(m, axis=1).fillna(0).corr().iloc[0, 1], 2))


if __name__ == "__main__":
    main()
