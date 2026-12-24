"""A look after the fact, not part of the Bitcoin Mondays v2 plan: do big weekend moves carry on, on the 16 other coins?

Plain English: on Bitcoin, the bigger the weekend move, the better the idea did, but on very few trades. This asks whether the other
coins show the same. It can't turn the failed check into a pass.

Usage: python research/btc_mondays_big_moves_look.py DIR      (DIR holds the coin files from backtests/coin_data.py)
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backtests"))
import btc_mondays_v2 as B  # noqa: E402
from results_format import compute_stats  # noqa: E402

books = {c: B.nights(B.load_coin(Path(sys.argv[1]), c)) for c in B.OTHERS}
for side in ("both", "trend"):
    for move in (0.5, 1.0):
        s = B.study(books, dict(move=move, side=side, stop=2.0))
        B.show(s)
        per = {c: compute_stats([q[0] for q in B.legs(r, s["v"], True).values()]) for c, r in books.items()}
        r = np.sort([t[1] for t in s["trades"]])[::-1]
        print("   years", {y: round(q["tot_r"], 1) for y, q in s["years"].items()}, "| coins making money",
              sum(q["tot_r"] > 0 for q in per.values()), "of 16 | coin trades", sum(q["n"] for q in per.values()),
              "| best 5 weeks", round(r[:5].sum(), 1), "R")
