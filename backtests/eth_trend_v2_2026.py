"""The one 2026 check of the frozen ETH trend version, on seven coins. Refuses to run twice.

Plain English: takes the version picked on 2018-2025, changes nothing, and asks whether it made money in 2026.
Plan (committed before any download): results/plans/2026-12-23_ETH_TrendH4_v2_2026_check_plan.md
Usage: python backtests/eth_trend_v2_2026.py --coins /tmp/coins --new /tmp/coins2026 [--download]
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import json
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import coin_data as D  # noqa: E402
import coins_trend_v1 as X  # noqa: E402
import eth_trend_v2 as E  # noqa: E402
import niche_ideas_v1 as N  # noqa: E402
import niche_lib as L  # noqa: E402
from results_format import compute_stats  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
LOG = ROOT / "results" / "holdout_log.json"
COINS = ["ETH", "XRP", "TRX", "ADA", "ETC", "NEO", "BNB"]
FROZEN = dict(E.BASE, n=30, k=6, sides="long")
NAME = "Frozen ETH v2: breakout 30 H4 bars, trail 6 ATR, longs only, filter sma200"


def download(out):
    out.mkdir(parents=True, exist_ok=True)
    with cf.ThreadPoolExecutor(16) as pool:
        for c in COINS:
            x = D.get(f"{D.BASE}?prefix=data/spot/monthly/klines/{c}USDT/1m/").decode()
            ms = [m for m in sorted(re.findall(r"1m-(\d{4}-\d\d)\.zip</Key>", x)) if m > D.LAST]
            parts = list(pool.map(lambda ym: D.month(c, ym), ms))
            t, px = np.concatenate([p[0] for p in parts]), np.concatenate([p[1] for p in parts])
            np.savez(out / f"{c}.npz", t=t, o=px[:, 0], h=px[:, 1], l=px[:, 2], c=px[:, 3])
            print(c, ms[0], "to", ms[-1], len(t), "bars")


def load(coins, new, c):
    a = X.load_coin(coins, c)
    z = np.load(new / f"{c}.npz")
    o, h, lo, cl = (np.r_[getattr(a, k), z[k]] for k in "ohlc")
    m = L.M1("COIN", np.r_[a.t, z["t"]], o, h, lo, cl, cl * L.COSTS["COIN"]["spread_pct"] / 100)
    assert (np.diff(m.t) > 0).all()
    return m


def line(name, ts):
    if not ts:
        return f"{name:<22} no trades"
    s = compute_stats([t["r"] for t in ts])
    return f"{name:<22} n={s['n']:>4} win={s['win']:>5.1f}% PF={s['pf']:.2f} R={s['tot_r']:>+6.1f} DD={s['dd_r']:.1f}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--coins", required=True)
    ap.add_argument("--new", required=True)
    ap.add_argument("--download", action="store_true")
    a = ap.parse_args()
    log = json.loads(LOG.read_text())
    if any(u.get("test_id") == E.TEST_ID for u in log["uses"]):
        sys.exit("Already used once. No second try.")
    new = Path(a.new)
    if a.download:
        download(new)
        return
    L.BTC_SWAP_MODE = "real_pct"
    saved = next(v for v in json.loads((ROOT / "results" / "runs" / f"{E.TEST_ID}.json").read_text())["variations"]
                 if v["id"] == E.vid(FROZEN))
    pool, cur, rnd, rng = [], [], [], np.random.default_rng(7)
    for c in COINS:
        m = load(a.coins, new, c)
        mk = E.Market(m)
        q = X.quality(L.M1("COIN", *(getattr(m, k)[m.t >= L.to_min(L.HOLDOUT)] for k in ("t", "o", "h", "l", "c", "spr"))))
        full = mk.run(FROZEN)
        if c == "ETH":          # the rules must still give the saved 2018-2025 trades (up to those open at year end)
            x = [(t["date"], t["r"]) for t in full if t["date"] < "2025-11"]
            y = [(t[0], t[3]) for t in saved["trades"] if t[0] < "2025-11"]      # saved R has 4 decimals
            assert [i[0] for i in x] == [i[0] for i in y] and np.allclose([i[1] for i in x], [i[1] for i in y], atol=1e-4)
        ts = [dict(t, coin=c) for t in full if t["date"] >= L.HOLDOUT]
        cs = [dict(t, coin=c) for t in mk.run(E.BASE) if t["date"] >= L.HOLDOUT]
        T = mk.B["T"]
        ok = [j for j in range(220, len(T) - 1) if T[j] % N.DAY != 1200 and T[j] >= L.to_min(L.HOLDOUT)]
        if ts:
            r = np.array([N.trend_sim(m, mk.B, j, 1, mk.B["O"][j], mk.atr, 6, False, 2)["r"] for j in ok])
            rnd.append(r[rng.integers(0, len(r), (1000, len(ts)))])
        px = m.c[m.t >= L.to_min(L.HOLDOUT)]
        print(line(c, ts), "|", line("current rules", cs), f"| price {(px[-1] / px[0] - 1) * 100:+.0f}%", q)
        pool += ts
        cur += cs
    pool.sort(key=lambda t: t["t"])
    cur.sort(key=lambda t: t["t"])
    r = np.array([t["r"] for t in pool])
    s = compute_stats(r)
    dd = max(s["dd_r"], X.drop(pool, "t_exit"))
    ok = bool(s["tot_r"] > 0 and s["pf"] >= 1.1)
    sims = np.concatenate(rnd, axis=1)
    rp = np.array([L.pf_of(x) for x in sims])
    still = [t for t in pool if t["why"] == "end"]
    print("\n" + line("ALL SEVEN", pool), f"worst drop {dd:.1f}", "PASS" if ok else "FAIL")
    print(line("current rules, all", cur))
    print("double cost PF", round(L.pf_of([t["r"] - t["c_r"] - t["s_r"] for t in pool]), 2), "| without best trade PF",
          round(L.pf_of(np.sort(r)[:-1]), 2), "| best trades", [(t["coin"], t["date"], round(t["r"], 1)) for t in
                                                                sorted(pool, key=lambda t: -t["r"])[:5]])
    print("open at end:", [(t["coin"], t["date"], round(t["r"], 1)) for t in still], "| PF without them",
          round(L.pf_of([t["r"] for t in pool if t["why"] != "end"]), 2))
    print(f"random long entries: middle PF {np.median(rp):.2f}, beats {(s['pf'] > rp).mean() * 100:.0f}% of 1,000")
    print("R by month", {k: round(sum(t["r"] for t in pool if t["date"][:7] == k), 1) for k in sorted({t["date"][:7] for t in pool})})
    log["uses"].append(dict(
        date="2026-12-23", kind="formal", strategy_id="TRENDH4", market="+".join(COINS), test_id=E.TEST_ID, settings=NAME,
        n=s["n"], pf=s["pf"], tot_r=s["tot_r"], dd_r=round(dd, 3), win=s["win"], passed=ok,
        note="Formal, once, frozen settings, seven coins added together at 1R per trade, Binance prices, assumed costs. Bar: total above 0 "
             "and PF >= 1.1. Approved by Rudolph 2026-12-23 14:43 UTC as an override, because the version missed the fixed bar."))
    LOG.write_text(json.dumps(log, indent=1, ensure_ascii=False))
    keep = ("coin", "date", "t", "t_exit", "r", "c_r", "s_r", "why")
    (ROOT / "results" / "2026-12-23_ETH_TrendH4_v2_2026_trades.json").write_text(json.dumps(
        [{k: (round(t[k], 4) if isinstance(t[k], float) else t[k]) for k in keep} for t in pool], indent=0))


if __name__ == "__main__":
    main()
