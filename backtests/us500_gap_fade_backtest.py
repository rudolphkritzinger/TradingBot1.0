"""US500 gap fade, first formal test: 24 planned settings.

Plain English: some mornings the US500 opens well above or below where it closed the
day before (a "gap"). The idea is that part of that overnight jump gets taken back once
the full market opens. We sell gaps up and buy gaps down, aiming back toward yesterday's
close, and check whether that pays after costs. Exactly 24 settings, written down before
any result was seen, on Dec 2023 to Dec 2025 only. 2026 is the hidden final exam and is
never traded here.

Rules (plan v1, written 2026-12-14 before any results; see results/plans/2026-12-14_US500_GapFade_v1_plan.md):
- Previous close: close of the 15:59 New York bar of the previous full session (= the
  16:00 close). Only used if that session was the previous business day; days after a
  holiday or half day are skipped (the "gap" would span two days).
- Gap: 9:30 New York open minus previous close. Size measured against ATR = the average
  9:30-16:00 range of the previous 20 full sessions (past data only, no look-ahead).
- Trade only if |gap| >= threshold x ATR. Direction: against the gap (gap up -> sell).
- No entry before 9:45 New York (confirmed risk rule: skip the first 15 min).
- Skip if the gap was already fully filled (price touched the previous close) before entry,
  or if the entry price is already at or past the target.
- Entry "9:45": market order at the 9:45 bar's open.
  Entry "confirm": wait for a 1-minute bar (closing 9:45 to 10:30) that closes back past
  the 9:30 open price toward the previous close; enter at the next bar's open. No trade if
  that never happens by 10:30.
- Target "full": the previous close. Target "half": halfway between the 9:30 open and the
  previous close. Targets are limit orders and fill exactly.
- Stop "extreme": just beyond the highest high (gap up) or lowest low (gap down) from 9:30
  until entry. Stop "fixed": 0.25 x ATR from entry. Every stop is at least 0.10 x ATR from
  entry (a floor so a stop is never a few ticks away).
- Time exit: anything still open closes at 12:00 New York (like ORB v1). One trade per day.
- Costs: 0.60 points spread per trade, 0.10 points slippage on entry, stop and time exit.
- Cautious fills: on the entry bar only the stop is checked; if a later bar touches both
  stop and target, the stop counts. A bar that opens past the stop exits at its open.

Grid (3 x 2 x 2 x 2 = 24): gap threshold 0.10 / 0.25 / 0.40 x ATR; entry 9:45 / confirm;
target full / half; stop extreme / fixed. Thresholds chosen from the spread of gap sizes
only (no profit numbers looked at): 0.10 keeps about 3 in 4 days, 0.40 about 1 in 3.

Pass bar (written before the test; raised versus ORB v1 because this is try 25-48):
  profit factor >= 1.3 after costs, 150+ trades, profitable in 2024 AND in 2025,
  worst drawdown <= 15R, better than 95% of 200 random-entry runs,
  profit factor >= 1.0 with double costs, and at least half of its one-step neighbours
  (settings that differ in one rule) have profit factor >= 1.1.
  Then (only once, later, on frozen settings): 2026 profitable with profit factor >= 1.1.

Random-entry baseline: the same days as the real trades, a coin-flip direction, a random
entry minute between 9:45 and 10:30, the same stop and target distances in points, same
12:00 exit, same costs.

Usage:
    python backtests/us500_gap_fade_backtest.py data/US500m_M1_202312140000_202612141141.csv
Writes results/runs/2026-12-14_US500_GapFade_v1.json (standard format for the results
dashboard) and prints a table. Add --seeds 20 for a quick check (no file written).
"""
from __future__ import annotations

import itertools
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from results_format import compute_stats, make_variation, write_results  # noqa: E402
from us500_orb_backtest import NB, OOS_START, load_days, rnd  # noqa: E402

TEST_ID = "2026-12-14_US500_GapFade_v1"
PLAN = dict(entry_from=15, confirm_until=60, exit_min=150, atr_days=20, stop_floor_atr=0.10,
            fixed_stop_atr=0.25, spread=0.60, slip=0.10, cost_mult=1.0)
