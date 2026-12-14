"""US500 opening drive pullback, first test: 24 planned settings.

Plain English: when the US500 moves strongly up (or down) in its first half hour, we wait
for the first dip (or bounce) after 10:00 New York and join the move, hoping it carries on.
Exactly 24 settings, written down before any result was seen, on Dec 2023 to Dec 2025 only.
2026 is the hidden final exam and is never loaded here.

Rules: see results/plans/2026-12-14_US500_DrivePullback_v1_plan.md (committed before the run).
- Drive = 10:00 price minus the 9:30 open, in ATR (average 9:30-16:00 range of the previous 20
  sessions). Trade only if |drive| >= 0.10 or 0.20 ATR, in the drive's direction.
- Entry: limit at extreme - depth x (extreme - open) (up drive; mirrored), depth 0.33/0.50/0.62,
  live 10:00-11:29; fills at the level or at a better bar open. One trade a day.
- Stop: at the 9:30 open, or fixed 0.15 ATR from entry; always at least 0.10 ATR from entry.
- Exit: target at the drive extreme with a 12:00 time exit, or no target and close at 15:58 bar close.
- Costs: 0.60 points spread per trade, 0.10 points slippage on stop and time exits.
- Cautious fills: stop only on the fill bar; stop first if a bar touches both; gap past stop exits at open.

Fixed pass bar (same for every test from 2026-12-14): PF >= 1.2 after costs, 150+ trades,
profitable in 2024 AND 2025, worst drawdown <= 15R, better than 95% of 200 random-entry runs.
Then once, on frozen settings: 2026 PF >= 1.1, then the demo forward test.

Usage:
    python backtests/us500_drive_pullback_backtest.py data/US500m_M1_202312140000_202612141141.csv
Writes results/runs/2026-12-14_US500_DrivePullback_v1.json. Add --seeds 20 for a quick check (no file written).
"""
from __future__ import annotations

import itertools
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from results_format import compute_stats, make_variation, write_results  # noqa: E402
from us500_gap_fade_backtest import sim  # noqa: E402  (same cautious stop/target walk)
from us500_orb_backtest import OOS_START, load_days, rnd  # noqa: E402

TEST_ID = "2026-12-14_US500_DrivePullback_v1"
# bar index = minutes after 9:30 NY
PLAN = dict(drive_end=29, win_from=30, win_to=119, exit_noon=149, exit_close=388, atr_days=20,
            stop_floor_atr=0.10, fixed_stop_atr=0.15, spread=0.60, slip=0.10, cost_mult=1.0)
GRID = dict(drive=[0.10, 0.20], depth=[0.33, 0.50, 0.62], stop=["open", "fixed"], exit=["target12", "close"])
SEEDS = 200
TRIES_BEFORE = 72
FAR = 10 ** 12          # "no target"


def day_info(bars, end):
    rng = (bars[:, :, 1].max(axis=1) - bars[:, :, 2].min(axis=1)).astype(float)
    info = [None] * end
    e = PLAN["drive_end"]
    for d in range(PLAN["atr_days"], end):
        B = bars[d]
        op = float(B[0, 0])
        drv = float(B[e, 3]) - op
        if drv == 0:
            continue
        side = 1 if drv > 0 else -1
        ext = float(B[:e + 1, 1].max()) if side == 1 else float(B[:e + 1, 2].min())
        info[d] = dict(op=op, drive=drv, side=side, ext=ext, atr=rng[d - PLAN["atr_days"]:d].mean())
    return info


def exit_bar(p):
    return PLAN["exit_noon"] if p["exit"] == "target12" else PLAN["exit_close"]


