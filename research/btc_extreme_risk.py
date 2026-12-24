"""What if: the BTC trend bot at 4% risk per trade ("Extreme"), double Extra Bold. A look, not an approved profile.

Same trades, same account simulation and same 10,000 random three-year runs as backtests/btc_risk_profiles.py.
Caps copy Extra Bold's shape (2 losses a day, 4 a week). 2026 prices are not used.

Run:    python research/btc_extreme_risk.py --data /folder/with/BTCUSDm_M1_csv
Writes: results/2026-12-24_BTC_extreme_risk.json, and with --exposure 99 the same without the bot's 3x size limit
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backtests"))
import btc_risk_profiles as P  # noqa: E402

RISK, DAY, WEEK = 4.0, 8.0, 16.0
KILLS = (50, 60, 65, 70, 75, 80, 85, 90)
OUT = ROOT / "results/2026-12-24_BTC_extreme_risk.json"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--exposure", type=float, default=3.0, help="size limit; other than 3 writes a second file. Needs its own NUMBA_CACHE_DIR")
    a = ap.parse_args()
    P.MAX_EXPOSURE = a.exposure                          # read when numba compiles
    m = P.L.load_m1("BTC", Path(a.data) / P.N.FILES["BTC"])
    pt, pr, _, start, info = P.build_paths(m)
    n = len(info)
    entry, exit_ = np.array([x["entry"] for x in info]), np.array([x["exit"] for x in info])
    mod, gap = entry % P.DAY, np.r_[0, np.maximum(entry[1:] - exit_[:-1], 0)]
    size = 100 / np.array([x["stop_pct"] for x in info])
    edges = {"backtest": pr} | {k: P.shrink_winners(pr, start, v)[0] for k, v in
                                (("unseen", P.EDGE_UNSEEN), ("weak", P.EDGE_WEAK), ("none", 0.0))}

    def sim(edge, risk, day, week, kill):
        o = P.many(P.SIMS, P.SEED, P.BLOCK, pt, edges[edge], start, mod, gap, size, int(P.YEARS * P.YEAR), risk / 100,
                   day / 100, week / 100, kill / 100, 4, 3)
        return P.stats(o, P.YEARS) | dict(half_gone_pct=round(float((o[:, 1] >= .5).mean() * 100), 1))

    doc = dict(risk=RISK, day=DAY, week=WEEK, trades_over_3x=int((RISK / 100 * size > P.MAX_EXPOSURE).sum()))
    check = a.exposure == 3 and sim("backtest", 2, 4, 8, 50)              # must repeat the saved Extra Bold row
    saved = json.loads(P.OUT.read_text())["final"]["Extra Bold"]["backtest"]
    assert not check or all(check[k] == v for k, v in saved.items()), "Extra Bold no longer matches the report"
    doc["kill_search"] = [dict(kill=k, **{e: sim(e, RISK, DAY, WEEK, k) for e in edges}) for k in KILLS]
    ok = [x["kill"] for x in doc["kill_search"] if x["weak"]["kill_pct"] <= 10 and x["backtest"]["kill_pct"] <= 1]
    doc["kill"] = ok[0] if ok else None                # the same rule that set the other profiles
    doc["extra_bold"] = {e: sim(e, 2, 4, 8, 50) for e in edges}
    doc["real_order"] = {}
    for k in KILLS:
        z = P.account(np.arange(n), pt, pr, start, mod, gap, size, 10 ** 9, RISK / 100, DAY / 100, WEEK / 100, k / 100, 4, 3)
        doc["real_order"][k] = dict(zip(("end_10k", "worst_drop_pct", "killed_at", "taken", "skipped", "cut", "longest_streak"),
                                        [round(float(x), 2) for x in (z[0] * 1e4, z[1] * 100, *z[2:])]))
    out = OUT if a.exposure == 3 else OUT.with_name(OUT.stem + "_no_size_limit.json")
    out.write_text(json.dumps(doc | dict(size_limit_x=a.exposure), indent=1) + "\n")
    print({k: doc[k] for k in ("trades_over_3x", "kill")})
    for k, v in doc["real_order"].items():
        print(k, v)
    for x in doc["kill_search"]:
        for e in edges:
            print(x["kill"], e, {q: x[e][q] for q in ("growth_median", "growth_p5", "lose_pct", "drop_median", "drop_p95", "kill_pct", "half_gone_pct", "end_10k_median")})
    print("EB", {e: {q: v[q] for q in ("growth_median", "growth_p5", "lose_pct", "drop_median", "drop_p95", "half_gone_pct")} for e, v in doc["extra_bold"].items()})


if __name__ == "__main__":
    main()
