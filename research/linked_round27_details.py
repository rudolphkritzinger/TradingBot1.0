"""Extra looks at search round 27, practice years only: the players without costs, by decade. Changes nothing in the verdict.

Usage:  python research/linked_round27_details.py --futures <pysystemtrade>/data/futures
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backtests"))
import linked_round27 as Q  # noqa: E402

G = Q.G
S = Q.Linked(Path(sys.argv[sys.argv.index("--futures") + 1]), G.OLD)
for p in G.PLAYERS:
    n = G.PLAYERS[p][2][0]
    free, real = S.line(p, n, 0)[0], S.line(p, n)[0]
    print(p, "without costs %.2f ; half the costs %.2f ; with %.2f ; without costs 1990s %.2f, 2000s %.2f" % (G.pay(free), G.pay((free + real) / 2), G.pay(real), G.pay(free[:"1999"]), G.pay(free["2000":])))
