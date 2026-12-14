"""US500 "first 30 minutes predicts the last 30 minutes" (intraday momentum), first test: 24 planned settings.

Plain English: research on the S&P 500 found that if the market is up by 10:00 New York
(compared with yesterday's close), the last half hour of the day tends to go up too, and
vice versa. We check whether that still works on the Exness US500 CFD after costs: at 15:30
we trade in the direction the morning (or the 15:00-15:30 move) points, and close at 15:59.
Exactly 24 settings, written down before any result was seen, on Dec 2023 to Dec 2025 only.
2026 is the hidden final exam and is never loaded here.

Rules: see results/plans/2026-12-14_US500_LastHalfHour_v1_plan.md (committed before the run).
- Entry: market order at the 15:30 NY bar's open, in the signal's direction. One trade a day.
- Exit: close of the 15:58 bar (Exness often has no 15:59 bar). Flat 61+ min before rollover.
- Stop: fixed 0.10 / 0.20 / 0.30 x ATR from entry (ATR = average 9:30-16:00 range of the
  previous 20 full sessions). No target.
- Signals: "pc10" prev close -> 10:00; "op10" 9:30 open -> 10:00; "both" pc10 and the
  15:00 -> 15:30 move agree; "r12" 15:00 -> 15:30 only. Size filter "big": the move(s) must be
  bigger than their own median absolute size over the previous 20 days.
- Costs: 0.60 points spread per trade, 0.10 points slippage on entry, stop and time exit.
- Cautious fills: stop checked on the entry bar; a bar that opens past the stop exits at its open.

Fixed pass bar (same for every test from 2026-12-14): PF >= 1.2 after costs, 150+ trades,
profitable in 2024 AND 2025, worst drawdown <= 15R, better than 95% of 200 random-entry runs.
Then once, on frozen settings: 2026 PF >= 1.1, then the demo forward test.

Random-entry baseline: same days, coin-flip direction, same 15:30 entry, same stop and exit.

Usage:
    python backtests/us500_last_half_hour_backtest.py data/US500m_M1_202312140000_202612141141.csv
Writes results/runs/2026-12-14_US500_LastHalfHour_v1.json. Add --seeds 20 for a quick check (no file written).
"""
from __future__ import annotations

import itertools
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from results_format import compute_stats, make_variation, write_results  # noqa: E402
from us500_orb_backtest import OOS_START, load_days, rnd  # noqa: E402

TEST_ID = "2026-12-14_US500_LastHalfHour_v1"
# bar index = minutes after 9:30 NY
PLAN = dict(sig_end=29, r12_from=329, r12_to=359, entry_bar=360, exit_bar=388, atr_days=20,
            med_days=20, spread=0.60, slip=0.10, cost_mult=1.0)
GRID = dict(signal=["pc10", "op10", "both", "r12"], size=["any", "big"], stop=[0.10, 0.20, 0.30])
SEEDS = 200
TRIES_BEFORE = 48


# ---------- signals (all known by 15:30, past data only) ----------
def signals(dates, bars, end):
    """Per day: dict(pc10, op10, r12, atr) in 0.01 points; pc10 None if the previous session isn't the previous business day."""
    rng = (bars[:, :, 1].max(axis=1) - bars[:, :, 2].min(axis=1)).astype(float)
    out = [None] * end
    for d in range(PLAN["atr_days"], end):
        B = bars[d]
        pc10 = None
        if np.busday_count(np.datetime64(dates[d - 1]), np.datetime64(dates[d])) == 1:
            pc10 = float(B[PLAN["sig_end"], 3] - bars[d - 1, PLAN["exit_bar"], 3])
        out[d] = dict(pc10=pc10,
                      op10=float(B[PLAN["sig_end"], 3] - B[0, 0]),
                      r12=float(B[PLAN["r12_to"], 3] - B[PLAN["r12_from"], 3]),
                      atr=rng[d - PLAN["atr_days"]:d].mean())
    return out


def medians(info, key, end):
    """Median |move| over the previous 20 days that had the move (past only)."""
    med, hist = [None] * end, []
    for d in range(end):
        v = info[d][key] if info[d] else None
        if len(hist) >= PLAN["med_days"]:
            med[d] = float(np.median(hist[-PLAN["med_days"]:]))
        if v is not None:
            hist.append(abs(v))
    return med


def direction(d, inf, p, meds):
    """+1 / -1 / None for day d under settings p."""
    if inf is None:
        return None
    keys = {"pc10": ["pc10"], "op10": ["op10"], "both": ["pc10", "r12"], "r12": ["r12"]}[p["signal"]]
    vals = [inf[k] for k in keys]
    if any(v is None or v == 0 for v in vals):
        return None
    sides = {int(np.sign(v)) for v in vals}
    if len(sides) != 1:
        return None
    if p["size"] == "big":
        for k, v in zip(keys, vals):
            m = meds[k][d]
            if m is None or abs(v) <= m:
                return None
    return sides.pop()


