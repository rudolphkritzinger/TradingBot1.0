"""The kindest case for search round 36: every order counts as filled as soon as a later trade touches our price, as if nobody stood before us, and without a fee.

Usage:  python research/shop_round36_details.py /tmp/kalshi          (looked at after the search; decides nothing)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backtests"))
import shop_round36 as R  # noqa: E402

T = R.table(Path(sys.argv[1]), R.O.SEARCH)
for p in [*R.PLAYERS, "all"]:
    n = R.PLAYERS[p][1][0] if p in R.PLAYERS else 0
    for edge in (0, 1, 2):
        x, i = R.line(T, R.O.SEARCH, p, n, edge=edge, through=0, fee=0)
        print(f"{p:6s} {edge} cents below the last price: gain for the risk {R.O.pay(x):5.2f}, {i['fills']} fills, won {100 * i['won']:.1f}% at {100 * i['price']:.1f} cents, years {R.O.years(x)}")