GRID = dict(gap=[0.10, 0.25, 0.40], entry=["945", "confirm"], target=["full", "half"],
            stop=["extreme", "fixed"])
SEEDS = 200


# ---------- day setup (all from past or same-morning data) ----------
def day_info(dates, bars, end):
    """For each in-sample day: previous close, ATR, gap (0.01 points) or None if unusable."""
    rng = (bars[:, :, 1].max(axis=1) - bars[:, :, 2].min(axis=1)).astype(float)
    info = [None] * end
    for d in range(PLAN["atr_days"], end):
        prev = np.datetime64(dates[d - 1])
        if np.busday_count(prev, np.datetime64(dates[d])) != 1:
            continue                         # previous business day was not a full session
        atr = rng[d - PLAN["atr_days"]:d].mean()
        pc = float(bars[d - 1, NB - 1, 3])
        op = float(bars[d, 0, 0])
        info[d] = dict(pc=pc, op=op, gap=op - pc, atr=atr)
    return info


def sim(B, d, i, entry, stop, tgt, exit_at, slip, spread):
    """Walk bars after entry. Returns (exit price, reason). Same cautious rules as ORB v1."""
    if (d == 1 and B[i, 2] <= stop) or (d == -1 and B[i, 1] >= stop):
        return stop - d * slip, "stop"
    seg = B[i + 1:exit_at + 1]
    if len(seg):
        o, h, lw = seg[:, 0], seg[:, 1], seg[:, 2]
        gap = (o <= stop) if d == 1 else (o >= stop)
        st = (lw <= stop) if d == 1 else (h >= stop)
        tg = (h >= tgt) if d == 1 else (lw <= tgt)
        hit = np.flatnonzero(gap | st | tg)
        if len(hit):
            j = hit[0]
            if gap[j]:
                return o[j] - d * slip, "gap"
            if st[j]:
                return stop - d * slip, "stop"
            return tgt, "target"
    return B[exit_at, 3] - d * slip, "time"


def trade_day(B, inf, p):
    """One day's gap fade trade. Returns (dir, entry_bar, R, points, reason, stop_pts, tgt_pts) or None."""
    if inf is None or abs(inf["gap"]) < p["gap"] * inf["atr"] or inf["gap"] == 0:
        return None
    slip = round(p["slip"] * 100 * p["cost_mult"])
    spread = p["spread"] * 100 * p["cost_mult"]
    d = -1 if inf["gap"] > 0 else 1
    pc, op, atr = inf["pc"], inf["op"], inf["atr"]
    exit_at = p["exit_min"] - 1
    if p["entry"] == "945":
        i = p["entry_from"]
    else:
        seg = B[p["entry_from"]:p["confirm_until"] + 1, 3]
        ok = np.flatnonzero(seg < op) if d == -1 else np.flatnonzero(seg > op)
        if len(ok) == 0:
            return None
        i = p["entry_from"] + ok[0] + 1     # next bar's open, after the signal bar closed
    # gap already fully filled before entry? (bars 0..i-1, all closed before we act)
    if (d == -1 and B[:i, 2].min() <= pc) or (d == 1 and B[:i, 1].max() >= pc):
        return None
    entry = B[i, 0] + d * slip
    tgt = pc if p["target"] == "full" else round((op + pc) / 2)
    if d * (tgt - entry) <= 0:
        return None                          # already at or past the target
    floor = PLAN["stop_floor_atr"] * atr
    if p["stop"] == "extreme":
        ext = B[:i, 1].max() if d == -1 else B[:i, 2].min()
        risk = max(d * (entry - ext), floor)    # distance from entry to the extreme, at least the floor
    else:
        risk = max(PLAN["fixed_stop_atr"] * atr, floor)
    risk = float(np.ceil(risk))
    stop = entry - d * risk
    exit_px, why = sim(B, d, i, entry, stop, tgt, exit_at, slip, spread)
    pts = d * (exit_px - entry) - spread
    return d, i, pts / risk, pts / 100, why, risk, abs(tgt - entry)


