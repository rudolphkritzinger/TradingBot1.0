"""Extra looks at the chooser test (information only, no version is picked here).

Plain English: does any choice peek at the future, and is the learner's good result solid or a lucky day of the week?
Usage: python research/btc_chooser_details.py --coins /tmp/coins --exness /folder --mvrv /folder
"""
import argparse
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backtests"))
import btc_chooser_v1 as Q  # noqa: E402

L, N, X = Q.L, Q.N, Q.X
G = {}


def cut(m, day):
    k = m.t < L.to_min(day)
    return L.M1(m.name, *(q[k] for q in (m.t, m.o, m.h, m.l, m.c, m.spr)))


def peek(coin):
    """Cut the prices off in June 2022: every earlier choice and return must stay the same."""
    w = G[coin]
    s = Q.World(cut(G[coin + "m"], "2022-06-15"), G[coin + "w"], G[coin + "v"].loc[:19157], Q.START)      # day 19158 = 15 June 2022
    n, bad = len(s.T), 0
    for v in Q.VS:
        a, b = w.choose(*v), s.choose(*v)
        ra, rb = w.run(a, v[1])[0][: n - w.j0], s.run(b, v[1])[0]
        bad += int((a[:n] != b).any() or not np.allclose(ra, rb))
    return bad


def weekday(a):
    coin, rule, d = a
    w = G[coin]
    dt = pd.to_datetime(w.T * 60_000_000_000)
    q = (np.r_[True, w.day[1:] != w.day[:-1]]) & (np.asarray(dt.weekday) == d)
    q[w.j0] = True
    w.dec = dict(w.dec, week=q)
    md = w.choose(rule, "week")
    return Q.score(w.run(md, "week")[0])["growth20"]


def main():
    ap = argparse.ArgumentParser()
    for k in ("coins", "exness", "mvrv"):
        ap.add_argument("--" + k, required=True)
    a = ap.parse_args()
    ex = L.load_m1("BTC", Path(a.exness) / N.FILES["BTC"])
    G["btcm"] = cut(ex, L.HOLDOUT)
    G["ethm"] = X.load_coin(a.coins, "ETH")
    for c, first in (("btc", "2018-02-10"), ("eth", X.START)):
        G[c + "w"] = Q.warmup(a.coins, c.upper(), first)
        G[c + "v"] = Q.load_mvrv(a.mvrv, c)
        G[c] = Q.World(G[c + "m"], G[c + "w"], G[c + "v"], Q.START)
    out = {}
    with ProcessPoolExecutor(4) as pool:
        pk = pool.map(peek, ["btc", "eth"])
        jobs = [(c, r, d) for c in ("btc", "eth") for r in ("L", "V", "A", "B") for d in range(7)]
        res = list(pool.map(weekday, jobs))
        out["versions_that_peek"] = dict(zip(("btc", "eth"), pk))
    for (c, r, d), g in zip(jobs, res):
        out.setdefault("decision_day_mon_to_sun", {}).setdefault(f"{c} {r}", []).append(g)
    w = G["btc"]
    md = w.choose("L", "week")
    r = w.run(md, "week")[0]
    m = md[w.j0:]
    at = np.flatnonzero(np.r_[True, m[1:] != m[:-1]])
    end = np.r_[at[1:], len(m)]
    st = [(str(L.min_to_ts(w.T[w.j0 + s]).date()), int(m[s]), (e - s) // 6, round(100 * float(np.prod(1 + r[s:e]) - 1), 1), round(100 * float(np.prod(1 + w.rb[w.j0 + s:w.j0 + e]) - 1), 1)) for s, e in zip(at, end)]
    out["learner_stretches"] = st
    b = w.rb[w.j0:]
    yr = w.year[w.j0:]
    out["learner_by_year"] = {int(y): (round(100 * float(np.prod(1 + r[yr == y]) - 1), 1), round(100 * float(np.prod(1 + b[yr == y]) - 1), 1)) for y in np.unique(yr)}
    gain = sorted(((np.log1p(x[3] / 100) - np.log1p(x[4] / 100), i) for i, x in enumerate(st) if x[1] != 1), reverse=True)
    for k in (1, 2, 3):                                  # give the best non-bot stretches back to the bot
        q = md.copy()
        for _, i in gain[:k]:
            q[w.j0 + at[i]:w.j0 + end[i]] = 1
        out[f"learner_without_best_{k}"] = Q.score(w.run(q, "week")[0])["growth20"]
    out["non_bot_stretches"] = len(gain)
    out["better_than_bot"] = int(sum(g > 0 for g, _ in gain))
    (ROOT / "results" / "2026-12-25_BTC_Chooser_v1_details.json").write_text(json.dumps(out, indent=1, default=int))
    print(json.dumps(out, default=int))


if __name__ == "__main__":
    main()
