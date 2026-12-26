"""Where the result of search round 41 came from (looked at after the search; decides nothing).

Usage:  python research/abroad_round41_details.py /tmp/long
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backtests"))
import abroad_round41 as R  # noqa: E402

G = R.G
span = G.NEW if "--after" in sys.argv else G.OLD                        # --after: only once the check was run
S = R.Abroad(Path(sys.argv[1]), span)
for p in G.PLAYERS:
    x = S.line(p, 30)[0]
    a, m = S.b[p, 30].iloc[S.lo:], S.market.iloc[S.lo:]
    beta = a.apply(lambda c: c.cov(m[c.name]) / m[c.name].var())
    print(p, "no costs %.2f, with costs %.2f" % (G.pay(S.line(p, 30, 0)[0]), G.pay(x)), "; by five years", {y: round(G.pay(x[str(y):str(y + 4)]), 2) for y in range(x.index[0].year, x.index[-1].year, 5)}, "; no costs, by region", {c: round(G.pay(a[c] - beta[c] * m[c]), 2) for c in a},
          "; moves with US shares %.2f" % x.corr(S.r.SP500))
