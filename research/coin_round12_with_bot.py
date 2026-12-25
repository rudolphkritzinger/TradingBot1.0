"""After the check of search round 12: what the locked partner adds to the Bitcoin bot. A description of used years, not a new test.

Usage:  python research/coin_round12_with_bot.py --perps /tmp/perps --long /tmp/long --data /tmp/s1 --coins /tmp/coins --exness /mnt/project-files
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backtests"))
import coin_round12 as C  # noqa: E402
import option_round9 as O  # noqa: E402
import team_round3 as T  # noqa: E402

ap = argparse.ArgumentParser()
for k in ("perps", "long", "data", "coins", "exness"):
    ap.add_argument(f"--{k}", type=Path, required=True)
a = ap.parse_args()
names = json.loads(C.FOUND.read_text())["locked"][0]["team"]
bd = pd.RangeIndex(T.day("2018-03-23"), T.day(T.END))
bot = (1 + T.bot(a, bd, 1)[0]).cumprod()
size, keep = {}, {}
for label, span in (("April 2020 to 2022", C.OLD), ("2023 to 2025", C.NEW)):
    S = C.Coins(a, span)
    L = {(p, 0): S.line(p, C.PLAYERS[p][1][0])[0] for p in names}
    days = L[names[0], 0].index.to_numpy()
    x = C.team(L, [(p, 0) for p in names])(1.0)
    b = bot.reindex(days).pct_change().fillna(0).to_numpy()
    if not size:
        share = (1 / x.std()) / (1 / x.std() + 1 / b.std())                 # equal risk, set on the old years only
    mix = share * x + (1 - share) * b
    print(label, "| bot and partner move together %.2f" % np.corrcoef(x, b)[0, 1])
    for n, y in (("bot alone", b), ("partner alone", x), ("both, equal risk", mix)):
        _, g, d, k = O.fit(lambda q, y=y: min(q, 40.0) * y, days)
        size.setdefault(n, k)
        g2, d2 = O.grow(size[n] * y, days)
        lev = size[n] * (share if n.startswith("both") else 1 if n.startswith("part") else 0)
        print(f"  {n:18s} growth at a 20% drop {g:6.1f}% | size fixed on the old years: {g2:6.1f}%, drop {d2:4.1f}% | risk pay {C.pay(y):.2f} | dollars a side in the partner {lev:.2f}, bot risk a trade {.25 * size[n] * ((1 - share) if n.startswith('both') else n.startswith('bot')):.2f}%")
    keep[label] = pd.Series(x, days)
x = keep["2023 to 2025"]
q = pd.Series(np.log1p(x.to_numpy()), pd.DatetimeIndex(x.index.to_numpy().astype("datetime64[D]"))).groupby(pd.Grouper(freq="QE")).sum()
print("partner by quarter, %:", {str(k.to_period('Q')): round(100 * float(np.expm1(v)), 1) for k, v in q.items()})
print("partner without its best 10 days in 2023 to 2025: risk pay %.2f" % C.pay(x.drop(x.nlargest(10).index)))
