"""How the result of search round 37 depends on the borrowing fee, and the worst days (looked at after the search; decides nothing).

Usage:  python research/leverage_round37_details.py /tmp/lev
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backtests"))
import leverage_round37 as R  # noqa: E402

S = R.Pairs(Path(sys.argv[1]), R.G.OLD)
for p in R.G.PLAYERS:
    n, out = R.G.PLAYERS[p][2][0], []
    for fee in (0, .02, .03, .05, .10):
        R.BORROW = fee / 252
        x = S.line(p, n)[0]
        out.append(f"{100 * fee:.0f}%: {R.G.pay(x):.2f} ({x.mean() * 25200:.1f}% a year)")
    R.BORROW = .05 / 252
    x = S.line(p, n)[0]
    print(p, "gain for the risk by borrowing fee:", "; ".join(out), "; one more day late %.2f" % R.G.pay(S.line(p, n, 1, 3)[0]), "; by year", (100 * x.groupby(x.index.year).sum()).round(1).to_dict(), "; worst days", {str(k.date()): round(100 * v, 1) for k, v in x.nsmallest(3).items()})