def trade_random(B, side, i, risk, tdist, p):
    slip = round(p["slip"] * 100 * p["cost_mult"])
    spread = p["spread"] * 100 * p["cost_mult"]
    entry = B[i, 0] + side * slip
    stop, tgt = entry - side * risk, entry + side * tdist
    exit_px, _ = sim(B, side, i, entry, stop, tgt, p["exit_min"] - 1, slip, spread)
    return (side * (exit_px - entry) - spread) / risk


def run(bars, info, p, end):
    out = []
    for d in range(end):
        t = trade_day(bars[d], info[d], p)
        if t:
            out.append((d,) + t)
    return out


def baseline(bars, p, trades, seeds=SEEDS):
    lo, hi = PLAN["entry_from"], PLAN["confirm_until"]
    pfs = []
    for s in range(seeds):
        rs = []
        for t in trades:
            d, risk, tdist = t[0], t[6], t[7]
            side = 1 if rnd(s, d, 0) < 0.5 else -1
            i = lo + int(rnd(s, d, 1) * (hi - lo + 1))
            rs.append(trade_random(bars[d], side, i, risk, tdist, p))
        pfs.append(compute_stats(rs)["pf"])
    return pfs


PASS_BAR_TEXT = [
    "Profit factor 1.3 or more after costs (raised from 1.2: this test is tries 25-48 across strategies)",
    "150 or more trades",
    "Profitable in 2024 and in 2025, each on its own",
    "Worst drawdown 15R or less",
    "Better than 95% of 200 random-entry runs",
    "Profit factor 1.0 or more with double spread and slippage",
    "At least half of its one-step neighbours have profit factor 1.1 or more",
    "Later, once only, on frozen settings: 2026 profitable with profit factor 1.1 or more",
]
CHECK_LABELS = {"pf_1.3": "PF >= 1.3", "trades_150": "150+ trades", "profit_2024": "2024 profitable",
                "profit_2025": "2025 profitable", "dd_15R": "Drawdown <= 15R",
                "beats_random_95": "Beats 95% random", "cost2x_pf_1": "PF >= 1.0 at 2x costs",
                "neighbours": "Neighbours hold up"}


def vid(c):
    return f"gap{c['gap']:g}_{c['entry']}_{c['target']}_{c['stop']}"


def label_of(c):
    e = "enter 9:45" if c["entry"] == "945" else "enter on confirm"
    return f"gap {c['gap']:g} ATR, {e}, {c['target']} fill, stop {c['stop']}"


def neighbours(c):
    out = []
    gi = GRID["gap"].index(c["gap"])
    for j in (gi - 1, gi + 1):
        if 0 <= j < len(GRID["gap"]):
            out.append(dict(c, gap=GRID["gap"][j]))
    for k in ("entry", "target", "stop"):
        other = [v for v in GRID[k] if v != c[k]][0]
        out.append(dict(c, **{k: other}))
    return out


