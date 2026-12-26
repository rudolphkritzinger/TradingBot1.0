"""Year by year and before the boom of late 2020, for the main setting of each player in search round 32 (looked at after the search; decides nothing).

Usage:  python research/shell_round32_details.py /tmp/spac
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backtests"))
import shell_round32 as R  # noqa: E402

S = R.Shells(Path(sys.argv[1]), R.G.OLD)
for p in [*R.G.PLAYERS, "all"]:
    n = R.G.PLAYERS[p][2][0] if p in R.G.PLAYERS else 0
    x = S.line(p, n)[0]
    print(f"{p:7s} gain for the risk {R.G.pay(x):5.2f}, one day late {R.G.pay(S.line(p, n, 1, 3)[0]):5.2f}, up to June 2020 {R.G.pay(x[:'2020-06']):5.2f}; a year above cash {x.mean() * 25200:5.1f}%;",
          "by year", (100 * x.groupby(x.index.year).sum()).round(1).to_dict(), "; second half of 2020 %.1f%%" % (100 * x["2020-07":].sum()))
