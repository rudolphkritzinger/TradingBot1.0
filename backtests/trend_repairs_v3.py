"""Repairs for the high-scoring trend versions that failed: two coins together, an answer to falling years, a profit-taking rule.

Plain English: tries 16 versions, each fixing a known reason for failing, picks one, and tests it on years and on
eight coins that played no part in the choice.
Plan (committed before the run): results/plans/2026-12-23_Trend_Repairs_v3_plan.md. 2026 is never used.
Usage: python backtests/coin_data.py --out /tmp/coins --coins LTC,QTUM,IOTA,XLM,ICX,ONT,VET,LINK
       python backtests/trend_repairs_v3.py --coins /tmp/coins --exness /folder/with/BTCUSDm_csv
"""
from __future__ import annotations

import argparse
import sys
from multiprocessing import get_context
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import coins_trend_v1 as X  # noqa: E402
import eth_trend_v2 as E  # noqa: E402
import niche_ideas_v1 as N  # noqa: E402
import niche_lib as L  # noqa: E402
from results_format import compute_stats, make_variation, write_results  # noqa: E402

TEST_ID = "2026-12-23_BTCETH_TRENDH4_v3"
PAIR = ["BTC", "ETH"]
FRESH = ["LTC", "QTUM", "IOTA", "XLM", "ICX", "ONT", "VET", "LINK"]
YEARS = range(2018, 2026)
BASES = dict(current=dict(E.BASE), touch=dict(E.BASE, n=30, k=6, sides="long"),
             close=dict(E.BASE, n=30, k=6, sides="long", entry="close"), quiet=dict(E.BASE, quiet="third", first=3))
NAMES = dict(current="Current rules", touch="30 bars, trail 6, longs", close="30 bars, trail 6, longs, after the close",
             quiet="Quietest third, first stop 3 ATR", shorts="half-size shorts", slow="above 200-day average", bank="half off at +3R")
VS = [(b, f, k) for b in BASES for f in (("none", "shorts", "slow") if b in ("touch", "close") else ("none",)) for k in ("no", "yes")]
CUR = VS[0]
CHECKS = dict(L.CHECK_LABELS, beats_long="Beats always-long (two-sided versions)", clearly_better="PF 0.10 above the current rules")
MK: dict = {}                   # filled before the workers start, so they share it


def vid(v):
    return f"{v[0]}_{v[1]}_bank{v[2]}"


def label(v):
    return ", ".join([NAMES[v[0]]] + [NAMES[x] for x in v[1:2] if x != "none"] + ([NAMES["bank"]] if v[2] == "yes" else []))


