"""Extra looks at search round 16, on September 2017 to 2021 only: a second plain calculation, and what the tickets cost against how far the price moved. Not a new test.

Usage:  python research/option_round16_details.py --deribit /tmp/deribit --long /tmp/long --data /tmp/s1 --coins /tmp/coins --exness /mnt/project-files
"""
import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backtests"))
import option_round16 as P  # noqa: E402

ap = argparse.ArgumentParser()
for k in ("deribit", "long", "data", "coins", "exness"):
    ap.add_argument(f"--{k}", type=Path, required=True)
a = ap.parse_args()
O = P.Options(a, P.C.OLD)
for player in ("mstill", "wstill"):
    for c, sales in zip(O.coins, O.chosen(player, (0, 1.5))):
        rows = []
        for start, end, legs in sales:
            q = c.quotes[(c.quotes.start == start) & (c.quotes.end == end)]
            s0, s1 = float(c.at[start + P.SELL]), float(c.end[end])
            t = ((end - start) + pd.Timedelta(hours=8) - P.SELL).total_seconds() / 86400 / P.YEAR
            take = sum(float(P.price(s0, k, t, iv, put)) for _, put, k, side, iv in legs if side < 0)
            owe = sum(max(k - s1, 0) if put else max(s1 - k, 0) for _, put, k, side, iv in legs if side < 0)
            _, worst, _, final = c.result((start, end, legs), 0, O.days)
            net = sum(-side * float(P.price(s0, k, t, iv, put)) + side * (max(k - s1, 0) if put else max(s1 - k, 0)) for _, put, k, side, iv in legs)
            rows.append((start.year, take / s0, owe / s0, final / s0, net / s0, len(q)))
        d = pd.DataFrame(rows, columns=["year", "take", "owe", "engine", "plain", "options"])
        print(player, c.cur, f"{len(d)} sales; end result by hand and by the engine differ by at most {np.abs(d.engine - d.plain).max():.1e} of the price")
        print("   % of the price taken in for the two sold options, and owed at the end:", (100 * d[["take", "owe"]].mean()).round(1).to_dict(), "| middle:", (100 * d[["take", "owe"]].median()).round(1).to_dict())
        print("   by year:", {int(y): tuple((100 * g[["take", "owe"]].mean()).round(1)) for y, g in d.groupby("year")})
