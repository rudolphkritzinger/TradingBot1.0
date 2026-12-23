"""Why did the BTC bot's rules score 1.79 on ETH, and what does the picked new version really change?

Plain English: takes trades from saved results files and pulls the score apart: which trades, which side, how much is
the market and how much is the rule. No new settings are tested.

Usage: python research/eth_deep_dive.py --coins /tmp/coins
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backtests"))
import coins_trend_v1 as X  # noqa: E402
import eth_trend_v2 as E  # noqa: E402
import niche_lib as L  # noqa: E402


def months_interval(trades, runs=2000):
    """90% range of PF when whole months are resampled."""
    ms = sorted({t[0][:7] for t in trades})
    w = np.array([sum(t[3] for t in trades if t[0][:7] == m and t[3] > 0) for m in ms])
    g = np.array([-sum(t[3] for t in trades if t[0][:7] == m and t[3] <= 0) for m in ms])
    k = np.random.default_rng(5).integers(0, len(ms), (runs, len(ms)))
    return np.percentile(w[k].sum(1) / g[k].sum(1), [5, 95]).round(2).tolist()


def describe(name, ts):
    r = np.array([t[3] for t in ts])
    s = np.sort(r)[::-1]
    print(f"\n{name}: {len(r)} trades, PF {L.pf_of(r):.2f}, {r.sum():+.1f}R, winners {(r > 0).mean() * 100:.0f}%, "
          f"average win {r[r > 0].mean():.2f}R, average loss {r[r <= 0].mean():.2f}R")
    print(f"  PF 90% range {months_interval(ts)}; top trade {s[0]:+.1f}R, top 10 {s[:10].sum():+.1f}R; "
          f"PF without the top trade {L.pf_of(s[1:]):.2f}, without the top 5 {L.pf_of(s[5:]):.2f}")
    for nm, side in (("longs", 1), ("shorts", -1)):
        q = [t[3] for t in ts if t[1] == side]
        if q:
            print(f"  {nm}: {len(q)} trades, PF {L.pf_of(q):.2f}, {sum(q):+.1f}R")
    print("  years", {y: round(sum(t[3] for t in ts if t[0][:4] == str(y)), 1) for y in E.YEARS})


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--coins", required=True)
    a = ap.parse_args()
    runs = ROOT / "results" / "runs"
    coins = json.load(open(runs / f"{X.TEST_ID}.json"))
    new = json.load(open(runs / f"{E.TEST_ID}.json"))
    print("Current rules per coin: PF, the PF of random direction with the same exits, trades of 8R or more")
    pts = []
    for v in coins["variations"][1:]:
        r = [t[3] for t in v["trades"]]
        pts.append((v["stats"]["pf"], v["baseline"]["pf_median"]))
        print(f"  {v['id'][:3]} {v['stats']['pf']:.2f}  {v['baseline']['pf_median']:.2f}  {sum(x >= 8 for x in r)}")
    print(f"  correlation of the two PFs across coins: {np.corrcoef(np.array(pts).T)[0, 1]:.2f}")
    by = {v["id"]: v for v in new["variations"]}
    cur, pick = by[E.vid(E.BASE)], by[new["fixed_settings"]["picked"]]
    for nm, v in (("Current rules", cur), ("Picked version", pick)):
        describe(nm, v["trades"])
        print("  random baseline PF", v["baseline"]["pf_median"], "| profit per R of worst drop",
              round(v["stats"]["tot_r"] / v["extra"]["worst_drop"], 1))
    L.BTC_SWAP_MODE = "real_pct"
    m = X.load_coin(a.coins, "ETH")
    print(f"\nETH price {m.c[0]:.0f} to {m.c[-1]:.0f} over the test period")
    y = {}
    for t, c in zip(m.t[::1440], m.c[::1440]):
        y.setdefault(L.min_to_ts(t).year, []).append(c)
    print("ETH change per year, %:", {k: round((v[-1] / v[0] - 1) * 100) for k, v in y.items()})
    grid = [v for v in new["variations"] if v["params"]["quiet"] == "off" and v["params"]["first"] == 2 and v["params"]["btc"] == "off"]
    for key in ("n", "k", "entry", "sides"):
        print(f"Grid A median PF by {key}:", {o: round(float(np.median([v['stats']['pf'] for v in grid if v['params'][key] == o])), 2)
                                             for o in E.OPTIONS[key]})
    gb = [v for v in new["variations"] if all(v["params"][c] == E.BASE[c] for c in ("n", "k", "entry", "sides"))]
    for key in ("quiet", "first", "btc"):
        print(f"Grid B median PF by {key}:", {o: round(float(np.median([v['stats']['pf'] for v in gb if v['params'][key] == o])), 2)
                                             for o in E.OPTIONS[key]})


if __name__ == "__main__":
    main()
