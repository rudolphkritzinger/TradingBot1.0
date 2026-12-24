"""Bitcoin Mondays, refining round (v2). Plan: results/plans/2026-12-24_BTC_Mondays_v2_plan.md

Plain English: if Bitcoin rose over the weekend, buy late on Sunday and sell 24 hours later; if it fell, do the opposite. Twelve
versions are tried on Bitcoin, one is picked by a rule written beforehand, and only that one is run on 16 other coins.

Usage (DIR holds BTC.npz and the other coins from backtests/coin_data.py; CSV is the Exness BTCUSDm 1-minute export):
    python backtests/btc_mondays_v2.py --gate DIR CSV                # reproduces v1?
    python backtests/btc_mondays_v2.py --refine DIR CSV [--save]     # step 1: 12 versions on Bitcoin 2018-2025
    python backtests/btc_mondays_v2.py --check DIR VERSION_ID        # step 2, once: 16 other coins
"""
from __future__ import annotations

import itertools
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import niche_lib as L  # noqa: E402
from results_format import compute_stats, make_variation, write_results  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
TEST_ID = "2026-12-24_BTC_MONDAYS_v2"
HOUR, DAY = 60, 1440
START, END = "2018-03-05", "2026-01-01"
LOOK, HOLD, RUNS = 51 * HOUR, 24 * HOUR, 2000            # Friday 20:00 to Sunday 23:00 = 51 hours
OTHERS = "ETH EOS XRP TRX ADA ETC NEO BNB LTC QTUM IOTA XLM ICX ONT VET LINK".split()
GRID = dict(move=[0.0, 0.5, 1.0], side=["both", "trend"], stop=[2.0, 1.0])
ORIGINAL = dict(move=0.0, side="both", stop=2.0)
SIDE_TEXT = dict(both="both directions", trend="only with the 200-day average")


# ---------- prices ----------
def load_coin(d: Path, coin, name="COIN"):
    z = np.load(d / f"{coin}.npz")
    k = z["t"] < L.to_min(END)
    c = z["c"][k]
    return L.M1(name, z["t"][k], z["o"][k], z["h"][k], z["l"][k], c, c * L.COSTS["COIN"]["spread_pct"] / 100)


def load_btc(csv):
    m = L.load_m1("BTC", csv)
    k = m.t < L.to_min(END)
    return L.M1("BTC", *(a[k] for a in (m.t, m.o, m.h, m.l, m.c, m.spr)))


