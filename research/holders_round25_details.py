"""Extra looks at search round 25, practice years only: the players without costs, and the opposite bets. Changes nothing in the verdict.

Usage:  python research/holders_round25_details.py --futures <pysystemtrade>/data/futures --reports cot_panel_long.parquet
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backtests"))
import holders_round25 as Q  # noqa: E402

G = Q.G
S = Q.Holders(Path(sys.argv[sys.argv.index("--futures") + 1]), G.OLD)
for p in G.PLAYERS:
    n = G.PLAYERS[p][2][0]
    free, real = S.line(p, n, 0)[0], S.line(p, n)[0]
    print(p, "without costs %.2f ; with %.2f ; the opposite bet with costs %.2f ; without costs 1990s %.2f, 2000s %.2f" % (G.pay(free), G.pay(real), G.pay(real - 2 * free), G.pay(free[:"1999"]), G.pay(free["2000":])))
