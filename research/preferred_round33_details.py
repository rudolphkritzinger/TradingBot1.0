"""Year by year and in the second old stretch, for the main setting of each player in search round 33 (looked at after the search; decides nothing).

Usage:  python research/preferred_round33_details.py --futures /tmp/pref
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backtests"))
import preferred_round33 as R  # noqa: E402

for name, span in (("2017 to 2020", R.G.OLD), ("2012 to 2016", R.SECOND)):
    S = R.Papers(R.FOLDER, span)
    for p in [*R.G.PLAYERS, "all"]:
        n = R.G.PLAYERS[p][2][0] if p in R.G.PLAYERS else 0
        x, free = S.line(p, n)[0], S.line(p, n, 0)[0]
        print(f"{name} {p:8s} gain for the risk {R.G.pay(x):5.2f}, without costs {R.G.pay(free):5.2f}, one day late {R.G.pay(S.line(p, n, 1, 3)[0]):5.2f}, a day early {R.G.pay(S.line(p, n, 1, 1)[0]):5.2f};",
              f"a year above cash {x.mean() * 25200:4.1f}%; by year", (100 * x.groupby(x.index.year).sum()).round(1).to_dict())
    if name == "2017 to 2020":
        x = S.line(next(iter(R.G.PLAYERS)) if R.REFINED else "rebound", 20 if R.REFINED else 21)[0]
        print("  rebound without February to June 2020: gain for the risk %.2f" % R.G.pay(x[(x.index < "2020-02-01") | (x.index > "2020-06-30")]))
