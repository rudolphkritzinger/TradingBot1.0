"""US500 noise band, refining round (v2). Plan: results/plans/2026-12-24_US500_NoiseBand_v2_plan.md

Plain English: once an hour, look whether the US500 has moved much further from its open than it usually has by that time of day.
If so, follow the move until the close. Twelve versions are tried on 2005-2015, one is picked by a rule written beforehand,
and only that one is run on 2016-2023.

Usage (DIR holds SPX500_Oanda_M1_2005-2015.csv.gz and SPY_Alpaca_M1_2016-2025_adjusted.csv.gz, see docs/data-log.md):
    python backtests/us500_noise_band_v2.py --gate DIR      # does SPY reproduce the v1 lead on Dec 2023-2025?
    python backtests/us500_noise_band_v2.py --refine DIR    # step 1: 12 versions on 2005-2015 (--summary, --next: write results)
    python backtests/us500_noise_band_v2.py --check DIR VERSION_ID   # step 2, once: Oct 2016 to 13 Dec 2023
2026 is never loaded here.
"""
from __future__ import annotations

import itertools
import json
import math
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from results_format import compute_stats, make_variation, write_results  # noqa: E402
from us500_gap_fade_v2 import SLIP, SPREAD, Prices, pf_of  # noqa: E402  (same prices and costs as the gap fade round)

ROOT = Path(__file__).resolve().parents[1]
TEST_ID = "2026-12-24_US500_NoiseBand_v2"
OANDA, SPY = "SPX500_Oanda_M1_2005-2015.csv.gz", "SPY_Alpaca_M1_2016-2025_adjusted.csv.gz"
LOOK, WARM, CLOSE, RUNS = 14, 200, 388, 2000               # sessions, sessions, 15:58 bar, random runs
CPS = np.arange(30, 331, 60)                               # 10:00 to 15:00; a check reads the close of the minute before
GRID = dict(exit=["band", "close", "average"], days=["all", "lively"], width=[1.5, 2.0])
ORIGINAL = dict(exit="band", days="all", width=1.5)
EXIT_TEXT = {"band": "out when back in the band", "close": "hold to the close", "average": "out in the band or through the day's average"}


class Sessions:
    def __init__(self, path, first, last):
        P = Prices(path, first, last)
        self.dates, self.n, b = P.dates, P.n, P.bars
        self.o, self.h, self.l, self.c = (b[:, :, i] for i in range(4))
        op = self.o[:, 0]
        move = np.abs(self.c[:, CPS - 1] / op[:, None] - 1)
        self.sig = pd.DataFrame(move).rolling(LOOK).mean().shift().to_numpy()        # earlier sessions only
        self.pc = np.r_[np.nan, self.c[:-1, -1]]
        self.hi0, self.lo0 = np.fmax(op, self.pc), np.fmin(op, self.pc)
        self.avg = (np.cumsum((self.h + self.l + self.c) / 3, 1) / np.arange(1, self.c.shape[1] + 1))[:, CPS - 1]
        rng = pd.Series((self.h.max(1) - self.l.min(1)) / op).rolling(LOOK).mean().shift()
        self.lively = (rng > rng.rolling(WARM, min_periods=WARM - LOOK - 1).median()).to_numpy()


def walk(S, d, side, a, m1, stop):
    """Follow the price from the start of minute a to the end of minute m1-1: exit price before slippage, minute, reason."""
    seg = S.l[d, a:m1] if side == 1 else S.h[d, a:m1]
    hit = np.flatnonzero(side * (seg - stop) <= 0)
    if len(hit):
        m = a + hit[0]
        o = S.o[d, m]
        return (o if side * (o - stop) < 0 else stop), m + 1, "stop"
    return S.c[d, m1 - 1], m1, None


def net(entry, px, side, risk, cost=1.0):
    return (side * (px - entry) - (SPREAD + 2 * SLIP) * cost * entry) / risk


