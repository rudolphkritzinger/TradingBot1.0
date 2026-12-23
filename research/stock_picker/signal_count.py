"""Count entry signals and first stop distances for the stock trend plan. Calculates no returns after entry.

Usage: python research/stock_picker/signal_count.py ALPACA_DIR      (about 2.5 minutes)
"""
import sys
import numpy as np
import pandas as pd
from panel import build
from picker_test1 import is_stock

GROUPS = {"small/mid, $2-100M a day": (2e6, 1e8), "large, over $100M a day": (1e8, np.inf)}


def main(folder):
    b, info, days = build(folder)
    keep = [c for c, r in info.iterrows() if is_stock(r.ticker, r["name"])]
    b = b[b.company.isin(keep) & (b.date < "2026-01-01")].reset_index(drop=True)
    co = b.company
    roll = lambda s, n, how: getattr(s.groupby(co).rolling(n), how)().reset_index(level=0, drop=True).sort_index()
    close, high, low = (b[k] * b.scum for k in ("close", "high", "low"))
    before = close.groupby(co).shift()
    atr = roll(np.maximum(high, before) - np.minimum(low, before), 42, "mean") / close
    turnover = roll(b.close * b.volume, 42, "median")
    at_high = (close >= roll(close, 252, "max")) & (b.close >= 5)
    recent = roll(at_high.astype(float), 60, "max").groupby(co).shift().fillna(0) > 0
    first_stop = 1 - (1 - atr) ** 10
    for name, (lo, hi) in GROUPS.items():
        listed = (turnover >= lo) & (turnover < hi) & (b.close >= 5) & (b.date >= "2017-01-01")
        s = listed & at_high & ~recent
        per_day = s.groupby(b.date).sum().loc["2017":]
        print(f"{name}: {listed.groupby(b.date).sum().loc['2017':].mean():.0f} stocks a day, {s.sum()} signals, median {per_day.median():.0f} a day")
        print("  by year", s.groupby(b.date.dt.year).sum().loc[2017:].to_dict())
        print("  first stop distance, quartiles", first_stop[s].quantile([.25, .5, .75]).round(3).tolist())


if __name__ == "__main__":
    main(sys.argv[1])
