"""Trend breakout on other coins, stage 1: the BTC bot's frozen rules, unchanged, on eight coins.

Plain English: takes the exact rules running on the Bitcoin demo bot and replays them on eight other coins,
to see whether the edge is real or only a Bitcoin fluke.

Plan (committed before the run): results/plans/2026-12-23_Coins_TrendH4_plan.md
Usage:
  python backtests/coin_data.py --out /tmp/coins
  python backtests/coins_trend_v1.py --coins /tmp/coins --exness /folder/with/BTCUSDm_csv --check    (data gate)
  python backtests/coins_trend_v1.py --coins /tmp/coins --exness /folder/with/BTCUSDm_csv            (stage 1)
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import niche_lib as L  # noqa: E402
import niche_ideas_v1 as N  # noqa: E402
from results_format import compute_stats, make_variation, write_results  # noqa: E402

COINS = ["ETH", "EOS", "XRP", "TRX", "ADA", "ETC", "NEO", "BNB"]
YEARS = range(2018, 2026)
RUNS = 1000
START = "2018-02-09"            # first Exness BTC bar
TEST_ID = "2026-12-23_COINS8_TRENDH4_v1"
CHECKS = dict(L.CHECK_LABELS, coins_5of8="5+ of 8 coins with PF >= 1.2")


def load_coin(folder, coin):
    z = np.load(Path(folder) / f"{coin}.npz")
    k = (z["t"] >= L.to_min(START)) & (z["t"] < L.to_min(L.HOLDOUT))
    c = z["c"][k]
    return L.M1("COIN", z["t"][k], z["o"][k], z["h"][k], z["l"][k], c, c * L.COSTS["COIN"]["spread_pct"] / 100)


def quality(m):
    """Simple data checks: impossible bars, missing minutes, longest hole, wildest 1-minute move."""
    bad = int(((m.h < np.maximum(m.o, m.c)) | (m.l > np.minimum(m.o, m.c)) | (m.l <= 0)).sum())
    gap = np.diff(m.t)
    move = np.abs(np.diff(np.log(m.c)))
    return dict(first=str(L.min_to_ts(m.t[0])), last=str(L.min_to_ts(m.t[-1])), bars=len(m.t), bad_bars=bad,
                missing_pct=round((1 - len(m.t) / (m.t[-1] - m.t[0] + 1)) * 100, 3),
                longest_gap_h=round(gap.max() / 60, 1), biggest_1m_move_pct=round((np.exp(move.max()) - 1) * 100, 1))


def frozen(m, coin):
    """n20_k4_sma200 trades, both the real side and its mirror. Same loop as niche_ideas_v1.test_trend."""
    B = N.h4_bars(m)
    O, H, Lo, C, T = B["O"], B["H"], B["L"], B["C"], B["T"]
    pc = np.r_[C[0], C[:-1]]
    tr = np.maximum(H - Lo, np.maximum(abs(H - pc), abs(Lo - pc)))
    atr = pd.Series(tr).rolling(20).mean().shift(1).values
    sma = pd.Series(C).rolling(200).mean().shift(1).values
    hh = pd.Series(H).rolling(20).max().shift(1).values
    ll = pd.Series(Lo).rolling(20).min().shift(1).values
    out, j = [], 220
    while j < len(O):
        if np.isnan(atr[j]) or T[j] % N.DAY == 1200:
            j += 1
            continue
        up = H[j] > hh[j] and C[j - 1] > sma[j]
        dn = Lo[j] < ll[j] and C[j - 1] < sma[j]
        if up == dn:
            j += 1
            continue
        side = 1 if up else -1
        fill = max(O[j], hh[j]) if up else min(O[j], ll[j])
        res = N.trend_sim(m, B, j, side, fill, atr, 4, False)
        flip = N.trend_sim(m, B, j, -side, fill, atr, 4, False)
        last = min(res["exit_bar"], len(T) - 1)
        out.append(dict(coin=coin, t=int(T[j]), t_exit=int(T[last]), date=N.dstr(T[j]), side=side, r=res["r"],
                        c_r=res["c_r"], s_r=res["s_r"], why=res["why"], r_flip=flip["r"]))
        j = max(res["exit_bar"], j) + 1
    return [t for t in out if t["date"] < L.HOLDOUT]


def basket(by_coin):
    w = 1 / len(by_coin)
    rows = [dict(t, **{k: t[k] * w for k in ("r", "c_r", "s_r", "r_flip")}) for ts in by_coin.values() for t in ts]
    return sorted(rows, key=lambda t: (t["t"], t["coin"]))


def drop(rows, key):
    return compute_stats([t["r"] for t in sorted(rows, key=lambda t: t[key])])["dd_r"]


def month_flip(rows, runs=RUNS, seed=12345):
    """Random direction, one coin toss per calendar month shared by every coin."""
    r, f = np.array([t["r"] for t in rows]), np.array([t["r_flip"] for t in rows])
    _, mon = np.unique([t["date"][:7] for t in rows], return_inverse=True)
    rng = np.random.default_rng(seed)
    pfs = [L.pf_of(np.where((rng.random(mon.max() + 1) < 0.5)[mon], r, f)) for _ in range(runs)]
    return float((L.pf_of(r) > np.array(pfs)).mean() * 100), float(np.median(pfs))


def judge(vid, label, rows, coins_ok=None):
    st, yrs = L.summarize(rows)
    st = dict(st, dd_r=max(st["dd_r"], drop(rows, "t_exit")))
    beat, med = month_flip(rows)
    long_tot = sum(t["r"] if t["side"] > 0 else t["r_flip"] for t in rows)
    checks, _, ny, n = L.judge(st, yrs, beat, st["tot_r"] > long_tot, list(YEARS))
    checks["coins_5of8"] = True if coins_ok is None else coins_ok >= 5
    if coins_ok is None:
        del checks["coins_5of8"]
    extra = dict(pf_cost_2x=round(L.pf_of([t["r"] - t["c_r"] - t["s_r"] for t in rows]), 3),
                 pf_no_swap=round(L.pf_of([t["r"] + t["s_r"] for t in rows]), 3),
                 pf_no_cost=round(L.pf_of([t["r"] + t["c_r"] + t["s_r"] for t in rows]), 3),
                 dd_exit_order=round(drop(rows, "t_exit"), 3), always_long_tot_r=round(long_tot, 2),
                 years_profitable=f"{ny}/{n}")
    for name, s in (("longs", 1), ("shorts", -1)):
        q = [t["r"] for t in rows if t["side"] == s]
        extra[name] = dict(n=len(q), pf=round(L.pf_of(q), 3), tot_r=round(sum(q), 2))
    if coins_ok is not None:
        extra["coins_with_pf_1.2"] = coins_ok
    tr = [[t["date"], t["side"], t["t"] % N.DAY, t["r"], t["why"]] for t in rows]
    return make_variation(vid, label, dict(lookback=20, trail_atr=4, filter="sma200"), tr, checks,
                          all(checks.values()), dict(kind="random direction, whole months flipped together", runs=RUNS,
                                                     pf_median=round(med, 3), beats_pct=round(beat, 1)), extra)


def data_check(folder, exness):
    """Gate: the frozen rules must find the same BTC trades on Binance as on Exness."""
    L.BTC_SWAP_MODE = "real_pct"
    ex = L.load_m1("BTC", Path(exness) / N.FILES["BTC"])
    k = ex.t < L.to_min(L.HOLDOUT)
    ex = L.M1("BTC", *(a[k] for a in (ex.t, ex.o, ex.h, ex.l, ex.c, ex.spr)))
    a, b = frozen(ex, "BTC"), frozen(load_coin(folder, "BTC"), "BTC")
    old = N.test_trend(ex, N.Period(), False, only_ids={"n20_k4_sma200"})[0]["trades"]
    same = len(old) == len(a) and all(abs(x["r"] - y["r"]) < 1e-9 for x, y in zip(old, a))
    print("this script = original backtest on Exness BTC:", same, len(a), "trades")
    ka, kb = {(t["t"], t["side"]) for t in a}, {(t["t"], t["side"]) for t in b}
    share = len(ka & kb) / len(ka) * 100
    for nm, x in (("Exness", a), ("Binance", b)):
        s = compute_stats([t["r"] for t in x])
        print(f"{nm:8} n={s['n']} PF={s['pf']:.2f} R={s['tot_r']:+.1f} DD={s['dd_r']:.1f}")
    print(f"Exness trades also on Binance: {len(ka & kb)}/{len(ka)} = {share:.1f}%  (gate 90%)",
          "PASS" if share >= 90 else "FAIL")
    miss = sorted(ka - kb)
    print("missing per year:", pd.Series([L.min_to_ts(t).year for t, _ in miss]).value_counts().sort_index().to_dict())
    near = sum(any(s2 == s and abs(t2 - t) <= 2880 for t2, s2 in kb) for t, s in miss)
    print(f"of the {len(miss)} missing, {near} have a same-side Binance trade within 2 days")
    for c in ["BTC"] + COINS:
        print(c, quality(load_coin(folder, c)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--coins", required=True)
    ap.add_argument("--exness", required=True)
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    if a.check:
        data_check(a.coins, a.exness)
        return
    by = {c: frozen(load_coin(a.coins, c), c) for c in COINS}
    singles = [judge(f"{c}_n20_k4_sma200", f"{c}: frozen BTC rules", by[c]) for c in COINS]
    ok = sum(v["stats"]["pf"] >= 1.2 for v in singles)
    rows = basket(by)
    bk = judge("BASKET8_n20_k4_sma200", "All 8 coins, 1/8 risk each: frozen BTC rules", rows, ok)
    failed = [k for k, v in bk["checks"].items() if not v]
    losing = [y for y in map(str, YEARS) if bk["years"].get(y, {}).get("tot_r", 0) <= 0]
    verdict = "pass" if not failed else "fail"
    near = failed == ["every_year"] and len(losing) == 1
    s = bk["stats"]
    doc = dict(
        test_id=TEST_ID, run_date="2026-12-23", kind="backtest", market="COINS8", symbol="+".join(COINS),
        strategy="Trend breakout H4 (other coins)", strategy_id="TRENDH4", version="v1", period="in_sample",
        data=dict(file="Binance public archive, spot 1m, USDT pairs", to="2025-12-31"),
        costs=dict(note="ASSUMED: 0.10% spread, 0.02% slippage per side, BTC's real swap (long 0.0230%/night, Fri x3)"),
        script="backtests/coins_trend_v1.py",
        pass_bar=dict(text=L.PASS_BAR_TEXT + ["At least 5 of the 8 coins with profit factor 1.2 or more on their own"],
                      checks=CHECKS),
        fixed_settings=dict(tries_before=285, note="8 new tries (one per coin); the basket row combines them"), grid={},
        verdict=verdict,
        summary=(f"Basket: {s['n']} trades, PF {s['pf']:.2f}, {s['tot_r']:+.1f}R, worst drop "
                 f"{max(s['dd_r'], bk['extra']['dd_exit_order']):.1f}R, losing years {losing}. {ok} of 8 coins reach PF 1.2. "
                 f"Failed checks: {failed or 'none'}."),
        next="Near miss: Rudolph decides" if near else ("Stage 2" if verdict == "pass" else "Stage 2 cancelled"),
        variations=[bk] + singles)
    path = write_results(doc)
    print(N.table(doc))
    for v in doc["variations"]:
        print(v["id"][:10], {y: round(q["tot_r"], 1) for y, q in v["years"].items()}, v["extra"]["longs"],
              v["extra"]["shorts"], "PF no cost", v["extra"]["pf_no_cost"], "DDexit", v["extra"]["dd_exit_order"],
              "alwayslong", v["extra"]["always_long_tot_r"])
    print(doc["summary"], "| near miss:", near, "->", path.name)


if __name__ == "__main__":
    main()