def main(csv_path, seeds=SEEDS):
    dates, wds, bars = load_days(csv_path)
    end = next(i for i, d in enumerate(dates) if d >= OOS_START)   # 2026 is never traded
    bars = bars[:end]                                                # and never even passed in
    info = day_info(dates, bars, end)
    usable = sum(x is not None for x in info)
    print(f"in-sample {dates[0]}..{dates[end - 1]} ({end} full sessions, {usable} usable gap days); 2026 untouched")
    combos = [dict(gap=g, entry=e, target=t, stop=s) for g, e, t, s in
              itertools.product(GRID["gap"], GRID["entry"], GRID["target"], GRID["stop"])]
    res = {}
    for c in combos:
        p = dict(PLAN, **c)
        trades = run(bars, info, p, end)
        rs = [t[3] for t in trades]
        st = compute_stats(rs)
        years = {y: compute_stats([t[3] for t in trades if dates[t[0]][:4] == y])
                 for y in sorted({dates[t[0]][:4] for t in trades})}
        pfs = baseline(bars, p, trades, seeds)
        beat = float(np.mean(np.array(pfs) < st["pf"]) * 100)
        pf2 = compute_stats([t[3] for t in run(bars, info, dict(p, cost_mult=2.0), end)])["pf"]
        why = {}
        for t in trades:
            why[t[5]] = why.get(t[5], 0) + 1
        res[vid(c)] = dict(c=c, trades=trades, st=st, years=years, pfs=pfs, beat=beat, pf2=pf2, why=why)
    variations, npass = [], 0
    for c in combos:
        r = res[vid(c)]
        st, years = r["st"], r["years"]
        nb = [res[vid(n)]["st"]["pf"] for n in neighbours(c)]
        checks = {
            "pf_1.3": st["pf"] >= 1.3,
            "trades_150": st["n"] >= 150,
            "profit_2024": years.get("2024", {}).get("tot_r", 0) > 0,
            "profit_2025": years.get("2025", {}).get("tot_r", 0) > 0,
            "dd_15R": st["dd_r"] <= 15,
            "beats_random_95": r["beat"] >= 95,
            "cost2x_pf_1": r["pf2"] >= 1.0,
            "neighbours": sum(x >= 1.1 for x in nb) * 2 >= len(nb),
        }
        passed = all(checks.values())
        npass += passed
        variations.append(make_variation(
            vid(c), label_of(c), c,
            [[dates[t[0]], t[1], t[2], t[3], t[5]] for t in r["trades"]], checks, passed,
            baseline=dict(kind="random entry", runs=seeds, pf_median=round(float(np.median(r["pfs"])), 4),
                          beats_pct=r["beat"]),
            extra=dict(pf_cost_2x=round(r["pf2"], 4), exits=r["why"],
                       neighbour_pfs=[round(x, 3) for x in nb])))
        print(f"{label_of(c):52s} n={st['n']:3d} PF={st['pf']:.2f} R={st['tot_r']:+6.1f} DD={st['dd_r']:5.1f} "
              f"2024={years.get('2024', {}).get('tot_r', 0):+6.1f} 2025={years.get('2025', {}).get('tot_r', 0):+6.1f} "
              f"rand {r['beat']:5.1f}% 2x {r['pf2']:.2f}  {'PASS' if passed else 'fail'}")
    print(f"passed: {npass} of {len(combos)}")
    if seeds != SEEDS:
        print(f"quick run with {seeds} seeds: no files written")
        return
    return dict(dates=dates, end=end, variations=variations, npass=npass, csv=csv_path)


def save(out, summary, next_step):
    dates, end = out["dates"], out["end"]
    path = write_results(dict(
        test_id=TEST_ID, run_date="2026-12-14", kind="backtest",
        market="US500", symbol="US500m", strategy="Gap fade", strategy_id="GAPFADE", version="v1",
        period="in_sample", data=dict(file=Path(out["csv"]).name, **{"from": dates[0]}, to=dates[end - 1], days=end),
        costs=dict(spread_pts=PLAN["spread"], slippage_pts_per_side=PLAN["slip"],
                   swap="none, every trade flat by 12:00 New York"),
        script="backtests/us500_gap_fade_backtest.py",
        pass_bar=dict(text=PASS_BAR_TEXT, checks=CHECK_LABELS),
        fixed_settings=PLAN, grid=GRID,
        verdict="pass" if out["npass"] else "fail",
        summary=summary, next=next_step, variations=out["variations"]))
    print("standard results file ->", path)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    n_seeds = int(sys.argv[sys.argv.index("--seeds") + 1]) if "--seeds" in sys.argv else SEEDS
    if "--seeds" in sys.argv:
        args = [a for a in args if a != str(n_seeds)]
    o = main(args[0] if args else "data/US500m_M1_202312140000_202612141141.csv", n_seeds)
    if o:
        summ = sys.argv[sys.argv.index("--summary") + 1] if "--summary" in sys.argv else \
            f"{o['npass']} of 24 planned settings passed."
        nxt = sys.argv[sys.argv.index("--next") + 1] if "--next" in sys.argv else ""
        save(o, summ, nxt)