def trade_day(B, inf, p):
    """Returns (side, fill_bar, R, reason, risk, tgt_dist) or None."""
    if inf is None or abs(inf["drive"]) < p["drive"] * inf["atr"]:
        return None
    s, op, ext, atr = inf["side"], inf["op"], inf["ext"], inf["atr"]
    slip = round(p["slip"] * 100 * p["cost_mult"])
    spread = p["spread"] * 100 * p["cost_mult"]
    lvl = ext - s * p["depth"] * abs(ext - op)
    seg = B[PLAN["win_from"]:PLAN["win_to"] + 1]
    touch = (seg[:, 2] <= lvl) if s == 1 else (seg[:, 1] >= lvl)
    hit = np.flatnonzero(touch)
    if not len(hit):
        return None
    i = PLAN["win_from"] + hit[0]
    o = float(B[i, 0])
    entry = min(o, lvl) if s == 1 else max(o, lvl)        # limit: level, or better open
    floor = PLAN["stop_floor_atr"] * atr
    if p["stop"] == "open":
        risk = max(s * (entry - op), floor)
    else:
        risk = max(PLAN["fixed_stop_atr"] * atr, floor)
    risk = float(np.ceil(risk))
    stop = entry - s * risk
    if p["exit"] == "target12":
        tgt = ext
        if s * (tgt - entry) <= 0:
            return None
    else:
        tgt = entry + s * FAR
    px, why = sim(B, s, i, entry, stop, tgt, exit_bar(p), slip, spread)
    r = (s * (px - entry) - spread) / risk
    return s, i, r, why, risk, abs(tgt - entry)


def trade_random(B, side, i, risk, tdist, p):
    slip = round(p["slip"] * 100 * p["cost_mult"])
    spread = p["spread"] * 100 * p["cost_mult"]
    entry = B[i, 0] + side * slip
    stop, tgt = entry - side * risk, entry + side * tdist
    px, _ = sim(B, side, i, entry, stop, tgt, exit_bar(p), slip, spread)
    return (side * (px - entry) - spread) / risk


def run(bars, info, p, end):
    out = []
    for d in range(end):
        t = trade_day(bars[d], info[d], p)
        if t:
            out.append((d,) + t)
    return out


def baseline(bars, p, trades, seeds=SEEDS):
    lo, hi = PLAN["win_from"], PLAN["win_to"]
    pfs = []
    for s in range(seeds):
        rs = []
        for t in trades:
            d, risk, tdist = t[0], t[5], t[6]
            side = 1 if rnd(s, d, 0) < 0.5 else -1
            i = lo + int(rnd(s, d, 1) * (hi - lo + 1))
            rs.append(trade_random(bars[d], side, i, risk, tdist, p))
        pfs.append(compute_stats(rs)["pf"])
    return pfs


PASS_BAR_TEXT = [
    "Profit factor 1.2 or more after costs (fixed bar, same for every test)",
    "150 or more trades",
    "Profitable in 2024 and in 2025, each on its own",
    "Worst drawdown 15R or less",
    "Better than 95% of 200 random-entry runs",
    "Later, once only, on frozen settings: 2026 profitable with profit factor 1.1 or more, then the demo forward test",
]
CHECK_LABELS = {"pf_1.2": "PF >= 1.2", "trades_150": "150+ trades", "profit_2024": "2024 profitable",
                "profit_2025": "2025 profitable", "dd_15R": "Drawdown <= 15R",
                "beats_random_95": "Beats 95% random"}


def vid(c):
    return f"drive{c['drive']:g}_pb{c['depth']:g}_{c['stop']}_{c['exit']}"


def label_of(c):
    ex = "target drive extreme, out 12:00" if c["exit"] == "target12" else "no target, out 15:59"
    st = "stop at 9:30 open" if c["stop"] == "open" else "stop 0.15 ATR"
    return f"drive {c['drive']:g} ATR, pullback {c['depth']:g}, {st}, {ex}"


def neighbours(c):
    out = []
    for k in GRID:
        vals = GRID[k]
        j = vals.index(c[k])
        idx = (j - 1, j + 1) if k == "depth" else range(len(vals))
        out += [dict(c, **{k: vals[x]}) for x in idx if 0 <= x < len(vals) and x != j]
    return out