def run(S, v, start=WARM):
    """Trades as dicts. One at a time; after an exit the same check can open a new one (as in v1)."""
    out = []
    for d in range(start, S.n):
        if v["days"] == "lively" and not S.lively[d]:
            continue
        w = v["width"] * S.sig[d]
        up, dn = S.hi0[d] * (1 + w), S.lo0[d] * (1 - w)
        pos = None

        def shut(px, m, why):
            risk, side, entry, m0 = pos["risk"], pos["side"], pos["entry"], pos["m0"]
            fx, _, stopped = walk(S, d, -side, m0, m, entry + side * risk)
            if not stopped:
                fx = px                                     # the mirror trade leaves at the same moment
            out.append(dict(d=d, side=side, m0=int(m0), ci=pos["ci"], m1=int(m), why=why, entry=entry, risk=risk, px=px,
                            r=net(entry, px, side, risk), flip=net(entry, fx, -side, risk)))

        for ci, cp in enumerate(CPS):
            p = S.c[d, cp - 1]
            if pos:
                px, m, why = walk(S, d, pos["side"], pos["at"], cp, pos["stop"])
                if why is None:
                    s = pos["side"]
                    inside = s * (p - (up if s == 1 else dn)[ci]) < 0
                    if v["exit"] == "band" and inside or v["exit"] == "average" and (inside or s * (p - S.avg[d, ci]) < 0):
                        why = "early"
                if why is None:
                    pos["at"] = cp
                    continue
                shut(px, m, why)
                pos = None
            side = 1 if p > up[ci] else -1 if p < dn[ci] else 0
            if side:
                risk = w[ci] * S.o[d, 0]
                pos = dict(side=side, entry=p, risk=risk, stop=p - side * risk, m0=cp, at=cp, ci=ci)
        if pos:
            px, m, why = walk(S, d, pos["side"], pos["at"], CLOSE + 1, pos["stop"])
            shut(px, m, why or "time")
    return out


def random_direction(tr, rng):
    r = np.array([[t["r"], t["flip"]] for t in tr])
    return np.array([pf_of(r[np.arange(len(r)), p]) for p in rng.integers(0, 2, (RUNS, len(r)))])


def random_days(S, v, tr, rng):
    """Every trade copied to a random day: same clock time, side, holding time and stop in band widths."""
    days = np.array([d for d in range(WARM, S.n) if v["days"] == "all" or S.lively[d]])
    pick = np.empty((RUNS, len(tr)))
    for i, t in enumerate(tr):
        # A trade that was stopped out would have been held on: give the copy the time a stop-free trade had, the close.
        m1 = CLOSE + 1 if t["why"] == "stop" else t["m1"]
        side, m0 = t["side"], t["m0"]
        entry = S.c[days, m0 - 1]
        risk = v["width"] * S.sig[days, t["ci"]] * S.o[days, 0]
        stop = entry - side * risk
        seg = S.l[days, m0:m1] if side == 1 else S.h[days, m0:m1]
        hit = side * (seg - stop[:, None]) <= 0
        j = hit.argmax(1)
        o = S.o[days, m0 + j]
        px = np.where(hit.any(1), np.where(side * (o - stop) < 0, o, stop), S.c[days, m1 - 1])
        pick[:, i] = net(entry, px, side, risk)[rng.integers(0, len(days), RUNS)]
    return np.array([pf_of(r) for r in pick])


def vid(v):
    return f"{v['exit']}_{v['days']}_w{v['width']:g}"


def label(v):
    return f"{EXIT_TEXT[v['exit']]}, {'all days' if v['days'] == 'all' else 'lively markets only'}, width {v['width']:g}"


def study(S, v):
    tr = run(S, v)
    r = np.array([t["r"] for t in tr])
    st = compute_stats(r)
    years = {y: compute_stats([t["r"] for t in tr if S.dates[t["d"]][:4] == y]) for y in sorted({S.dates[t["d"]][:4] for t in tr})}
    rd, ry = random_direction(tr, np.random.default_rng(1)), random_days(S, v, tr, np.random.default_rng(2))
    pf = lambda c: round(pf_of(np.array([net(t["entry"], t["px"], t["side"], t["risk"], c) for t in tr])), 4)  # noqa: E731
    why = {w: [t["r"] for t in tr if t["why"] == w] for w in ("time", "early", "stop")}
    return dict(v=v, trades=tr, stats=st, years=years, beats_direction=float((rd < st["pf"]).mean() * 100),
                beats_days=float((ry < st["pf"]).mean() * 100), med_direction=float(np.median(rd)), med_days=float(np.median(ry)),
                always_long=float(sum(t["r"] if t["side"] == 1 else t["flip"] for t in tr)), pf_2x=pf(2.0), pf_no_costs=pf(0.0),
                without_best5=float(r.sum() - np.sort(r)[-5:].sum()),
                sides={n: compute_stats([t["r"] for t in tr if t["side"] == s]) for n, s in (("long", 1), ("short", -1))},
                per_year=len(tr) / ((np.datetime64(S.dates[-1]) - np.datetime64(S.dates[WARM])).astype(int) / 365.25),
                exits={w: [len(x), round(sum(x), 1)] for w, x in why.items()})