def add_slow(mk, folder, coin):
    """Per 4-hour bar: was the last completed daily close above its own 200-day average?"""
    z = np.load(Path(folder) / f"{coin}.npz")
    keep = z["t"] < L.to_min(L.HOLDOUT)
    day = pd.Series(z["c"][keep]).groupby(z["t"][keep] // 1440).last()
    up = (day > day.rolling(200).mean()).shift(1, fill_value=False)
    mk.slow = up.reindex(mk.B["T"] // 1440).fillna(False).to_numpy(bool)
    return mk


def sim(mk, j, side, fill, p, bank):
    res = N.trend_sim(mk.m, mk.B, j, side, fill, mk.atr, p["k"], False, p["first"])
    if bank == "no":
        return res
    risk = p["first"] * mk.atr[j]
    goal = fill + side * 3 * risk
    a, b = j + 1, min(res["exit_bar"], len(mk.B["O"]))
    hit = np.flatnonzero(mk.B["H"][a:b] >= goal if side > 0 else mk.B["L"][a:b] <= goal)
    if not len(hit):
        return res
    q = a + int(hit[0])
    px = max(goal, mk.B["O"][q]) if side > 0 else min(goal, mk.B["O"][q])
    i1 = min(mk.m.idx(mk.B["T"][q] + 120), len(mk.m.t) - 1)
    cs, sw = L.m1_cost(mk.m, mk.B["i1"][j], i1, side)
    half = ((px - fill) * side - cs - sw) / risk
    return dict(res, r=(res["r"] + half) / 2, c_r=(res["c_r"] + cs / risk) / 2, s_r=(res["s_r"] + sw / risk) / 2,
                why="half at 3R, " + res["why"])


def run(coin, v, w=1.0):
    """Trades of one version on one coin, each risking w (a half-size short risks w/2)."""
    mk, (base, falling, bank) = MK[coin], v
    p = dict(BASES[base])
    if falling == "shorts":
        p["sides"] = "both"
    size = {1: w, -1: w / 2 if falling == "shorts" else w}
    T, out, j = mk.B["T"], [], 220
    while j < len(T):
        hit = None if np.isnan(mk.atr[j]) or T[j] % N.DAY == 1200 else mk.entry(j, p)
        if hit is None or (falling == "slow" and not mk.slow[j]):
            j += 1
            continue
        side, fill = hit
        res, flip = sim(mk, j, side, fill, p, bank), sim(mk, j, -side, fill, p, bank)
        out.append(dict(coin=coin, t=int(T[j]), t_exit=int(T[min(res["exit_bar"], len(T) - 1)]), date=N.dstr(T[j]), side=side,
                        r=res["r"] * size[side], c_r=res["c_r"] * size[side], s_r=res["s_r"] * size[side], why=res["why"],
                        r_flip=flip["r"] * size[-side], r_long=(res if side > 0 else flip)["r"] * w))
        j = max(res["exit_bar"], j) + 1
    return out


def pair(v):
    return sorted(run("BTC", v, 0.5) + run("ETH", v, 0.5), key=lambda t: (t["t"], t["coin"]))


def worst(ts):
    return max(X.drop(ts, "t"), X.drop(ts, "t_exit")) if ts else 0.0


def random_longs(v, counts, runs=1000):
    p, rng, parts = BASES[v[0]], np.random.default_rng(7), []
    for c, n in counts.items():
        mk = MK[c]
        T = mk.B["T"]
        ok = [j for j in range(220, len(T) - 1) if T[j] % N.DAY != 1200]
        pool = np.array([sim(mk, j, 1, mk.B["O"][j], p, v[2])["r"] for j in rng.choice(ok, 2000)])
        parts.append(pool[rng.integers(0, len(pool), (runs, n))])
    return np.array([L.pf_of(x) for x in np.concatenate(parts, axis=1)])


def one(v):
    ts = pair(v)
    st, yrs = L.summarize(ts)
    st = dict(st, dd_r=worst(ts))
    if all(t["side"] > 0 for t in ts):
        rp = random_longs(v, {c: sum(t["coin"] == c for t in ts) for c in PAIR})
        beat, med, long_ok = float((st["pf"] > rp).mean() * 100), float(np.median(rp)), None
        kind = "random long entry times, same exits"
    else:
        beat, med = X.month_flip(ts)
        long_ok, kind = st["tot_r"] > sum(t["r_long"] for t in ts), "random direction, whole months flipped together"
    checks, _, ny, n = L.judge(st, yrs, beat, long_ok, list(YEARS))
    r = np.sort([t["r"] for t in ts])[::-1]
    extra = dict(worst_drop=round(st["dd_r"], 2), years_profitable=f"{ny}/{n}", top10_r=round(float(r[:10].sum()), 1),
                 pf_cost_2x=round(float(L.pf_of([t["r"] - t["c_r"] - t["s_r"] for t in ts])), 3),
                 pf_no_swap=round(float(L.pf_of([t["r"] + t["s_r"] for t in ts])), 3),
                 pf_without_top5=round(float(L.pf_of(r[5:])), 3), pf_2022_25=round(float(E.pf(ts, range(2022, 2026))), 3))
    rows = [[t["date"], t["side"], t["t"] % N.DAY, t["r"], f"{t['coin']} {t['why']}"] for t in ts]
    return ts, (st, yrs, rows, checks, dict(kind=kind, runs=1000, pf_median=round(med, 3), beats_pct=round(beat, 1)), extra)


def neighbours(v):
    out = []
    for w in VS:
        diff = [i for i in range(3) if v[i] != w[i]]
        if len(diff) == 1 and (diff[0] or {v[0], w[0]} == {"touch", "close"}):
            out.append(w)
    return out


def score(v, tr, years=None):
    return round(float(np.median([E.pf(tr[w], years) for w in [v] + neighbours(v)])), 6)


def clears(v, tr, years):
    """The fixed bar on three training years. Random is only judged on the full period."""
    ts = [t for t in tr[v] if int(t["date"][:4]) in years]
    st, yrs = L.summarize(ts) if ts else (dict(pf=0), {})
    return (len(ts) >= 57 and st["pf"] >= 1.2 and all(yrs.get(str(y), {}).get("tot_r", 0) > 0 for y in years) and worst(ts) <= 15)


def pick(tr, ok, years=None):
    return max([v for v in VS if ok(v)] or VS, key=lambda v: (score(v, tr, years), -VS.index(v)))


def fresh(args):
    return args, run(args[0], args[1])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--coins", required=True)
    ap.add_argument("--exness", required=True)
    a = ap.parse_args()
    L.BTC_SWAP_MODE = "real_pct"
    ex = L.load_m1("BTC", Path(a.exness) / N.FILES["BTC"])
    k = ex.t < L.to_min(L.HOLDOUT)
    MK["BTC"] = E.Market(L.M1("BTC", *(q[k] for q in (ex.t, ex.o, ex.h, ex.l, ex.c, ex.spr))))
    for c in ["ETH"] + FRESH:
        MK[c] = E.Market(X.load_coin(a.coins, c))
    for c in MK:
        add_slow(MK[c], a.coins, c)
    for c in PAIR:              # the yardstick must be the demo bot's rules, trade for trade
        old = X.frozen(MK[c].m, c)
        assert [(t["t"], round(t["r"], 9)) for t in old] == [(t["t"], round(t["r"], 9)) for t in run(c, CUR)], c
    ctx = get_context("fork")
    with ctx.Pool() as pool:
        got = pool.map(one, VS, chunksize=1)
    tr = {v: g[0] for v, g in zip(VS, got)}
    cur_pf = E.pf(tr[CUR])
    rows = {}
    for v, (_, (st, yrs, tl, checks, base, extra)) in zip(VS, got):
        fixed = all(checks.values())
        checks["clearly_better"] = bool(st["pf"] >= cur_pf + 0.10)
        rows[v] = make_variation(vid(v), label(v), dict(base=v[0], falling_years=v[1], half_off_at_3r=v[2]), tl, checks,
                                 all(checks.values()), base, dict(extra, clears_fixed_bar=fixed))
        print(f"{label(v)[:66]:<66} n={st['n']:>4} PF={st['pf']:.2f} R={st['tot_r']:>+6.1f} DD={extra['worst_drop']:>4.1f} "
              f"rnd={base['beats_pct']:>5.1f} nb={score(v, tr):.2f} 2x={extra['pf_cost_2x']:.2f} no5={extra['pf_without_top5']:.2f} "
              f"22-25={extra['pf_2022_25']:.2f} {[round(yrs.get(str(y), {}).get('tot_r', 0), 1) for y in YEARS]} "
              f"miss={[c for c, o in checks.items() if not o]}")
    best = pick(tr, lambda v: rows[v]["extra"]["clears_fixed_bar"])
    print("\nPICK:", label(best), "| versions that clear the fixed bar:", [label(v) for v in VS if rows[v]["extra"]["clears_fixed_bar"]])

    wf, ref, picks = [], [], {}
    for y in range(2021, 2026):
        tr_y = range(y - 3, y)
        b = pick(tr, lambda v: clears(v, tr, tr_y), tr_y)
        picks[y] = label(b)
        wf += [t for t in tr[b] if t["date"][:4] == str(y)]
        ref += [t for t in tr[CUR] if t["date"][:4] == str(y)]
    per = {y: [round(float(sum(t["r"] for t in x if t["date"][:4] == str(y))), 1) for x in (wf, ref)] for y in picks}
    sw, sr = (compute_stats([t["r"] for t in x]) for x in (wf, ref))
    good = sum(p[0] > 0 for p in per.values())
    c3 = good >= 3 and sw["pf"] >= 1.2 and sw["pf"] > sr["pf"] and sw["tot_r"] > sr["tot_r"]
    print("\nCheck 3:", picks, "\n[blind, current]", per, "\nblind", sw, "\ncurrent", sr, "PASS" if c3 else "FAIL")

    with ctx.Pool() as pool:
        fr = dict(pool.map(fresh, [(c, v) for c in FRESH for v in {CUR, best}], chunksize=1))
    other = {c: dict(current_pf=round(float(E.pf(fr[c, CUR])), 3), new_pf=round(float(E.pf(fr[c, best])), 3), current_n=len(fr[c, CUR]),
                     new_n=len(fr[c, best]), current_r=round(float(sum(t["r"] for t in fr[c, CUR])), 1),
                     new_r=round(float(sum(t["r"] for t in fr[c, best])), 1)) for c in FRESH}
    allp = {nm: compute_stats([t["r"] / 8 for t in sorted((t for c in FRESH for t in fr[c, v]), key=lambda t: t["t"])])
            for nm, v in (("current", CUR), ("new", best))}
    better = sum(q["new_pf"] > q["current_pf"] for q in other.values())
    c4 = better >= 5 and allp["new"]["pf"] >= 1.2
    print("\nCheck 4:")
    for c, q in other.items():
        print(" ", c, q)
    print("  all eight at 1/8 risk:", allp, better, "of 8", "PASS" if c4 else "FAIL")
    for nm, v in (("current", CUR), ("new", best)):
        print("  fresh coins by year,", nm, {y: round(float(sum(t["r"] / 8 for c in FRESH for t in fr[c, v] if t["date"][:4] == str(y))), 1) for y in YEARS})

    v_old = E.vid
    E.vid = vid                 # reuse the luck estimate with this file's versions
    luck, edges, _ = E.luck_of_best(VS, {vid(v): tr[v] for v in VS})
    E.vid = v_old
    print(f"\nLuck: best of {len(VS)} would reach PF {luck[0]:.2f} (typical), {luck[1]:.2f} (1 in 20)")
    q = rows[best]
    res = dict(fixed_bar=q["extra"]["clears_fixed_bar"], clearly_better=q["checks"]["clearly_better"], unseen_years=bool(c3), fresh_coins=bool(c4))
    verdict = "pass" if all(res.values()) and best != CUR else "fail"
    doc = dict(
        test_id=TEST_ID, run_date="2026-12-23", kind="backtest", market="BTC+ETH", symbol="BTCUSDm + ETHUSDT (Binance)",
        strategy="Trend breakout H4 (repairs)", strategy_id="TRENDH4", version="v3", period="in_sample",
        data=dict(file=N.FILES["BTC"] + " + Binance public archive", to="2025-12-31"),
        costs=dict(note="BTC: Exness recorded spread, real swap. ETH: ASSUMED 0.10% spread, 0.02% slippage per side, BTC's swap"),
        script="backtests/trend_repairs_v3.py",
        pass_bar=dict(text=L.PASS_BAR_TEXT[:6] + ["Profit factor at least 0.10 above the current rules on the same two coins",
                      "The one picked version also beats the current rules on unseen years 2021-2025, and on 5+ of 8 never-used coins with PF 1.2 "
                      "for the eight together"], checks=CHECKS),
        fixed_settings=dict(tries_before=373, risk="0.5R per trade on each coin", picked=vid(best), picked_checks=res, picked_blind=picks, blind=sw,
                            current_same_years=sr, fresh_coins=other, fresh_together=allp, luck_best_pf=[round(float(x), 3) for x in luck]),
        grid=dict(base=list(BASES), falling_years=["none", "shorts", "slow"], half_off_at_3r=["no", "yes"]), verdict=verdict,
        summary=f"Picked: {label(best)}. PF {q['stats']['pf']:.2f}, {q['stats']['n']} trades, {q['stats']['tot_r']:+.1f}R. Checks: {res}.",
        next="Own demo account, if Rudolph approves" if verdict == "pass" else "Trend repairs stop; the demo decides",
        variations=[rows[v] for v in VS])
    print(res, verdict.upper(), "->", write_results(doc).name)


if __name__ == "__main__":
    main()
