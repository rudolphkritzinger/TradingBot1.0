"""BTC trend breakout H4 v1b: the T1 test from niche_ideas_v1 re-run with the real BTCUSDm swap.

Plan (committed before the run): results/plans/2026-12-15_BTC_TrendH4_v1b_plan.md
Usage:
  python backtests/btc_trend_v1b.py --data /path/to/data              (in-sample, writes the v1b results file)
  python backtests/btc_trend_v1b.py --data /path/to/data --holdout    (2026, frozen n20_k4_sma200 only, once)
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import niche_lib as L  # noqa: E402
import niche_ideas_v1 as N  # noqa: E402

FROZEN = "n20_k4_sma200"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--holdout", action="store_true")
    a = ap.parse_args()
    N.DATA = Path(a.data)
    btc = L.load_m1("BTC", N.DATA / N.FILES["BTC"])
    if a.holdout:
        L.BTC_SWAP_MODE = "real_pct"
        v = N.test_trend(btc, N.Period(holdout=True), False, only_ids={FROZEN})[0]
        st, yrs = L.summarize(v["trades"])
        ok = st["tot_r"] > 0 and st["pf"] >= 1.1
        print("HOLDOUT 2026", FROZEN, st, "PASS" if ok else "FAIL")
        log = Path(__file__).resolve().parents[1] / "results" / "holdout_log.json"
        j = json.loads(log.read_text())
        j["uses"].append(dict(date="2026-12-15", kind="formal", strategy_id="TRENDH4", market="BTC",
                              test_id="2026-12-15_BTC_TRENDH4_v1b", settings=v["label"] + ", real swap",
                              n=st["n"], pf=st["pf"], tot_r=st["tot_r"], dd_r=st["dd_r"], win=st["win"],
                              passed=bool(ok),
                              note="Formal, once, frozen settings. Bar: 2026 profitable and PF >= 1.1. Approved by "
                                   "Rudolph 2026-12-15 13:21 UTC if v1b cleared every check except 2022."))
        log.write_text(json.dumps(j, indent=1))
        return
    results = {}
    for mode in ("real_usd", "real_pct"):
        L.BTC_SWAP_MODE = mode
        results[mode] = N.test_trend(btc, N.Period(), False)
    stress = {v["id"]: L.pf_of([t["r"] for t in v["trades"]]) for v in results["real_usd"]}
    vars_ = results["real_pct"]
    N.TESTS["T1b"] = dict(N.TESTS["T1"])
    N.TESTS["T1b"]["sid"] = "TRENDH4"
    doc_vars = [N.evaluate(v, range(2018, 2026), L.SEEDS) for v in vars_]
    for dv in doc_vars:
        dv["extra"]["pf_fixed_usd_swap"] = round(stress[dv["id"]], 3)
    npass = sum(v["passed"] for v in doc_vars)
    fz = [v for v in doc_vars if v["id"] == FROZEN][0]
    losing = [y for y, s in fz["years"].items() if s["tot_r"] <= 0]
    others = {k: v for k, v in fz["checks"].items() if k != "every_year"}
    gate = all(others.values()) and losing == ["2022"]
    doc = dict(
        test_id="2026-12-15_BTC_TRENDH4_v1b", run_date="2026-12-15", kind="backtest", market="BTC", symbol="BTCUSDm",
        strategy="Trend breakout H4 (real swap)", strategy_id="TRENDH4", version="v1b", period="in_sample",
        data=dict(file=N.FILES["BTC"], to="2025-12-31"),
        costs=dict(swap="real: long 0.0230% of price per night (Mon-Thu x1, Fri x3), short 0",
                   spread="recorded SPREAD 2021+, 0.10% before", slippage_pct_per_side=0.01),
        script="backtests/btc_trend_v1b.py", pass_bar=dict(text=L.PASS_BAR_TEXT, checks=L.CHECK_LABELS),
        fixed_settings=dict(tries_before=286, note="same 18 settings as v1 T1; corrected costs only"), grid={},
        verdict="pass" if npass else "fail",
        summary=(f"{npass} of 18 passed. Frozen {FROZEN}: {fz['stats']['n']} trades, PF {fz['stats']['pf']:.2f}, "
                 f"{fz['stats']['tot_r']:+.1f}R, DD {fz['stats']['dd_r']:.1f}R, losing years {losing}. "
                 f"Gate to 2026: {'OPEN' if gate else 'CLOSED'}."),
        next="2026 hold-out once" if gate else "No hold-out", variations=doc_vars)
    path = N.write_results(doc)
    print(N.table(doc))
    print(doc["summary"], "->", path.name)
    print("stress PF (fixed USD swap):", {k: round(v, 2) for k, v in stress.items()})


if __name__ == "__main__":
    main()