def main(csv_path, seeds=SEEDS):
    dates, _, bars = load_days(csv_path)
    end = next(i for i, d in enumerate(dates) if d >= OOS_START)   # 2026 is never traded
    bars = bars[:end]                                                # and never even passed in
    info = day_info(bars, end)
    print(f"in-sample {dates[0]}..{dates[end - 1]} ({end} full sessions); 2026 untouched")
    combos = [dict(zip(GRID, v)) for v in itertools.product(*GRID.values())]
    res = {}
    for c in combos:
        p = dict(PLAN, **c)
        trades = run(bars, info, p, end)
        st = compute_stats([t[3] for t in trades])
        years = {y: compute_stats([t[3] for t in trades if dates[t[0]][:4] == y])
                 for y in sorted({dates[t[0]][:4] for t in trades})}
        pfs = baseline(bars, p, trades, seeds)
        beat = float(np.mean(np.array(pfs) < st["pf"]) * 100)
        pf2 = compute_stats([t[3] for t in run(bars, info, dict(p, cost_mult=2.0), end)])["pf"]
        why = {}
        for t in trades:
            why[t[4]] = why.get(t[4], 0) + 1
        res[vid(c)] = dict(trades=trades, st=st, years=years, pfs=pfs, beat=beat, pf2=pf2, why=why)
    variations, npass = [], 0
    for c in combos:
        r = res[vid(c)]
        st, years = r["st"], r["years"]
        nb = [res[vid(n)]["st"]["pf"] for n in neighbours(c)]
        checks = {
            "pf_1.2": st["pf"] >= 1.2,
            "trades_150": st["n"] >= 150,
            "profit_2024": years.get("2024", {}).get("tot_r", 0) > 0,
            "profit_2025": years.get("2025", {}).get("tot_r", 0) > 0,
            "dd_15R": st["dd_r"] <= 15,
            "beats_random_95": r["beat"] >= 95,
        }
        passed = all(checks.values())
        npass += passed
        variations.append(make_variation(
            vid(c), label_of(c), c,
            [[dates[t[0]], t[1], t[2], t[3], t[4]] for t in r["trades"]], checks, passed,
            baseline=dict(kind="random entry", runs=seeds, pf_median=round(float(np.median(r["pfs"])), 4),
                          beats_pct=r["beat"]),
            extra=dict(pf_cost_2x=round(r["pf2"], 4), exits=r["why"],
                       neighbour_pfs=[round(x, 3) for x in nb])))
        print(f"{label_of(c):70s} n={st['n']:3d} PF={st['pf']:.2f} R={st['tot_r']:+6.1f} DD={st['dd_r']:5.1f} "
              f"2024={years.get('2024', {}).get('tot_r', 0):+6.1f} 2025={years.get('2025', {}).get('tot_r', 0):+6.1f} "
              f"rand {r['beat']:5.1f}% 2x {r['pf2']:.2f}  {'PASS' if passed else 'fail'}")
    print(f"passed: {npass} of {len(combos)}  (tries before this test: {TRIES_BEFORE}, now {TRIES_BEFORE + len(combos)})")
    if seeds != SEEDS:
        print(f"quick run with {seeds} seeds: no files written")
        return
    return dict(dates=dates, end=end, variations=variations, npass=npass, csv=csv_path)


def save(out, summary, next_step):
    dates, end = out["dates"], out["end"]
    path = write_results(dict(
        test_id=TEST_ID, run_date="2026-12-14", kind="backtest",
        market="US500", symbol="US500m", strategy="Opening drive pullback",
        strategy_id="DRIVEPB", version="v1",
        period="in_sample", data=dict(file=Path(out["csv"]).name, **{"from": dates[0]}, to=dates[end - 1], days=end),
        costs=dict(spread_pts=PLAN["spread"], slippage_pts_per_side=PLAN["slip"],
                   swap="none, every trade flat by 15:59 New York"),
        script="backtests/us500_drive_pullback_backtest.py",
        pass_bar=dict(text=PASS_BAR_TEXT, checks=CHECK_LABELS),
        fixed_settings=dict(PLAN, tries_before=TRIES_BEFORE), grid=GRID,
        verdict="pass" if out["npass"] else "fail",
        summary=summary, next=next_step, variations=out["variations"]))
    print("standard results file ->", path)


if __name__ == "__main__":
    argv = sys.argv[1:]
    opt = {k: argv[argv.index(k) + 1] for k in ("--seeds", "--summary", "--next") if k in argv}
    args = [a for a in argv if not a.startswith("--") and a not in opt.values()]
    n_seeds = int(opt.get("--seeds", SEEDS))
    o = main(args[0] if args else "data/US500m_M1_202312140000_202612141141.csv", n_seeds)
    if o:
        save(o, opt.get("--summary", f"{o['npass']} of 24 planned settings passed."), opt.get("--next", ""))
