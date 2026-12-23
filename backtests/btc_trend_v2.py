"""BTC trend breakout: the 40 versions tried on ETH, repeated on Exness Bitcoin prices with real costs.

Plain English: same 40 changes, same way of picking one, same four checks as backtests/eth_trend_v2.py, on Bitcoin.
Plan (committed before the run): results/plans/2026-12-23_BTC_TrendH4_v2_plan.md. 2026 is dropped straight after loading.
Usage: python backtests/btc_trend_v2.py --coins /tmp/coins --exness /folder/with/BTCUSDm_csv
"""
from __future__ import annotations

import argparse
import json
import sys
from multiprocessing import get_context
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import coins_trend_v1 as X  # noqa: E402
import eth_trend_v2 as E  # noqa: E402
import niche_ideas_v1 as N  # noqa: E402
import niche_lib as L  # noqa: E402
from results_format import compute_stats, write_results  # noqa: E402

TEST_ID = "2026-12-23_BTC_TRENDH4_v2"
RUNS = Path(__file__).resolve().parents[1] / "results" / "runs"
BAR = 1.71
CHECKS = {k: v for k, v in E.CHECKS.items() if k != "pf_189"} | {"pf_171": "PF >= 1.71 (0.10 above current)"}
MK: dict = {}                   # filled before the workers start, so they share it


def label(v):
    return E.label(v).replace("BTC trend", "ETH trend").replace("btc trend", "ETH trend")


def one(v):
    ts = MK["BTC"].run(v)
    row = E.judge(v, ts, MK["BTC"])
    row["label"] = label(v)
    row["checks"].pop("pf_189")
    row["checks"]["pf_171"] = bool(row["stats"]["pf"] >= BAR)
    row["passed"] = all(row["checks"].values())
    r = np.sort([t["r"] for t in ts])[::-1]
    row["extra"].update(pf_2022_25=round(E.pf(ts, range(2022, 2026)), 3), pf_without_top5=round(L.pf_of(r[5:]), 3),
                        top10_r=round(float(r[:10].sum()), 1))
    return ts, row


