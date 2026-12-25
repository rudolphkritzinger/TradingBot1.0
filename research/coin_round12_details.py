"""Extra look at search round 12, old prices only (April 2020 to 2022): a second calculation with plain dictionaries, where the profit came from, and what the stop did.

Usage:  python research/coin_round12_details.py --perps /tmp/perps --long /tmp/long --data /tmp/s1
"""
import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backtests"))
import coin_round12 as C  # noqa: E402

ap = argparse.ArgumentParser()
for k in ("perps", "long", "data"):
    ap.add_argument(f"--{k}", type=Path, required=True)
S = C.Coins(ap.parse_args(), C.OLD)
days = S.days


def plain(player, how):
    """The same rules, coin by coin, with money amounts instead of weights."""
    W, out, gain, price, fees, stopped = S.target(player, how), {}, {}, 0.0, 0.0, 0.0
    pos, entry, block, last = {}, {}, {}, {}
    big = {c: S.big[c].to_dict() for c in S.big}
    cl, op, hi, lo, fee = (x.to_dict("index") for x in (S.C, S.O, S.Hi, S.Lo, S.fee))
    want = W.to_dict("index")
    hedge = 0.0
    for i in range(max(S.lo - 100, 1), len(days)):
        d, y, total, traded = days[i], days[i - 1], 0.0, 0.0
        now = {}
        for c, w in pos.items():
            p, r, hit = cl[d][c], 0.0, False
            if w < 0 and hi[d][c] >= entry[c] * 1.5:
                r, hit = max(op[d][c], entry[c] * 1.5) / last[c] - 1, True
            elif w > 0 and lo[d][c] <= entry[c] * .5:
                r, hit = min(op[d][c], entry[c] * .5) / last[c] - 1, True
            elif p == p:
                r = p / last[c] - 1 if cl[y][c] == cl[y][c] else 0.0
            g = w * (r - fee[d][c])
            total += g
            if i >= S.lo:
                gain[c] = gain.get(c, 0) + g
                price, fees, stopped = price + w * r, fees - w * fee[d][c], stopped + (w * r if hit else 0)
            now[c] = w * (1 + r)
            if hit:
                block[c] = np.sign(w)
        b = (big["BTCUSDT"][d] + big["ETHUSDT"][d]) / 2
        total += hedge * b
        new = {}
        for c, w in want[y].items():
            if np.sign(w) != block.get(c, 0):
                block.pop(c, None)
            if w != 0 and c not in block and cl[d][c] == cl[d][c]:
                new[c] = w
                if np.sign(pos.get(c, 0)) != np.sign(w):
                    entry[c] = cl[d][c]
        h = -sum(new.values())
        traded = sum(abs(new.get(c, 0) - now.get(c, 0)) for c in set(new) | set(now)) + abs(h - hedge * (1 + b))
        out[d] = total - traded * C.COST
        for c, p in cl[d].items():
            if p == p:
                last[c] = p
        pos, hedge = new, h
    x, m = pd.Series(out), S.big.BTCUSDT.reindex(list(out))
    beta = [0.0] * len(x)
    for i in range(61, len(x)):
        a, b = x.iloc[i - 60:i], m.iloc[i - 60:i]
        beta[i] = float(np.clip(np.cov(a, b)[0, 1] / np.var(b, ddof=1), -1.5, 1.5))
    beta = np.array(beta)
    full = x - beta * m - np.abs(np.diff(beta, prepend=0)) * C.COST
    return x[days[S.lo]:], full[days[S.lo]:], gain, price, fees, stopped, pd.Series(beta, x.index)[days[S.lo]:]


for p in ("newbtc", "newold", "fee"):
    how = C.PLAYERS[p][1][0]
    raw, x, gain, price, fees, stopped, beta = plain(p, how)
    y = S.line(p, how)[0]
    g = pd.Series(gain).sort_values(ascending=False)
    m = S.btc.reindex(x.index)
    print(p, "largest daily difference between the two calculations: %.1e" % np.abs(x.to_numpy() - y.to_numpy()).max(), "| moves with Bitcoin before the hedge %.2f, after %.2f | average hedge %.2f" % (raw.corr(m), x.corr(m), beta.mean()))
    print("   from prices %+.2f, from fees %+.2f (stopped positions' last day %+.2f), per $1 a side; hedge legs and costs apart" % (price, fees, stopped))
    print("   best coins", g.head(5).round(2).to_dict(), "worst", g.tail(5).round(2).to_dict(), "| coins that made money: %d of %d" % ((g > 0).sum(), len(g)))
    print("   without its best 10 days: risk pay %.2f; with all: %.2f" % (C.pay(x.drop(x.nlargest(10).index)), C.pay(x)))
