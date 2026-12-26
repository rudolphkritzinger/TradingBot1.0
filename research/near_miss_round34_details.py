"""The team of near misses without the days it was idle (looked at after the search; decides nothing).

Usage:  python research/near_miss_round34_details.py <futures folder> /tmp/spac /tmp/pref
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backtests"))
import near_miss_round34 as R  # noqa: E402

parts = {k: R.member(k, Path(f), False) for k, f in zip(R.MEMBERS, sys.argv[1:4])}
for m in ("normal", "double", "late"):
    x = R.together({k: v[m] for k, v in parts.items()}, R.SEARCH)[0]
    y = x[x != 0]
    print(m, "days with money at work %.0f%%, gain for the risk on those days %.2f; without the second half of 2020 %.2f" % (100 * len(y) / len(x), R.pay(y), R.pay(y[:"2020-06-30"])))