def show(s):
    x, L, H = s["stats"], s["sides"]["long"], s["sides"]["short"]
    print(f"{vid(s['v']):20s} n={x['n']:4d} PF={x['pf']:.2f} R={x['tot_r']:+6.1f} DD={x['dd_r']:4.1f} dir {s['beats_direction']:5.1f}% "
          f"days {s['beats_days']:5.1f}% long-all {s['always_long']:+6.1f} 2x {s['pf_2x']:.2f} 0x {s['pf_no_costs']:.2f} "
          f"no-best-5 {s['without_best5']:+.1f} | buys {L['n']} PF {L['pf']:.2f}, sells {H['n']} PF {H['pf']:.2f} | {s['exits']}")


def gate(d):
    S = Sessions(d / SPY, "2023-12-14", "2025-12-31")
    old = json.loads((ROOT / "results/runs/2026-12-15_US500_NOISE_v1.json").read_text())
    ref = next(v for v in old["variations"] if v["id"] == "L14_s60_w1.5")["trades"]
    new = [[S.dates[t["d"]], t["side"], t["m0"], t["r"], t["why"]] for t in run(S, ORIGINAL, LOOK + 1) if S.dates[t["d"]] >= "2024-01-01"]
    print("v1 on Exness:", compute_stats([t[3] for t in ref]))
    print("SPY rebuild: ", compute_stats([t[3] for t in new]))
    A, B = {}, {}
    for src, dst in ((ref, A), (new, B)):
        for t in src:                                      # v1 saved the last check, not the entry minute: compare per day and side
            dst.setdefault((t[0], t[1]), []).append(t[3])
    both = sorted(set(A) & set(B))
    a, b = np.array([sum(A[k]) for k in both]), np.array([sum(B[k]) for k in both])
    print(f"day+side in v1 {len(A)}, in SPY {len(B)}, in both {len(both)}; R correlation {np.corrcoef(a, b)[0, 1]:.3f}, "
          f"median difference {np.median(np.abs(a - b)):.3f}R")
    print("only v1:", [(k, np.round(A[k], 2).tolist()) for k in sorted(set(A) - set(B))])
    print("only SPY:", [(k, np.round(B[k], 2).tolist()) for k in sorted(set(B) - set(A))])


def refine(d):
    S = Sessions(d / OANDA, "2005-01-01", "2015-12-31")
    print(f"refining: trades from {S.dates[WARM]} to {S.dates[-1]}, {S.n - WARM} sessions, lively {S.lively[WARM:].mean():.0%}")
    with ProcessPoolExecutor(4) as ex:
        A = list(ex.map(study, itertools.repeat(S), [dict(zip(GRID, c)) for c in itertools.product(*GRID.values())]))
    out = []
    for s in A:
        near = np.array([o["stats"]["pf"] for o in A if sum(o["v"][k] != s["v"][k] for k in GRID) == 1])
        s["middle"] = float(np.median([s["stats"]["pf"], *near]))
        s["checks"] = {"pf_1.0": s["stats"]["pf"] > 1, "random_direction_80": s["beats_direction"] >= 80,
                       "random_days_80": s["beats_days"] >= 80, "neighbours": (near > 1).mean() >= 0.5, "trades_21y": s["per_year"] >= 21}
        s["ok"] = all(s["checks"].values())
        show(s)
        print(f"{'':10s}middle PF {s['middle']:.2f}, {s['per_year']:.0f} a year, years {[(y, q['tot_r']) for y, q in s['years'].items()]}\n"
              f"{'':10s}misses: {', '.join(k for k, x in s['checks'].items() if not x) or 'none: QUALIFIES'}")
        out.append(make_variation(
            vid(s["v"]), label(s["v"]), s["v"], [[S.dates[t["d"]], t["side"], t["m0"], t["r"], t["why"]] for t in s["trades"]],
            s["checks"], False,                            # step 1 only picks; passing is step 2
            baseline=dict(kind="random direction", runs=RUNS, pf_median=round(s["med_direction"], 4), beats_pct=round(s["beats_direction"], 2)),
            extra=dict(random_days_beats_pct=round(s["beats_days"], 2), random_days_pf_median=round(s["med_days"], 4),
                       always_long_tot_r=round(s["always_long"], 2), pf_cost_2x=s["pf_2x"], pf_no_costs=s["pf_no_costs"],
                       tot_r_without_best_5=round(s["without_best5"], 2), middle_pf=round(s["middle"], 4), exits=s["exits"])))
    ok = [s for s in A if s["ok"]]
    print("qualify:", len(ok), "PICK:", vid(max(ok, key=lambda s: s["middle"])["v"]) if ok else None)
    return S, out