def cross(args):
    c, v = args
    a, b = MK[c].run(E.BASE), MK[c].run(v)
    return c, dict(current_pf=round(E.pf(a), 3), new_pf=round(E.pf(b), 3), current_r=round(sum(t["r"] for t in a), 1),
                   new_r=round(sum(t["r"] for t in b), 1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--coins", required=True)
    ap.add_argument("--exness", required=True)
    a = ap.parse_args()
    L.BTC_SWAP_MODE = "real_pct"
    ex = L.load_m1("BTC", Path(a.exness) / N.FILES["BTC"])
    k = ex.t < L.to_min(L.HOLDOUT)
    ex = L.M1("BTC", *(q[k] for q in (ex.t, ex.o, ex.h, ex.l, ex.c, ex.spr)))
    eth = E.Market(X.load_coin(a.coins, "ETH"))
    MK["BTC"] = E.Market(ex, eth)
    MK["ETH"] = E.Market(eth.m, MK["BTC"])
    for c in X.COINS:
        if c != "ETH":
            MK[c] = E.Market(X.load_coin(a.coins, c), eth)
    vs, cur = E.versions(), E.vid(E.BASE)
    ctx = get_context("fork")
    with ctx.Pool() as pool:
        got = pool.map(one, vs, chunksize=1)
    tr = {E.vid(v): g[0] for v, g in zip(vs, got)}
    rows = {E.vid(v): g[1] for v, g in zip(vs, got)}
    saved = next(v for v in json.loads((RUNS / "2026-12-15_BTC_TRENDH4_v1b.json").read_text())["variations"]
                 if v["id"] == "n20_k4_sma200")
    assert len(tr[cur]) == saved["stats"]["n"] and abs(E.pf(tr[cur]) - saved["stats"]["pf"]) < 1e-3, "current rules changed"
    best, score = E.pick(vs, tr)
    for v in sorted(vs, key=score, reverse=True):
        q = rows[E.vid(v)]
        s, e = q["stats"], q["extra"]
        print(f"{q['label'][:58]:<58} n={s['n']:>4} PF={s['pf']:.2f} R={s['tot_r']:>+7.1f} DD={e['worst_drop']:>5.1f} "
              f"yrs={e['years_profitable']} rnd={q['baseline']['beats_pct']:>5.1f} nb={score(v):.2f} 2x={e['pf_cost_2x']:.2f} "
              f"22-25={e['pf_2022_25']:.2f} no5={e['pf_without_top5']:.2f} miss={[c for c, ok in q['checks'].items() if not ok]}")
    print("\nPICK:", label(best), E.vid(best), rows[E.vid(best)]["extra"], rows[E.vid(best)]["baseline"],
          {y: round(q["tot_r"], 1) for y, q in rows[E.vid(best)]["years"].items()})

    wf, ref, picks = [], [], {}
    for y in range(2021, 2026):
        b, _ = E.pick(vs, tr, range(y - 3, y))
        picks[y] = label(b)
        wf += [t for t in tr[E.vid(b)] if t["date"][:4] == str(y)]
        ref += [t for t in tr[cur] if t["date"][:4] == str(y)]
    per = {y: [round(sum(t["r"] for t in x if t["date"][:4] == str(y)), 1) for x in (wf, ref)] for y in picks}
    good = sum(p[0] > 0 for p in per.values())
    sw, sr = (compute_stats([t["r"] for t in x]) for x in (wf, ref))
    c3 = good >= 3 and sw["pf"] >= 1.2 and sw["pf"] > sr["pf"] and sw["tot_r"] > sr["tot_r"]
    print("\nCheck 3, picked blind:", picks, "\nper year [blind, current]:", per, "\nblind", sw, "\ncurrent", sr, "PASS" if c3 else "FAIL")

    with ctx.Pool() as pool:
        other = dict(pool.map(cross, [(c, best) for c in X.COINS], chunksize=1))
    better = sum(q["new_pf"] > q["current_pf"] for q in other.values())
    c4 = better >= 5
    print("Check 4:", other, better, "of 8", "PASS" if c4 else "FAIL")

    luck, edges, _ = E.luck_of_best(vs, tr)
    print(f"Luck: best of {len(vs)} would reach PF {luck[0]:.2f} (typical), {luck[1]:.2f} (1 in 20). "
          f"Pick beats current in {(edges[:, vs.index(best)] > 0).mean() * 100:.0f}% of resamples")
    for c, opts in E.OPTIONS.items():
        grid = ("n", "k", "entry", "sides") if c in ("n", "k", "entry", "sides") else ("quiet", "first", "btc")
        sub = [v for v in vs if all(v[d] == E.BASE[d] for d in E.BASE if d not in grid)]
        print("median PF by", c, {o: round(float(np.median([E.pf(tr[E.vid(v)]) for v in sub if v[c] == o])), 2) for o in opts})
    q = rows[E.vid(best)]
    res = dict(fixed_bar=all(ok for c, ok in q["checks"].items() if c != "pf_171"), pf_171=q["checks"]["pf_171"],
               unseen_years=bool(c3), other_markets=bool(c4))
    verdict = "pass" if all(res.values()) and best != E.BASE else "fail"
    doc = dict(
        test_id=TEST_ID, run_date="2026-12-23", kind="backtest", market="BTC", symbol="BTCUSDm",
        strategy="Trend breakout H4 (BTC versions)", strategy_id="TRENDH4", version="v2", period="in_sample",
        data=dict(file=N.FILES["BTC"], to="2025-12-31"),
        costs=dict(swap="real: long 0.0230% of price per night (Mon-Thu x1, Fri x3), short 0",
                   spread="recorded SPREAD 2021+, 0.10% before", slippage_pct_per_side=0.01),
        script="backtests/btc_trend_v2.py",
        pass_bar=dict(text=L.PASS_BAR_TEXT[:6] + ["Profit factor 1.71 or more (0.10 above the current rules)",
                      "The one picked version also beats the current rules on unseen years 2021-2025 and on 5+ of 8 other markets"],
                      checks=CHECKS),
        fixed_settings=dict(tries_before=333, picked=E.vid(best), picked_checks=res, picked_blind=picks, blind=sw,
                            current_same_years=sr, other_markets=other, luck_best_pf=[round(float(x), 3) for x in luck],
                            note="btc=on in an id means: agree with ETH's trend"),
        grid={c: o for c, o in E.OPTIONS.items()}, verdict=verdict,
        summary=f"Picked: {label(best)}. PF {q['stats']['pf']:.2f}, {q['stats']['n']} trades, {q['stats']['tot_r']:+.1f}R. Checks: {res}.",
        next="New demo test on its own account, if Rudolph approves" if verdict == "pass" else "No new version; no second round",
        variations=[rows[E.vid(v)] for v in vs])
    print(res, verdict.upper(), "->", write_results(doc).name)


if __name__ == "__main__":
    main()
