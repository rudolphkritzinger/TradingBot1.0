"""Two luck comparisons that past results never saved, needed only to grade them. No new version is tested; 2026 is not used.

    python research/grade_extra_checks.py --btc FOLDER_WITH_BTC_CSV     demo-bot rules, only the blind-picked years 2021-2025
    python research/grade_extra_checks.py --nasdaq FOLDER [--fetch]     plain Nasdaq above its 200-day average

Same random methods as the original tests: random direction (200 runs) for Bitcoin, the calendar slid to a random date
(1,000 runs) for the Nasdaq. Why: results/2026-12-23_Three_Grades_regrade.md.
"""
import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backtests"))


def btc(folder):
    import niche_ideas_v1 as N
    import niche_lib as L
    L.BTC_SWAP_MODE = "real_pct"
    m = L.load_m1("BTC", folder / N.FILES["BTC"])
    v = N.test_trend(m, N.Period(), False, only_ids={"n20_k4_sma200"})[0]
    print("check, 2018-2025:", L.compute_stats([t["r"] for t in v["trades"]]))
    tr = [t for t in v["trades"] if "2021" <= t["date"][:4] <= "2025"]
    r, flip = [t["r"] for t in tr], [t["r_flip"] for t in tr]
    beat, med = L.beats_flip(r, flip)
    longs = sum(t["r"] if t["side"] > 0 else t["r_flip"] for t in tr)
    print("2021-2025:", L.compute_stats(r))
    print(f"beats {beat:.1f}% of random directions (their middle PF {med:.2f}); always long {longs:+.1f}R")


def nasdaq(folder, fetch):
    import nasdaq3x_trend_v1 as T
    folder.mkdir(parents=True, exist_ok=True)
    if fetch:
        T.fetch(folder)
    n, _ = T.load(folder)
    i0 = n.index.searchsorted(pd.Timestamp("1986-10-01"))
    cash = (n.ff - T.CASH_CUT * n.days / 365).clip(lower=0).to_numpy()[i0:]
    on = T.signal(n.price, 200, 0.0)

    def account(o):
        w = T.weights(n, o, "3x", 2)[i0:]            # "3x" here only means "all in or all out"; the return below is the plain index
        return T.stats(T.run(w, n.tr.to_numpy()[i0:], cash)[0], n.index[i0:])

    real, live = account(on), on[i0 - 2:]
    rng, luck = np.random.default_rng(7), []
    for k in rng.integers(T.YEAR, len(live) - T.YEAR, T.RUNS):
        o = on.copy()
        o[i0 - 2:] = np.roll(live, k)
        luck.append(account(o))
    print("check:", {k: real[k] for k in ("cagr", "dd", "mar")})
    for key, name in (("mar", "return for risk"), ("cagr", "growth a year")):
        x = np.array([q[key] for q in luck])
        print(f"{name}: beats {100 * (x < real[key]).mean():.1f}% of {len(x)} random calendars (their middle {np.median(x):.2f})")
    print("profitable years:", sum(y > 0 for y in real["years"].values()), "of", len(real["years"]))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--btc", type=Path)
    ap.add_argument("--nasdaq", type=Path)
    ap.add_argument("--fetch", action="store_true")
    a = ap.parse_args()
    if a.btc:
        btc(a.btc)
    if a.nasdaq:
        nasdaq(a.nasdaq, a.fetch)
