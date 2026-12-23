"""Why did the trend rules' big gains on BTC and ETH come at different times?

Plain English: lists the biggest winning trades of the two saved backtests, shows what the other coin was doing at
that moment, and measures how much the two overlap. It describes trades we already have. It tests no new rule.

Usage: python research/btc_eth_spikes.py --coins /tmp/coins --exness /folder/with/BTCUSDm_csv
"""
import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backtests"))
import coins_trend_v1 as X  # noqa: E402
import niche_ideas_v1 as N  # noqa: E402
import niche_lib as L  # noqa: E402


def trades(m, coin):
    """Saved-backtest trades plus entry price, first-stop size and best price reached."""
    B = N.h4_bars(m)
    H, Lo, C, T = B["H"], B["L"], B["C"], B["T"]
    pc = np.r_[C[0], C[:-1]]
    atr = pd.Series(np.maximum(H - Lo, np.maximum(abs(H - pc), abs(Lo - pc)))).rolling(20).mean().shift(1).values
    rows = []
    for t in X.frozen(m, coin):
        i, k = np.searchsorted(T, t["t"]), np.searchsorted(T, t["t_exit"])
        level = H[i - 20:i].max() if t["side"] > 0 else Lo[i - 20:i].min()
        entry = max(B["O"][i], level) if t["side"] > 0 else min(B["O"][i], level)
        best = H[i:k + 1].max() if t["side"] > 0 else Lo[i:k + 1].min()
        rows.append(dict(entry=pd.Timestamp(t["t"], unit="m"), exit=pd.Timestamp(t["t_exit"], unit="m"), side=t["side"],
                         r=t["r"], price=entry, best_pct=(best / entry - 1) * 100, stop_pct=2 * atr[i] / entry * 100))
    d = pd.DataFrame(rows)
    d["days"] = (d.exit - d.entry).dt.total_seconds() / 86400
    return d


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--coins", required=True)
    ap.add_argument("--exness", required=True)
    a = ap.parse_args()
    L.BTC_SWAP_MODE = "real_pct"
    ex = L.load_m1("BTC", Path(a.exness) / N.FILES["BTC"])
    k = ex.t < L.to_min(L.HOLDOUT)
    ex = L.M1("BTC", *(v[k] for v in (ex.t, ex.o, ex.h, ex.l, ex.c, ex.spr)))
    D = {"BTC": trades(ex, "BTC"), "ETH": trades(X.load_coin(a.coins, "ETH"), "ETH")}
    pd.set_option("display.width", 220)
    for c, o in (("BTC", "ETH"), ("ETH", "BTC")):
        d, other = D[c], D[o]
        top = d.nlargest(12, "r").copy()
        top["other_coin_same_time"] = [
            "; ".join(f"{q.entry:%d%b} {'L' if q.side > 0 else 'S'} {q.r:+.1f}R" for q in
                      other[(other.entry <= t.exit) & (other.exit >= t.entry)].itertuples()) or "none"
            for t in top.itertuples()]
        small = (top.stop_pct < d.stop_pct.median()).sum()
        print(f"\n{c}: {len(d)} trades {d.r.sum():+.1f}R, typical first stop {d.stop_pct.median():.2f}% of price; "
              f"top 10 = {d.r.nlargest(10).sum():+.1f}R; "
              f"{small} of the top 12 had a smaller stop than typical")
        num = ["r", "price", "best_pct", "stop_pct", "days"]
        print(top.assign(**{q: top[q].round(2) for q in num}).to_string(index=False))
    per = {c: d.set_index("entry").r for c, d in D.items()}
    for f, name in (("MS", "month"), ("QS", "quarter")):
        q = pd.concat({c: s.resample(f).sum() for c, s in per.items()}, axis=1).fillna(0)
        gap = q.ETH - q.BTC
        print(f"\nBy {name}: BTC/ETH result correlation {q.corr().iloc[0, 1]:.2f}; "
              f"does the last {name}'s gap predict the next? correlation {gap.corr(gap.shift(1)):.2f}; "
              f"last {name}'s better coin was better again in {(np.sign(gap) == np.sign(gap.shift(1)))[1:].mean() * 100:.0f}% of {len(q) - 1}")
    q = pd.concat({c: s.groupby(s.index.year).sum() for c, s in per.items()}, axis=1).round(1)
    print("\n", q.T.to_string())
    grid = pd.date_range("2018-04-01", "2025-12-31", freq="4h")
    pos = {}
    for c, d in D.items():
        p = pd.Series(0, index=grid)
        for t in d.itertuples():
            p[t.entry:t.exit] = t.side
        pos[c] = p
    b, e = pos["BTC"], pos["ETH"]
    both = (b != 0) & (e != 0)
    print(f"\nTime in a trade: BTC {(b != 0).mean() * 100:.0f}%, ETH {(e != 0).mean() * 100:.0f}%, both {both.mean() * 100:.0f}%; "
          f"when both, same direction {(b == e)[both].mean() * 100:.0f}%")


if __name__ == "__main__":
    main()