def save(S, variations, summary, nxt, tries):
    write_results(dict(
        test_id=TEST_ID, run_date="2026-12-24", kind="backtest", market="US500", symbol="SPX500 (Oanda)",
        strategy="Noise-area intraday momentum, refined", strategy_id="NOISE", version="v2", period="in_sample",
        data={"file": "Oanda SPX500 1-minute, github.com/FutureSharks/financial-data", "from": S.dates[WARM], "to": S.dates[-1],
              "days": S.n - WARM},
        costs=dict(spread_pct=SPREAD * 100, slippage_pct_per_side=SLIP * 100, swap="none, flat at the close"),
        script="backtests/us500_noise_band_v2.py",
        pass_bar=dict(text=["Step 1, to be picked for the unseen check: profit factor above 1.0 after costs",
                            "Better than 80% of random directions", "Better than 80% of random days",
                            "Half or more of the neighbouring versions also make money", "21 or more trades a year",
                            "Step 2, once, on 2016 to 2023: the strict bar"],
                      checks={"pf_1.0": "PF > 1.0", "random_direction_80": "Beats 80% random direction",
                              "random_days_80": "Beats 80% random days", "neighbours": "Half of neighbours profitable",
                              "trades_21y": "21+ trades a year"}),
        fixed_settings=dict(lookback_sessions=LOOK, checks="hourly, 10:00 to 15:00 New York", stop="one band width", tries_before=tries),
        grid=GRID, verdict="fail", summary=summary, next=nxt, variations=variations))


def check(d, version):
    p = ROOT / "results" / f"{TEST_ID}_unseen.json"
    assert not p.exists(), "the unseen check runs once"
    S = Sessions(d / SPY, "2016-01-01", "2023-12-13")
    v = next(x for x in (dict(zip(GRID, c)) for c in itertools.product(*GRID.values())) if vid(x) == version)
    print(f"unseen check: trades from {S.dates[WARM]} to {S.dates[-1]}")
    s = study(S, v)
    x = s["stats"]
    months = {y: len({q[:7] for q in S.dates[WARM:] if q[:4] == y}) for y in s["years"]}
    yrs = {y: q["tot_r"] for y, q in s["years"].items() if months[y] >= 6}
    need, good = math.ceil(0.75 * len(yrs)), sum(r > 0 for r in yrs.values())
    c = {"PF 1.2+": x["pf"] >= 1.2, "150+ trades": x["n"] >= 150, "worst drop 15R or less": x["dd_r"] <= 15,
         "beats 95% random direction": s["beats_direction"] >= 95, "beats 95% random days": s["beats_days"] >= 95,
         "better than always long": x["tot_r"] > s["always_long"], f"{need} of {len(yrs)} years profitable ({good})": good >= need}
    show(s)
    print({y: q["tot_r"] for y, q in s["years"].items()})
    for k, q in c.items():
        print("PASS" if q else "FAIL", k)
    o = study(S, ORIGINAL)
    print("for information, the original:")
    show(o)
    print({y: q["tot_r"] for y, q in o["years"].items()})
    out = dict(test_id=TEST_ID + "_unseen", version=version, **{"from": S.dates[WARM], "to": S.dates[-1]}, passed=bool(all(c.values())),
               checks={k: bool(q) for k, q in c.items()})
    for n, z in (("picked", s), ("original_for_information", o)):
        out[n] = {k: z[k] for k in ("stats", "years", "beats_direction", "beats_days", "med_direction", "med_days", "always_long",
                                    "pf_2x", "pf_no_costs", "without_best5", "sides", "exits")}
    out["trades"] = [[S.dates[t["d"]], t["side"], int(t["m0"]), round(t["r"], 4), t["why"]] for t in s["trades"]]
    p.write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    mode, folder = sys.argv[1], Path(sys.argv[2])
    if mode == "--gate":
        gate(folder)
    elif mode == "--refine":
        S, var = refine(folder)
        opt = {k: sys.argv[sys.argv.index(k) + 1] for k in ("--summary", "--next", "--tries") if k in sys.argv}
        if opt:
            save(S, var, opt["--summary"], opt["--next"], int(opt["--tries"]))
    elif mode == "--check":
        check(folder, sys.argv[3])
