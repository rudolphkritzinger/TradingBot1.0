"""Where the result of search round 39 came from (looked at after the search; decides nothing).

Usage:  python research/season_round39_details.py <pysystemtrade>/data/futures
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backtests"))
import season_round39 as R  # noqa: E402

S, pay = R.Seasons(Path(sys.argv[1]), R.G.OLD), R.G.pay
fives = lambda x: {f"{a}-{a + 4}": round(pay(x[str(a):str(a + 4)]), 2) for a in range(1990, 2015, 5)}  # noqa: E731
print("own everything", round(pay(S.line("all", 120)[0]), 2), fives(S.line("all", 120)[0]))
for p in R.G.PLAYERS:
    n = R.G.PLAYERS[p][2][0]
    x, h = S.line(p, n)[0], S.held(p, n)
    by = (h * S.r[R.NAMES].fillna(0)).iloc[S.lo:]
    print(p, "no costs %.2f, one day late %.2f" % (pay(S.line(p, n, 0)[0]), pay(S.line(p, n, 1, 1)[0])), "; by five years", fives(x), "; before costs by group", {g: round(pay(by[m].sum(axis=1)), 2) for g, m in R.GROUPS.items()})

if "--after" in sys.argv:                                              # only after the check was run
    import pandas as pd
    N = R.Seasons(Path(sys.argv[1]), R.G.NEW)
    for p in ("agree", "winter"):
        n = R.G.PLAYERS[p][2][0]
        x, by = N.line(p, n)[0], (N.held(p, n) * N.r[R.NAMES].fillna(0)).iloc[N.lo:]
        print("check:", p, round(pay(x), 2), {f"{a}-{b}": round(pay(x[str(a):str(b)]), 2) for a, b in ((2015, 2017), (2018, 2020), (2021, 2024))}, "; before costs by group", {g: round(pay(by[m].sum(axis=1)), 2) for g, m in R.GROUPS.items()})
    print("check: own everything", round(pay(N.line("all", 120)[0]), 2))
    for name, M in (("1990-2014", S), ("2015-2024", N)):               # was it the winter, or just switching between the groups? every possible starting month
        print(name, "winter rule by starting month:", {m: round(pay(M.line("winter", m)[0]), 2) for m in range(1, 13)})
