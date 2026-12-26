"""What costs and the reading of the entry minute did to search round 38 (looked at after the search; decides nothing).

Usage:  python research/busy_round38_details.py /tmp/busy
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backtests"))
import busy_round38 as R  # noqa: E402

S = R.Busy(Path(sys.argv[1]), R.G.OLD)
for p in R.G.PLAYERS:
    for n in R.G.PLAYERS[p][2]:
        pay = lambda *k: R.G.pay(S.line(p, n, *k)[0])  # noqa: E731
        t, x = S.trades(p, n), S.line(p, n)[0]
        free = t.made + t.cost
        print(f"{p} {n}: harsh, costs x0 {pay(0):.2f}, x0.5 {pay(.5):.2f}, x1 {pay(1):.2f}, x2 {pay(2):.2f}; one minute late {pay(1, 1):.2f}; kind, costs x0 {pay(0, 0, 'kind'):.2f}, x1 {pay(1, 0, 'kind'):.2f}, x2 {pay(2, 0, 'kind'):.2f}",
              f"; {len(t)} trades, before costs {100 * free.mean():.3f}% each, costs {100 * t.cost.mean():.3f}%; long {100 * free[t.side > 0].mean():.3f}%, short {100 * free[t.side < 0].mean():.3f}%; by year", (100 * x.groupby(x.index.year).sum()).round(1).to_dict())