def sim(B, side, risk, p):
    """Enter 15:30 open, stop at risk, exit 15:58 close. Returns (R, reason)."""
    slip = round(p["slip"] * 100 * p["cost_mult"])
    spread = p["spread"] * 100 * p["cost_mult"]
    i, x = PLAN["entry_bar"], PLAN["exit_bar"]
    entry = B[i, 0] + side * slip
    stop = entry - side * risk
    seg = B[i:x + 1]
    o, h, lw = seg[:, 0], seg[:, 1], seg[:, 2]
    gap = (o <= stop) if side == 1 else (o >= stop)
    gap[0] = False                                   # entry bar opens at entry by definition
    st = (lw <= stop) if side == 1 else (h >= stop)
    hit = np.flatnonzero(gap | st)
    if len(hit):
        j = hit[0]
        px, why = (o[j], "gap") if gap[j] else (stop, "stop")
        px -= side * slip
    else:
        px, why = B[x, 3] - side * slip, "time"
    return (side * (px - entry) - spread) / risk, why


def run(bars, info, meds, p, end):
    out = []
    for d in range(end):
        s = direction(d, info[d], p, meds)
        if s is None:
            continue
        risk = float(np.ceil(p["stop"] * info[d]["atr"]))
        r, why = sim(bars[d], s, risk, p)
        out.append((d, s, PLAN["entry_bar"], r, why, risk))
    return out


def baseline(bars, p, trades, seeds=SEEDS):
    pfs = []
    for s in range(seeds):
        rs = [sim(bars[t[0]], 1 if rnd(s, t[0], 0) < 0.5 else -1, t[5], p)[0] for t in trades]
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
SIG_LABEL = {"pc10": "prev close to 10:00", "op10": "9:30 open to 10:00",
             "both": "prev close to 10:00 + 15:00-15:30 agree", "r12": "15:00-15:30 only"}


def vid(c):
    return f"{c['signal']}_{c['size']}_s{c['stop']:g}"


def label_of(c):
    return f"{SIG_LABEL[c['signal']]}, {'big moves only' if c['size'] == 'big' else 'any move'}, stop {c['stop']:g} ATR"


def neighbours(c):
    out = []
    for k in ("signal", "size"):
        out += [dict(c, **{k: v}) for v in GRID[k] if v != c[k]]
    si = GRID["stop"].index(c["stop"])
    out += [dict(c, stop=GRID["stop"][j]) for j in (si - 1, si + 1) if 0 <= j < len(GRID["stop"])]
    return out


def main(csv_path, seeds=SEEDS):
    dates, _, bars = load_days(csv_path)
    end = next(i for i, d in enumerate(dates) if d >= OOS_START)   # 2026 is never traded
    bars = bars[:end]                                                # and never even passed in
    info = signals(dates, bars, end)
    meds = {k: medians(info, k, end) for k in ("pc10", "op10", "r12")}
    print(f"in-sample {dates[0]}..{dates[end - 1]} ({end} full sessions); 2026 untouched")
    combos = [dict(signal=a, size=b, stop=c) for a, b, c in itertools.product(*GRID.values())]
    res = {}
    for c in combos:
        p = dict(PLAN, **c)
        trades = run(bars, info, meds, p, end)
        st = compute_stats([t[3] for t in trades])
        years = {y: compute_stats([t[3] for t in trades if dates[t[0]][:4] == y])
                 for y in sorted({dates[t[0]][:4] for t in trades})}
        pfs = baseline(bars, p, trades, seeds)
        beat = float(np.mean(np.array(pfs) < st["pf"]) * 100)
        pf2 = compute_stats([t[3] for t in run(bars, info, meds, dict(p, cost_mult=2.0), end)])["pf"]
        why = {}
        for t in trades:
            why[t[4]] = why.get(t[4], 0) + 1
        hit = float(np.mean([t[3] > 0 for t in trades]) * 100) if trades else 0.0
        res[vid(c)] = dict(trades=trades, st=st, years=years, pfs=pfs, beat=beat, pf2=pf2, why=why, hit=hit)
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
            baseline=dict(kind="random direction", runs=seeds, pf_median=round(float(np.median(r["pfs"])), 4),
                          beats_pct=r["beat"]),
            extra=dict(pf_cost_2x=round(r["pf2"], 4), exits=r["why"],
                       neighbour_pfs=[round(x, 3) for x in nb])))
        print(f"{label_of(c):62s} n={st['n']:3d} PF={st['pf']:.2f} R={st['tot_r']:+6.1f} DD={st['dd_r']:5.1f} "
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
        market="US500", symbol="US500m", strategy="First 30 min predicts last 30 min",
        strategy_id="LASTHALF", version="v1",
        period="in_sample", data=dict(file=Path(out["csv"]).name, **{"from": dates[0]}, to=dates[end - 1], days=end),
        costs=dict(spread_pts=PLAN["spread"], slippage_pts_per_side=PLAN["slip"],
                   swap="none, every trade flat by 15:59 New York"),
        script="backtests/us500_last_half_hour_backtest.py",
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
