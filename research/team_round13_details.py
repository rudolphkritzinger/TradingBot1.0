"""Extra looks at search round 13: a second, plain calculation, the size fixed beforehand, the money used, who earned what, and the weak spots. Not a new test.

Usage:  python research/team_round13_details.py --perps /tmp/perps --long /tmp/long --data /tmp/s1 --coins /tmp/coins --exness /mnt/project-files
"""
import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backtests"))
import team_round13 as R  # noqa: E402
import team_round4 as U  # noqa: E402
import team_round5 as V  # noqa: E402

ap = argparse.ArgumentParser()
for k in ("perps", "long", "data", "coins", "exness"):
    ap.add_argument(f"--{k}", type=Path, required=True)
a = ap.parse_args()
B = {w: R.books(a, w)["main"] for w in R.SPANS}


def size_for(b, t, drop):
    lo, hi, out = 0.0, 1e4, np.empty(len(b.rows))
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if U.run(mid, b.idx(t), *b.arr, b.rows, out) < drop else (lo, mid)
    return lo


def plain(b, t, k):
    """The same account with ordinary tables instead of the fast loop."""
    iv, have, on, r, cost, kind, caps = b.arr
    j = b.idx(t)
    s = pd.DataFrame(k * iv[np.ix_(b.rows, j)] * on[np.ix_(b.rows, j)] / have[np.ix_(b.rows, j)].sum(axis=1, keepdims=True))
    for q in range(3):
        c = [i for i in range(len(j)) if kind[j[i]] == q]
        if c:
            s[c] = s[c].mul((caps[q] / s[c].sum(axis=1)).clip(upper=1).fillna(1), axis=0)
    part = s * r[np.ix_(b.rows, j)] - s.diff().fillna(s).abs() * cost[j]
    return part, s


for name, base in R.TEAMS.items():
    if name[0] not in "1389":
        continue
    t = base + ("helper",)
    print(f"== {name} + helper")
    fixed = size_for(B["old"], t, .20)
    for w, b in B.items():
        k = size_for(b, t, .20)
        out = np.empty(len(b.rows))
        dd = U.run(k, b.idx(t), *b.arr, b.rows, out)
        part, s = plain(b, t, k)
        v = (1 + part.sum(axis=1)).cumprod().to_numpy()
        years = len(v) / 365.25
        x = part.sum(axis=1).to_numpy()
        bot = b.curve(("BOT",))[1]
        print(f" {w}: size {k:.3f} growth {100 * (out[-1] ** (1 / years) - 1):.1f}% drop {100 * dd:.1f}% | plain calculation differs by at most {np.abs(v / out - 1).max():.1e} | risk pay {x.mean() / x.std() * 365 ** .5:.2f}, bot {np.expm1(bot).mean() / np.expm1(bot).std() * 365 ** .5:.2f}")
        print("   yearly gain in % by player:", dict(zip(t, (100 * part.mean() * 365.25).round(1))))
        print("   average money in each (x account; bots: x 0.25% risk):", dict(zip(t, s.mean().round(2))), "| most, together, without bots:", round(float(s[[i for i, m in enumerate(t) if m not in ("bot", "eth")]].sum(axis=1).max()), 2))
        top = np.sort(x)[::-1]
        print("   without its best 10 days, growth:", round(100 * (np.prod(1 + np.sort(x)[:-10]) ** (1 / years) - 1), 1), "| worst day", round(100 * x.min(), 1), "%")
        if w == "new":
            dd = U.run(fixed, b.idx(t), *b.arr, b.rows, out)
            q = pd.Series(out, b.dates).resample("QE").last()
            q = q / q.shift().fillna(1) - 1
            print(f"   size fixed on the first stretch: {100 * (out[-1] ** (1 / years) - 1):.1f}% a year, drop {100 * dd:.1f}%, total {100 * (out[-1] - 1):.0f}%")
            print("   quarters:", (100 * q).round(1).tolist())
b, o = B["new"], B["old"]
for n, t in (("bot", ("BOT",)), ("first team without helper", R.TEAMS["1 first team"]), ("no bot, more players, without helper", R.TEAMS["8 no bot, more players"])):
    out = np.empty(len(b.rows))
    dd = U.run(size_for(o, t, .20), b.idx(t), *b.arr, b.rows, out)
    print(n, f"size fixed on the first stretch: {100 * (out[-1] ** (365.25 / len(out)) - 1):.1f}% a year, drop {100 * dd:.1f}%")
for c in ("BTC", "QQQ"):
    r = b.arr[3][b.rows, b.cols.index(c)]
    v = np.cumprod(1 + r)
    print("holding", c, "without sizing 2023 to 2025: total %.0f%%, worst drop %.0f%%" % (100 * (v[-1] - 1), 100 * (1 - v / np.maximum.accumulate(v)).max()))
t = R.TEAMS["8 no bot, more players"] + ("helper",)
for w, b in B.items():
    x = b.curve(t)[1]
    print("no bot, more players + helper,", w, "moves with:", {c: round(float(np.corrcoef(x, b.arr[3][b.rows, b.cols.index(c)])[0, 1]), 2) for c in ("BTC", "QQQ", "BOT", "eth")})
