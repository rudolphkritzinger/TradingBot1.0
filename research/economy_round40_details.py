"""Where the result of search round 40 came from (looked at after the search; decides nothing).

Usage:  python research/economy_round40_details.py /tmp/econ
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backtests"))
import economy_round40 as R  # noqa: E402

G, S = R.G, R.Economy(Path(sys.argv[1]), R.G.OLD)
hold = S.r.SP500.iloc[S.lo:]


def show(name, x):
    v = (1 + x).cumprod()
    g, d, k = G.fit(x)
    print(f"{name:12s} gain for the risk {G.pay(x):.2f}; worst drop at full size {100 * (1 - v / v.cummax()).max():.0f}%; growth at a 20% drop {g:.1f}%, at full size {100 * (v.iloc[-1] ** (252 / len(x)) - 1):.1f}%; by ten years",
          {a: round(G.pay(x[str(a):str(a + 9)]), 2) for a in range(1965, 2005, 10)})


show("hold", hold)
show("price rule", S.line("price", 0)[0])
for p in G.PLAYERS:
    n = G.PLAYERS[p][2][0]
    x = S.line(p, n)[0]
    show(p, x)
    show("  1 day late", S.line(p, n, 1, 1)[0])
    away = (S.line(p, n)[0] == 0)
    print("     shares while we were out: %.1f%% a year above cash" % (100 * 252 * hold[S.out(p, n).shift(2).iloc[S.lo:] > 0].mean()))
