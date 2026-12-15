"""US500 overnight range test, first test: 24 planned settings.

Plain English: overnight (from yesterday's 16:00 close to today's 9:30 open) the US500 makes a
high and a low. Many traders watch those two prices. We look at the first time the day session
reaches one of them after 9:45 New York and either bet it bounces off (fade) or breaks through
(break). Exactly 24 settings, written down before any result was seen, on Dec 2023 to Dec 2025
only. 2026 is the hidden final exam and is never loaded here.

Rules: see results/plans/2026-12-14_US500_OvernightRange_v1_plan.md (committed before the run).
- Overnight high/low: all bars from 16:00 NY of the previous full session (must be the previous
  business day, 100+ bars) to 9:29 today. Day qualifies if the 9:45 bar opens inside the range.
- First test: first bar 9:45-12:59 reaching the overnight high or low (both in one bar = skip).
- Direction fade / break; trigger touch (resting order at the level) / confirm (test bar closes back
  inside = fade, beyond = break; enter next bar open). Stop 0.10 / 0.20 ATR from entry.
  Exit target 1R / 2R / none; everything closes at the 15:58 bar close.
- Costs: 0.60 points spread per trade; 0.10 slippage on market/stop entries, stops and time exits.
- Cautious fills: stop only on the entry bar; stop first if a bar touches both; gap past stop exits at open.

Fixed pass bar (same for every test from 2026-12-14): PF >= 1.2 after costs, 150+ trades,
profitable in 2024 AND 2025, worst drawdown <= 15R, better than 95% of 200 random-entry runs.
Then once, on frozen settings: 2026 PF >= 1.1, then the demo forward test.

Usage:
    python backtests/us500_overnight_range_backtest.py data/US500m_M1_202312140000_202612141141.csv
Writes results/runs/2026-12-14_US500_OvernightRange_v1.json. Add --seeds 20 for a quick check (no file written).
"""
from __future__ import annotations

import itertools
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from results_format import compute_stats, make_variation, write_results  # noqa: E402
from us500_gap_fade_backtest import sim  # noqa: E402  (same cautious stop/target walk)
from us500_orb_backtest import NY_TZ, OOS_START, load_days, rnd  # noqa: E402

TEST_ID = "2026-12-14_US500_OvernightRange_v1"
# bar index = minutes after 9:30 NY
PLAN = dict(win_from=15, win_to=209, exit_bar=388, atr_days=20, min_on_bars=100,
            spread=0.60, slip=0.10, cost_mult=1.0)
GRID = dict(mode=["fade", "break"], trigger=["touch", "confirm"], stop=[0.10, 0.20], target=[1.0, 2.0, 0.0])
SEEDS = 200
TRIES_BEFORE = 96
FAR = 10 ** 12


def overnight_levels(csv_path, dates, end):
    """(high, low) in 0.01 points per in-sample day, or None. Reads only bars before 2026 (NY)."""
    df = pd.read_csv(csv_path, sep="\t")
    df.columns = [c.strip("<>").lower() for c in df.columns]
    ts = pd.to_datetime(df["date"] + " " + df["time"], format="%Y.%m.%d %H:%M:%S").dt.tz_localize("UTC")
    cut = pd.Timestamp(OOS_START, tz=NY_TZ).tz_convert("UTC")
    keep = (ts < cut).values
    t = ts[keep].values.astype("datetime64[m]").astype(np.int64)
    hi = np.round(df["high"].values[keep] * 100).astype(np.int64)
    lo = np.round(df["low"].values[keep] * 100).astype(np.int64)

    def m(d, hm):
        return pd.Timestamp(f"{d} {hm}", tz=NY_TZ).tz_convert("UTC").value // 60_000_000_000

    out = [None] * end
    for k in range(1, end):
        if np.busday_count(np.datetime64(dates[k - 1]), np.datetime64(dates[k])) != 1:
            continue
        a, z = np.searchsorted(t, m(dates[k - 1], "16:00")), np.searchsorted(t, m(dates[k], "09:30"))
        if z - a < PLAN["min_on_bars"]:
            continue
        out[k] = (int(hi[a:z].max()), int(lo[a:z].min()))
    return out


