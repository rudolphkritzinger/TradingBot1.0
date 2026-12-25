"""Extra looks at the learner's one exam (information only, nothing is picked here): year by year, choices and the demo bot itself.

Usage: python research/btc_chooser_exam_details.py --coins /tmp/coins --exness /folder --mvrv /folder --exam /path/bitstamp.csv.gz
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backtests"))
import btc_chooser_v1 as Q  # noqa: E402

L, N = Q.L, Q.N
ap = argparse.ArgumentParser()
for k in ("coins", "exness", "mvrv", "exam"):
    ap.add_argument("--" + k, required=True)
a = ap.parse_args()
ex = L.load_m1("BTC", Path(a.exness) / N.FILES["BTC"])
k = ex.t < L.to_min(L.HOLDOUT)
mv = Q.load_mvrv(a.mvrv, "BTC")
teacher = Q.World(L.M1("BTC", *(q[k] for q in (ex.t, ex.o, ex.h, ex.l, ex.c, ex.spr))), Q.warmup(a.coins, "BTC", "2018-02-10"), mv, Q.START)
d = pd.read_csv(a.exam)
d = d[d.timestamp < L.to_min(Q.START) * 60]
c = d.close.to_numpy(float)
m = L.M1("COIN", d.timestamp.to_numpy() // 60, *(d[q].to_numpy(float) for q in ("open", "high", "low")), c, c * L.COSTS["COIN"]["spread_pct"] / 100)
w = Q.World(m, pd.DataFrame(columns=["open", "high", "low", "close"], dtype=float), mv, "2013-01-01")
md = w.choose("L", "week", teacher=teacher)
r, switches, stops = w.run(md, "week")
B, yr, x = Q.benches(w), w.year[w.j0:], md[w.j0:]
tot = lambda q: round(100 * float(np.prod(1 + q) - 1), 1)  # noqa: E731
out = dict(switches=switches, hard_stops=stops, share={n: round(float((x == i).mean()), 3) for i, n in enumerate(("cash", "bot", "hold"))},
           years={int(y): dict(learner=tot(r[yr == y]), **{n: tot(q[yr == y]) for n, q in B.items()}) for y in np.unique(yr)},
           without_2013={n: Q.score(q[yr > 2013]) for n, q in dict(B, learner=r).items()},
           bot_trades=int(sum(t >= w.T[w.j0] for t, _ in w.trades)))
# the demo bot's own trades, in R, without an overnight fee, from the project's standard trade loop
Q.X.L.BTC_SWAP_MODE = "real_pct"
rows = [t for t in Q.X.frozen(m, "BTC") if t["date"] >= "2013-01-01"]
R, S, Y = np.array([t["r"] + t["s_r"] for t in rows]), np.array([t["side"] for t in rows]), np.array([int(t["date"][:4]) for t in rows])
F = np.array([t["r_flip"] for t in rows])                 # the same trades the other way round (these still carry the fee on buys)
keep = np.array([t["r"] for t in rows])
rnd = np.random.default_rng(12345).random((2000, len(R))) < .5
C = np.array([t["c_r"] for t in rows])
for nm, q in (("all", R), ("buys", R[S > 0]), ("sells", R[S < 0]), ("without_best_5", np.delete(R, np.argsort(R)[-5:])), ("double_costs", R - C), ("four_times_costs", R - 3 * C)):
    cum = np.cumsum(np.r_[0, q])
    out.setdefault("bot_in_R", {})[nm] = dict(trades=len(q), pf=round(float(q[q > 0].sum() / -q[q < 0].sum()), 2), total=round(float(q.sum()), 1),
                                              drop=round(float((np.maximum.accumulate(cum) - cum).max()), 1))
out["bot_in_R"]["years"] = {int(y): round(float(R[Y == y].sum()), 1) for y in np.unique(Y)}
out["bot_in_R"]["beats_random_directions_pct"] = round(float((keep.sum() > np.where(rnd, keep, F).sum(1)).mean() * 100), 1)
out["bot_in_R"]["beats_random_months_pct"] = round(Q.X.month_flip(rows)[0], 1)    # the project's standard: whole months flipped together
out["bot_in_R"]["always_buying"] = round(float(np.where(S > 0, keep, F).sum()), 1)
out["bot_in_R"]["with_fee_total"] = round(float(keep.sum()), 1)
(ROOT / "results" / "2026-12-25_BTC_Chooser_v1_exam_details.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))
