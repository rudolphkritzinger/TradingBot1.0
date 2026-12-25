"""Extra looks at search round 26, practice years only: the players without costs, and with a quarter of them. Changes nothing in the verdict.

Usage:  python research/months_round26_details.py --futures <pysystemtrade>/data/futures
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backtests"))
import months_round26 as Q  # noqa: E402

G = Q.G
S = Q.Months(Path(sys.argv[sys.argv.index("--futures") + 1]), G.OLD)
for p in G.PLAYERS:
    n = G.PLAYERS[p][2][0]
    free, real = S.line(p, n, 0)[0], S.line(p, n)[0]
    print(p, "without costs %.2f ; a quarter of the costs %.2f ; with %.2f ; without costs 1990s %.2f, 2000s %.2f" % (G.pay(free), G.pay(.75 * free + .25 * real), G.pay(real), G.pay(free[:"1999"]), G.pay(free["2000":])), "; without costs, gain a year %.1f%%, costs %.1f%%" % (100 * G.YEAR * free.mean(), 100 * G.YEAR * (free - real).mean()))