def day_info(bars, levels, end):
    rng = (bars[:, :, 1].max(axis=1) - bars[:, :, 2].min(axis=1)).astype(float)
    info = [None] * end
    w0, w1 = PLAN["win_from"], PLAN["win_to"]
    for d in range(PLAN["atr_days"], end):
        if levels[d] is None:
            continue
        onh, onl = levels[d]
        B = bars[d]
        if not (onl < B[w0, 0] < onh):
            continue
        seg = B[w0:w1 + 1]
        up, dn = seg[:, 1] >= onh, seg[:, 2] <= onl
        hit = np.flatnonzero(up | dn)
        if not len(hit):
            continue
        j = hit[0]
        if up[j] and dn[j]:
            continue
        info[d] = dict(j=w0 + j, lvl=onh if up[j] else onl, at_high=bool(up[j]),
                       atr=rng[d - PLAN["atr_days"]:d].mean())
    return info


def trade_day(B, inf, p):
    """Returns (side, entry_bar, R, reason, risk, tgt_dist) or None."""
    if inf is None:
        return None
    slip = round(p["slip"] * 100 * p["cost_mult"])
    spread = p["spread"] * 100 * p["cost_mult"]
    j, lvl, hiside = inf["j"], inf["lvl"], inf["at_high"]
    out = 1 if hiside else -1                      # direction of "through the level"
    s = -out if p["mode"] == "fade" else out
    if p["trigger"] == "touch":
        i, o = j, float(B[j, 0])
        if p["mode"] == "fade":                    # limit order at the level (or better open)
            entry = max(o, lvl) if s == -1 else min(o, lvl)
        else:                                      # stop order at the level (or worse open) + slip
            entry = (max(o, lvl) if s == 1 else min(o, lvl)) + s * slip
    else:
        if j + 1 > PLAN["win_to"] + 1:
            return None
        c = B[j, 3]
        beyond = (c > lvl) if hiside else (c < lvl)
        inside = (c < lvl) if hiside else (c > lvl)
        if (p["mode"] == "break" and not beyond) or (p["mode"] == "fade" and not inside):
            return None
        i = j + 1
        entry = float(B[i, 0]) + s * slip
    risk = float(np.ceil(p["stop"] * inf["atr"]))
    stop = entry - s * risk
    tgt = entry + s * (p["target"] * risk if p["target"] else FAR)
    px, why = sim(B, s, i, entry, stop, tgt, PLAN["exit_bar"], slip, spread)
    return s, i, (s * (px - entry) - spread) / risk, why, risk, abs(tgt - entry)


def trade_random(B, side, i, risk, tdist, p):
    slip = round(p["slip"] * 100 * p["cost_mult"])
    spread = p["spread"] * 100 * p["cost_mult"]
    entry = B[i, 0] + side * slip
    stop, tgt = entry - side * risk, entry + side * tdist
    px, _ = sim(B, side, i, entry, stop, tgt, PLAN["exit_bar"], slip, spread)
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
    return f"{c['mode']}_{c['trigger']}_s{c['stop']:g}_t{c['target']:g}"


def label_of(c):
    tg = f"target {c['target']:g}R" if c["target"] else "no target, out 15:59"
    return f"{c['mode']}, {c['trigger']}, stop {c['stop']:g} ATR, {tg}"


def neighbours(c):
    out = []
    for k, vals in GRID.items():
        j = vals.index(c[k])
        idx = (j - 1, j + 1) if k == "target" else range(len(vals))
        out += [dict(c, **{k: vals[x]}) for x in idx if 0 <= x < len(vals) and x != j]
    return out


def main(csv_path, seeds=SEEDS):
    dates, _, bars = load_days(csv_path)
    end = next(i for i, d in enumerate(dates) if d >= OOS_START)   # 2026 is never traded
    bars = bars[:end]                                                # and never even passed in
    info = day_info(bars, overnight_levels(csv_path, dates, end), end)
    print(f"in-sample {dates[0]}..{dates[end - 1]} ({end} full sessions, "
          f"{sum(x is not None for x in info)} days with a first test); 2026 untouched")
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
        print(f"{label_of(c):48s} n={st['n']:3d} PF={st['pf']:.2f} R={st['tot_r']:+6.1f} DD={st['dd_r']:5.1f} "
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
        market="US500", symbol="US500m", strategy="Overnight range test",
        strategy_id="ONRANGE", version="v1",
        period="in_sample", data=dict(file=Path(out["csv"]).name, **{"from": dates[0]}, to=dates[end - 1], days=end),
        costs=dict(spread_pts=PLAN["spread"], slippage_pts_per_side=PLAN["slip"],
                   swap="none, every trade flat by 15:59 New York"),
        script="backtests/us500_overnight_range_backtest.py",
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