def nights(m: L.M1, warm: L.M1 | None = None):
    """Every possible 23:00 UTC entry with its signal, both directions already traded. One row per night.
    warm: older prices of the same coin, used only for days before m starts."""
    d = L.daily_from_m1(m, False)
    if warm is not None:
        w = L.daily_from_m1(warm, False)
        d = pd.concat([w[w.d < d.d.iloc[1]], d.iloc[1:]])      # the first day of m is a part-day
    d = d.reset_index(drop=True)
    pc = d.close.shift()
    tr = pd.concat([d.high - d.low, (d.high - pc).abs(), (d.low - pc).abs()], axis=1).max(axis=1)
    atr, sma, close = tr.rolling(20).mean().to_numpy(), d.close.rolling(200).mean().to_numpy(), d.close.to_numpy()
    dmin = d.d.to_numpy().astype("datetime64[m]").astype(np.int64)
    rows = []
    for day in range(m.t[0] // DAY + 1, m.t[-1] // DAY):
        S = day * DAY + 23 * HOUR
        date = L.min_to_ts(S + HOUR).strftime("%Y-%m-%d")
        k = np.searchsorted(dmin, S - DAY, side="right") - 1   # last finished day
        iS, iF = m.idx(S), m.idx(S - LOOK)
        if (date < START or date >= END or k < 0 or np.isnan(sma[k]) or iS >= len(m.t) - 1 or m.t[iS] - S > 30 or iF >= iS
                or m.t[iF] > S - LOOK + 60 or iF == 0 or S - DAY - dmin[k] > DAY):
            continue
        ref, now = m.c[iF - 1], m.c[iS - 1]
        iX, px, rec = m.idx(m.t[iS] + HOLD), m.o[iS], {}
        for stop, sd in itertools.product(GRID["stop"], (1, -1)):
            rec[stop, sd] = L.m1_trade(m, iS, sd, px, px - sd * stop * atr[k], iX)
        rows.append(dict(date=date, sunday=L.min_to_ts(S).weekday() == 6, minute=int(m.t[iS] % DAY),
                         sig=1 if now > ref else -1, move=abs(now - ref) / atr[k], up=close[k] > sma[k], rec=rec))
    return rows


def takes(x, v):
    return x["move"] >= v["move"] and (v["side"] == "both" or (x["sig"] == 1) == x["up"])


def net(q, cost=1.0, fee=0.0):
    """R after costs from a trade record that holds the main costs (c_r) and the listed overnight fee (s_r)."""
    return q["r"] + q["s_r"] * (1 - fee) + q["c_r"] * (1 - cost)


def legs(rows, v, sunday, cost=1.0, fee=0.0):
    """{date: (R as signalled, R the other way, R long, side, exit reason)}"""
    out = {}
    for x in rows:
        if x["sunday"] == sunday and takes(x, v):
            a, b = x["rec"][v["stop"], x["sig"]], x["rec"][v["stop"], -x["sig"]]
            r, f = net(a, cost, fee), net(b, cost, fee)
            out[x["date"]] = (r, f, r if x["sig"] == 1 else f, x["sig"], a["why"])
    return out


def basket(books, v, sunday, **kw):
    """books {coin: rows}: each week's risk is split equally over the coins that have prices that week."""
    live = {}
    for rows in books.values():
        for x in rows:
            if x["sunday"] == sunday:
                live[x["date"]] = live.get(x["date"], 0) + 1
    tot = {}
    for rows in books.values():
        for d, q in legs(rows, v, sunday, **kw).items():
            t = tot.setdefault(d, np.zeros(4))
            t += np.array([q[0], q[1], q[2], q[3]]) / live[d]
    return [(d, *tot[d]) for d in sorted(tot)]


def pf_of(r):
    loss = -r[r <= 0].sum()
    return r[r > 0].sum() / loss if loss > 0 else 99.0


def study(books, v):
    tr = basket(books, v, True)
    pool = np.array([t[1] for t in basket(books, v, False)])
    r, f = np.array([t[1] for t in tr]), np.array([t[2] for t in tr])
    st = compute_stats(r)
    rng = np.random.default_rng(1)
    flips = np.array([pf_of(np.where(rng.random(len(r)) < 0.5, r, f)) for _ in range(RUNS)])
    rng = np.random.default_rng(2)
    other = np.array([pf_of(rng.choice(pool, len(r), replace=len(pool) < len(r))) for _ in range(RUNS)])
    pf = lambda **kw: round(compute_stats([t[1] for t in basket(books, v, True, **kw)])["pf"], 4)  # noqa: E731
    days = sorted(x["date"] for rows in books.values() for x in rows if x["sunday"])
    span = (np.datetime64(days[-1]) - np.datetime64(days[0])).astype(int) / 365.25
    return dict(v=v, trades=tr, stats=st, years={y: compute_stats([t[1] for t in tr if t[0][:4] == y]) for y in
                                                 sorted({t[0][:4] for t in tr})},
                beats_direction=float((flips < st["pf"]).mean() * 100), beats_nights=float((other < st["pf"]).mean() * 100),
                med_direction=float(np.median(flips)), med_nights=float(np.median(other)), pf_all_other_nights=float(pf_of(pool)),
                always_long=float(sum(t[3] for t in tr)), pf_fee=pf(fee=1.0), pf_2x=pf(cost=2.0), pf_no_costs=pf(cost=0.0),
                per_year=len(tr) / span)


def vid(v):
    return f"m{v['move']:g}_{v['side']}_s{v['stop']:g}"


def label(v):
    mv = "any weekend move" if v["move"] == 0 else f"weekend move of {v['move']:g} ATR or more"
    return f"{mv}, {SIDE_TEXT[v['side']]}, stop {v['stop']:g} ATR"


def show(s):
    x = s["stats"]
    print(f"{label(s['v']):78s} n={x['n']:3d} win {x['win']:4.1f} PF={x['pf']:.3f} R={x['tot_r']:+6.1f} avg {x['avg_r']:+.3f} DD={x['dd_r']:4.1f} "
          f"dir {s['beats_direction']:5.1f}% nights {s['beats_nights']:5.1f}% (pool PF {s['pf_all_other_nights']:.2f}) long-all "
          f"{s['always_long']:+6.1f} fee {s['pf_fee']:.2f} 2x {s['pf_2x']:.2f} 0x {s['pf_no_costs']:.2f}")


def versions():
    return [dict(zip(GRID, c)) for c in itertools.product(*GRID.values())]


def near(a, b):
    """Neighbours: exactly one rule different, one step away."""
    d = [abs(GRID[k].index(a[k]) - GRID[k].index(b[k])) for k in GRID]
    return sum(d) == 1


# ---------- steps ----------
def gate(d, csv):
    L.BTC_SWAP_MODE = "estimate"
    rows = nights(load_btc(csv), load_coin(d, "BTC"))
    new = legs(rows, ORIGINAL, True, fee=1.0)
    old = json.loads((ROOT / "results/runs/2026-12-15_BTC_BTCMONDAY_v1.json").read_text())
    ref = {t[0]: t for v in old["variations"] if v["id"] == "momentum_h24_k2.0" for t in v["trades"]}
    both = sorted(set(ref) & set(new))
    diff = max(abs(ref[k][3] - new[k][0]) for k in both)
    print("v1", len(ref), "new", len(new), "same week", len(both), "same side", sum(ref[k][1] == new[k][3] for k in both),
          f"largest R difference {diff:.4f}")
    print("PF with v1 fee", compute_stats([q[0] for q in new.values()])["pf"], "without",
          compute_stats([q[0] for q in legs(rows, ORIGINAL, True).values()])["pf"], "(v1: 1.2875 and 1.342)")
    print("only v1:", sorted(set(ref) - set(new)), "only new:", sorted(set(new) - set(ref)))


def refine(d, csv, save):
    L.BTC_SWAP_MODE = "real_pct"                              # the listed Exness fee, second case only
    rows = nights(load_btc(csv), load_coin(d, "BTC"))
    S = [study({"BTC": rows}, v) for v in versions()]
    out = []
    for s in S:
        nb = [o["stats"]["pf"] for o in S if near(o["v"], s["v"])]
        s["middle"] = float(np.median([s["stats"]["pf"], *nb]))
        s["checks"] = {"pf_1.0": s["stats"]["pf"] > 1, "random_direction_80": s["beats_direction"] >= 80,
                       "other_nights_80": s["beats_nights"] >= 80, "neighbours": bool(np.mean(np.array(nb) > 1) >= 0.5),
                       "trades_20y": s["per_year"] >= 20}
        s["ok"] = all(s["checks"].values())
        show(s)
        print(f"{'':10s}middle PF {s['middle']:.3f}, {s['per_year']:.0f} a year, years "
              f"{ {y: round(q['tot_r'], 1) for y, q in s['years'].items()} }, misses: "
              f"{', '.join(k for k, x in s['checks'].items() if not x) or 'none: QUALIFIES'}")
        lg = legs(rows, s["v"], True)
        out.append(make_variation(
            vid(s["v"]), label(s["v"]), s["v"], [[k, q[3], 23 * HOUR, q[0], q[4]] for k, q in sorted(lg.items())], s["checks"], False,
            baseline=dict(kind="random direction", runs=RUNS, pf_median=round(s["med_direction"], 4), beats_pct=round(s["beats_direction"], 2)),
            extra=dict(other_nights_beats_pct=round(s["beats_nights"], 2), other_nights_pf_median=round(s["med_nights"], 4),
                       always_long_tot_r=round(s["always_long"], 2), pf_listed_fee=s["pf_fee"], pf_cost_2x=s["pf_2x"],
                       pf_no_costs=s["pf_no_costs"], middle_pf=round(s["middle"], 4))))
    ok = [s for s in S if s["ok"]]
    pick = max(ok, key=lambda s: s["middle"]) if ok else None
    print("qualify:", [vid(s["v"]) for s in ok], "PICK:", pick and vid(pick["v"]))
    if save:
        repeats = ("m0_both_s2", "m0_both_s1")                # already run in v1: listed first, not counted as tries
        out.sort(key=lambda q: q["id"] not in repeats)
        write_results(dict(
            test_id=TEST_ID, run_date="2026-12-24", kind="backtest", market="BTC", symbol="BTCUSDm", strategy="Bitcoin Mondays, refined",
            strategy_id="BTCMONDAY", version="v2", period="in_sample",
            data={"file": Path(csv).name, "from": START, "to": "2025-12-31"},
            costs=dict(spread="recorded, 0.10% before 2021", slippage_pct_per_side=0.01, swap="none (swap-free account); listed fee shown second"),
            script="backtests/btc_mondays_v2.py",
            pass_bar=dict(text=["Step 1, to be picked for the check on 16 other coins: profit factor above 1.0 after costs",
                                "Better than 80% of random directions", "Better than 80% of the same rule on other nights",
                                "Half or more of the neighbouring versions also make money", "20 or more trades a year",
                                "Step 2, once, on 16 other coins: the strict bar"],
                          checks={"pf_1.0": "PF > 1.0", "random_direction_80": "Beats 80% random direction",
                                  "other_nights_80": "Beats 80% other nights", "neighbours": "Half of neighbours profitable",
                                  "trades_20y": "20+ trades a year"}),
            fixed_settings=dict(entry="Sunday 23:00 UTC", hold_hours=24, signal="Friday 20:00 to Sunday 23:00 UTC"), grid=GRID,
            verdict="fail", summary=SUMMARY, next=NEXT, variations=out))


SUMMARY = ("12 versions on Bitcoin, 10 of them new. Picked: any weekend move, only on the side of the 200-day average, stop 2 ATR (226 trades, "
           "PF 1.57). The check on 16 other coins failed: PF 1.08, beats 93.8% of random directions and 72.7% of other nights, 5 of 8 years "
           "profitable.")
NEXT = "Dropped, no second round. 2026 not used."


def check(d, version):
    path = ROOT / "results" / f"{TEST_ID}_other_coins.json"
    assert not path.exists(), "the check runs once"
    v = next(x for x in versions() if vid(x) == version)
    books = {c: nights(load_coin(d, c)) for c in OTHERS}
    btc = {x["date"]: x["sig"] for x in nights(load_coin(d, "BTC")) if x["sunday"]}
    s = study(books, v)
    x = s["stats"]
    weeks = {}
    for rows in books.values():
        for q in rows:
            weeks.setdefault(q["date"][:4], set()).add(q["date"][:7])
    yrs = {y: q["tot_r"] for y, q in s["years"].items() if len(weeks[y]) >= 6}
    need, good = math.ceil(0.75 * len(yrs)), sum(r > 0 for r in yrs.values())
    c = {"PF 1.2+": x["pf"] >= 1.2, "150+ weeks": x["n"] >= 150, "worst drop 15R or less": x["dd_r"] <= 15,
         "beats 95% random direction": s["beats_direction"] >= 95, "beats 95% other nights": s["beats_nights"] >= 95,
         "better than always long": x["tot_r"] > s["always_long"], f"{need} of {len(yrs)} years profitable ({good})": good >= need}
    show(s)
    print({y: round(r, 1) for y, r in yrs.items()})
    for k, q in c.items():
        print("PASS" if q else "FAIL", k)
    print("original, for information:")
    o = study(books, ORIGINAL)
    show(o)
    info = {}
    for name, vv in (("picked", v), ("original", ORIGINAL)):
        coins, same, diff = {}, [], []
        for coin, rows in books.items():
            lg = legs(rows, vv, True)
            coins[coin] = compute_stats([q[0] for q in lg.values()])
            for k, q in lg.items():
                (same if btc.get(k) == q[3] else diff).append(q[0])
        info[name] = dict(coins=coins, same_way_as_bitcoin=compute_stats(same), other_way_from_bitcoin=compute_stats(diff))
        print(name, {k: (q["n"], round(q["pf"], 2), round(q["tot_r"], 1)) for k, q in coins.items()})
        print("  coin trades with Bitcoin's direction", info[name]["same_way_as_bitcoin"], "\n  against", info[name]["other_way_from_bitcoin"])
    keep = ("stats", "years", "beats_direction", "beats_nights", "med_direction", "med_nights", "pf_all_other_nights", "always_long",
            "pf_fee", "pf_2x", "pf_no_costs")
    path.write_text(json.dumps(dict(
        test_id=TEST_ID + "_other_coins", version=version, coins=OTHERS, passed=all(c.values()), checks={k: bool(q) for k, q in c.items()},
        picked={k: s[k] for k in keep}, original_for_information={k: o[k] for k in keep}, information=info,
        weeks=[[t[0], round(t[1], 4), round(t[4], 4)] for t in s["trades"]]), indent=1) + "\n")


if __name__ == "__main__":
    mode, folder = sys.argv[1], Path(sys.argv[2])
    if mode == "--gate":
        gate(folder, sys.argv[3])
    elif mode == "--refine":
        refine(folder, sys.argv[3], "--save" in sys.argv)
    elif mode == "--check":
        check(folder, sys.argv[3])
