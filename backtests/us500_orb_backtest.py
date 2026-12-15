"""US500 opening range breakout (ORB), first formal test: 24 planned settings.

Plain English: for each trading day we draw a box around the first few minutes
after the New York open, trade the first break out of the box, and see whether
that makes money after costs. We try exactly the 24 settings agreed in the plan,
on Dec 2023 to Dec 2025 only. 2026 is the hidden final exam and is never traded here.

Rules (plan v1, approved by Rudolph 2026-12-14):
- Box: high/low of the first 5, 15 or 30 minutes from 9:30 New York.
- No entry before 9:45 New York (confirmed risk rule), and none after 11:30.
- Entry: first 1-minute bar that trades through the box. Stop order fill:
  the box edge, or the bar's open if it opened beyond the edge, plus slippage.
- Stop: the other side of the box, or the middle of the box.
- Exit: target at 1x / 1.5x / 2x the risk, or no target; anything still open closes at 12:00 New York.
- Skip days: box under 0.5x or over 2x the median box of the previous 20 days (GUESS),
  first Friday of the month (jobs report, GUESS), US holidays and half days.
- Costs: 0.60 points spread per trade, 0.10 points slippage on entry, stop and time exit.
  Targets are limit orders and fill exactly.
- Cautious fills: if a bar touches the stop, the stop counts as hit first, even if
  the same bar also touched the target. Only the stop is checked on the entry bar.

Pass bar (written before the test):
  profit factor >= 1.2, 150+ trades, profitable in 2024 AND in 2025,
  worst drawdown <= 15R, and better than 95% of 200 random-entry runs.
  Then (only once, later, on frozen settings): 2026 profitable with profit factor >= 1.1.

Random-entry baseline: same days as the real trades, a coin-flip direction, a random
entry minute between 9:45 and 11:30, the same stop size, target and exit time.

Usage:
    python backtests/us500_orb_backtest.py data/US500m_M1_202312140000_202612141141.csv
Writes results/2026-12-14_US500_ORB_backtest.json (detail), results/runs/2026-12-14_US500_ORB_v1.json
(standard format for the results dashboard, see backtests/results_format.py) and prints a table.
Add --seeds 20 for a quick check run (random baseline less precise; standard file is then not written).
The Strategy stress tester (research/strategy-tester/engine.js) uses the same rules;
both give identical trades on all 24 settings.
"""
from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from results_format import make_variation, write_results  # noqa: E402

NY_TZ = "America/New_York"
OOS_START = "2026-01-01"          # hidden out-of-sample period: never traded here
NB = 390                          # 1-minute bars from 9:30 to 15:59 New York

PLAN = dict(cutoff=120, exit_min=150, obey_open=True, buf=0.0, direction=0,
            min_box=0.5, max_box=2.0, skip_nfp=True, spread=0.60, slip=0.10, cost_mult=1.0)
GRID = dict(box=[5, 15, 30], target=[1.0, 1.5, 2.0, 0.0], stop_frac=[1.0, 0.5])
SEEDS = 200


# ---------- data ----------
def load_days(path: str | Path):
    """Return (dates, weekday, bars) for full NY sessions. bars: int64 [days, 390, 4] in 0.01 points."""
    df = pd.read_csv(path, sep="\t")
    df.columns = [c.strip("<>").lower() for c in df.columns]
    ts = pd.to_datetime(df["date"] + " " + df["time"], format="%Y.%m.%d %H:%M:%S").dt.tz_localize("UTC")
    ny = ts.dt.tz_convert(NY_TZ)
    df["d"] = ny.dt.strftime("%Y-%m-%d")
    df["m"] = ny.dt.hour * 60 + ny.dt.minute - 570
    s = df[(df.m >= 0) & (df.m < NB)]
    dates, wds, blocks = [], [], []
    for d, g in s.groupby("d", sort=True):
        # Full session only. Exness often has no 15:59 bar, so require bars through 15:58.
        if g.m.max() < NB - 2 or g.m.min() > 0 or len(g) < 350:
            continue
        a = np.full((NB, 4), np.nan)
        a[g.m.values] = g[["open", "high", "low", "close"]].values
        for i in range(NB):                     # fill missing minutes with a flat bar
            if np.isnan(a[i, 0]):
                a[i] = a[i - 1, 3]
        blocks.append(np.round(a * 100).astype(np.int64))
        dates.append(d)
        wds.append(pd.Timestamp(d).weekday())
    return dates, np.array(wds), np.stack(blocks)


# ---------- random numbers identical to the browser engine ----------
M32 = 0xFFFFFFFF


def _h32(x: int) -> int:
    x &= M32
    x = ((x ^ (x >> 16)) * 0x7feb352d) & M32
    x = ((x ^ (x >> 15)) * 0x846ca68b) & M32
    return (x ^ (x >> 16)) & M32


def rnd(seed: int, day: int, k: int) -> float:
    a = _h32((((seed + 1) * 0x9E3779B1) & M32) ^ day)
    return _h32(a ^ (((k + 1) * 0x85ebca6b) & M32)) / 4294967296


# ---------- engine ----------
def box_info(bars, box):
    hi = bars[:, :box, 1].max(axis=1).astype(float)
    lo = bars[:, :box, 2].min(axis=1).astype(float)
    size = hi - lo
    med = np.full(len(bars), np.nan)
    for d in range(20, len(bars)):
        med[d] = np.median(size[d - 20:d])      # previous 20 days only: no look-ahead
    return hi, lo, size, med


def eligible_days(dates, wds, size, med, p, end):
    ok = []
    for d in range(end):
        if size[d] <= 0:
            continue
        m = med[d]
        if not np.isnan(m) and m > 0:
            r = size[d] / m
            if p["min_box"] > 0 and r < p["min_box"]:
                continue
            if p["max_box"] < 4 and r > p["max_box"]:
                continue
        if p["skip_nfp"] and wds[d] == 4 and int(dates[d][8:10]) <= 7:
            continue
        ok.append(d)
    return ok


def trade_day(B, p, H, L, size, rand=None):
    """Simulate one day's trade on bars B [390,4]. Returns (dir, entry_bar, R, points, reason) or None."""
    slip = round(p["slip"] * 100 * p["cost_mult"])
    spread = p["spread"] * 100 * p["cost_mult"]
    buf = p["buf"] * 100
    start = max(p["box"], 15 if p["obey_open"] else 0)
    cut = min(p["cutoff"], NB - 1)
    exit_at = min(p["exit_min"], NB) - 1
    if rand is None:
        up, dn = H + buf, L - buf
        seg = B[start:min(cut, exit_at + 1)]
        u = (seg[:, 1] >= up) if p["direction"] != -1 else np.zeros(len(seg), bool)
        w = (seg[:, 2] <= dn) if p["direction"] != 1 else np.zeros(len(seg), bool)
        hit = np.flatnonzero(u | w)
        if len(hit) == 0:
            return None
        k = hit[0]
        i = start + k
        op = B[i, 0]
        if u[k] and w[k]:
            d = 1 if op >= up else -1 if op <= dn else (1 if up - op <= op - dn else -1)
        else:
            d = 1 if u[k] else -1
        entry = (max(op, up) + slip) if d == 1 else (min(op, dn) - slip)
    else:
        d, i = rand
        if i > exit_at:
            return None
        entry = B[i, 0] + d * slip
    stop_dist = p["stop_frac"] * size
    stop = entry - d * stop_dist if rand else (H - stop_dist if d == 1 else L + stop_dist)
    risk = d * (entry - stop)
    if risk <= 0:
        risk = max(1, stop_dist)
        stop = entry - d * risk
    tgt = entry + d * p["target"] * risk if p["target"] > 0 else None
    exit_px, why = None, ""
    if (d == 1 and B[i, 2] <= stop) or (d == -1 and B[i, 1] >= stop):
        exit_px, why = stop - d * slip, "stop"
    else:
        seg = B[i + 1:exit_at + 1]
        if len(seg):
            o, h, lw = seg[:, 0], seg[:, 1], seg[:, 2]
            gap = (o <= stop) if d == 1 else (o >= stop)
            st = (lw <= stop) if d == 1 else (h >= stop)
            tg = np.zeros(len(seg), bool) if tgt is None else ((h >= tgt) if d == 1 else (lw <= tgt))
            anyhit = np.flatnonzero(gap | st | tg)
            if len(anyhit):
                j = anyhit[0]
                if gap[j]:
                    exit_px, why = o[j] - d * slip, "gap"
                elif st[j]:
                    exit_px, why = stop - d * slip, "stop"
                else:
                    exit_px, why = tgt, "target"
    if exit_px is None:
        exit_px, why = B[exit_at, 3] - d * slip, "time"
    pts = d * (exit_px - entry) - spread
    return d, i, pts / risk, pts / 100, why


def stats(rs):
    rs = np.asarray(rs, float)
    if len(rs) == 0:
        return dict(n=0, win=0.0, pf=0.0, tot_r=0.0, avg_r=0.0, dd_r=0.0, avg_win=0.0, avg_loss=0.0)
    gw, gl = rs[rs > 0].sum(), -rs[rs <= 0].sum()
    cum = np.cumsum(rs)
    dd = float((np.maximum.accumulate(np.maximum(cum, 0)) - cum).max())
    return dict(n=len(rs), win=float((rs > 0).mean() * 100), pf=float(gw / gl) if gl > 0 else 99.0,
                tot_r=float(cum[-1]), avg_r=float(rs.mean()), dd_r=dd,
                avg_win=float(rs[rs > 0].mean()) if (rs > 0).any() else 0.0,
                avg_loss=float(rs[rs <= 0].mean()) if (rs <= 0).any() else 0.0)


def run(dates, wds, bars, p, end):
    H, L, size, med = box_info(bars, p["box"])
    trades = []
    for d in eligible_days(dates, wds, size, med, p, end):
        t = trade_day(bars[d], p, H[d], L[d], size[d])
        if t:
            trades.append((d,) + t)
    return trades, (H, L, size)


def baseline(bars, p, trades, box_arrays, seeds=SEEDS):
    H, L, size = box_arrays
    start = max(p["box"], 15 if p["obey_open"] else 0)
    span = max(1, min(p["cutoff"], NB - 1) - start)
    pfs = []
    for s in range(seeds):
        rs = []
        for t in trades:
            d = t[0]
            side = p["direction"] if p["direction"] else (1 if rnd(s, d, 0) < 0.5 else -1)
            r = trade_day(bars[d], p, H[d], L[d], size[d], rand=(side, start + int(rnd(s, d, 1) * span)))
            if r:
                rs.append(r[2])
        pfs.append(stats(rs)["pf"])
    return pfs


def judge(st, years, beat):
    y24, y25 = years.get("2024", {}), years.get("2025", {})
    checks = {
        "pf_1.2": st["pf"] >= 1.2,
        "trades_150": st["n"] >= 150,
        "profit_2024": y24.get("tot_r", 0) > 0,
        "profit_2025": y25.get("tot_r", 0) > 0,
        "dd_15R": st["dd_r"] <= 15,
        "beats_random_95": beat >= 95,
    }
    return checks, all(checks.values())


PASS_BAR_TEXT = [
    "Profit factor 1.2 or more after costs",
    "150 or more trades",
    "Profitable in 2024 and in 2025, each on its own",
    "Worst drawdown 15R or less",
    "Better than 95% of 200 random-entry runs",
    "Later, once only, on frozen settings: 2026 profitable with profit factor 1.1 or more",
]
CHECK_LABELS = {"pf_1.2": "PF >= 1.2", "trades_150": "150+ trades", "profit_2024": "2024 profitable",
                "profit_2025": "2025 profitable", "dd_15R": "Drawdown <= 15R", "beats_random_95": "Beats 95% random"}


def label_of(box, target, stop_frac):
    tg = f"{target:g}R target" if target else "time exit"
    return f"{box} min box, {tg}, stop {'other side' if stop_frac == 1 else 'middle'}"


def main(csv_path, seeds=SEEDS):
    dates, wds, bars = load_days(csv_path)
    end = next(i for i, d in enumerate(dates) if d >= OOS_START)   # 2026 is never traded
    print(f"{len(dates)} full sessions; in-sample {dates[0]}..{dates[end - 1]} ({end} days); 2026 untouched")
    rows, variations = [], []
    for box, target, stop_frac in itertools.product(GRID["box"], GRID["target"], GRID["stop_frac"]):
        p = dict(PLAN, box=box, target=target, stop_frac=stop_frac)
        trades, arrs = run(dates, wds, bars, p, end)
        rs = [t[3] for t in trades]
        st = stats(rs)
        years = {}
        for y in sorted({dates[t[0]][:4] for t in trades}):
            years[y] = stats([t[3] for t in trades if dates[t[0]][:4] == y])
        pfs = baseline(bars, p, trades, arrs, seeds)
        beat = float(np.mean(np.array(pfs) < st["pf"]) * 100)
        stress, _ = run(dates, wds, bars, dict(p, cost_mult=2.0), end)
        checks, passed = judge(st, years, beat)
        why = {}
        for t in trades:
            why[t[5]] = why.get(t[5], 0) + 1
        rows.append(dict(box=box, target=target, stop_frac=stop_frac, **st, years=years,
                         random_pf_median=float(np.median(pfs)), beats_random_pct=beat,
                         pf_cost_2x=stats([t[3] for t in stress])["pf"], exits=why,
                         checks=checks, passed=passed,
                         trades=[[dates[t[0]], t[1], int(t[2]), round(t[3], 4)] for t in trades]))
        variations.append(make_variation(
            f"box{box}_t{target:g}_s{stop_frac:g}", label_of(box, target, stop_frac),
            dict(box=box, target=target, stop_frac=stop_frac),
            [[dates[t[0]], t[2], t[1], t[3], t[5]] for t in trades], checks, passed,
            baseline=dict(kind="random entry", runs=seeds, pf_median=round(float(np.median(pfs)), 4),
                          beats_pct=beat),
            extra=dict(pf_cost_2x=round(stats([t[3] for t in stress])["pf"], 4), exits=why)))
        tg = f"{target}R" if target else "time"
        print(f"box {box:>2}m target {tg:>5} stop {'side' if stop_frac == 1 else 'mid ':>4}: "
              f"n={st['n']:3d} PF={st['pf']:.2f} R={st['tot_r']:+6.1f} DD={st['dd_r']:5.1f} "
              f"2024={years.get('2024', {}).get('tot_r', 0):+6.1f} 2025={years.get('2025', {}).get('tot_r', 0):+6.1f} "
              f"beats random {beat:5.1f}%  {'PASS' if passed else 'fail'}")
    if seeds != SEEDS:
        print(f"quick run with {seeds} seeds: no files written")
        return
    std = write_results(dict(
        test_id="2026-12-14_US500_ORB_v1", run_date="2026-12-14", kind="backtest",
        market="US500", symbol="US500m", strategy="Opening range breakout", strategy_id="ORB", version="v1",
        period="in_sample", data=dict(file=Path(csv_path).name, **{"from": dates[0]}, to=dates[end - 1], days=end),
        costs=dict(spread_pts=PLAN["spread"], slippage_pts_per_side=PLAN["slip"],
                   swap="none, every trade flat by 12:00 New York"),
        script="backtests/us500_orb_backtest.py",
        pass_bar=dict(text=PASS_BAR_TEXT, checks=CHECK_LABELS),
        fixed_settings=PLAN, grid=GRID,
        verdict="pass" if any(v["passed"] for v in variations) else "fail",
        summary=("None of the 24 planned settings passed. Best: 30 min box, time exit, stop other side "
                 "(PF 1.16, +23R) but 2025 only +1R. 5 and 15 min boxes lost money in 2024 at every setting."),
        next="Log as failed; move to the US500 gap fade without adding ORB variations.",
        variations=variations))
    print("standard results file ->", std)
    out = Path(__file__).resolve().parents[1] / "results" / "2026-12-14_US500_ORB_backtest.json"
    json.dump(dict(data=Path(csv_path).name, in_sample=[dates[0], dates[end - 1]], days=end,
                   plan=PLAN, grid=GRID, seeds=SEEDS, results=rows), open(out, "w"), indent=1)
    print("passed:", sum(r["passed"] for r in rows), "of", len(rows), "->", out)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    n_seeds = int(sys.argv[sys.argv.index("--seeds") + 1]) if "--seeds" in sys.argv else SEEDS
    if "--seeds" in sys.argv:
        args = [a for a in args if a != str(n_seeds)]
    main(args[0] if args else "data/US500m_M1_202312140000_202612141141.csv", n_seeds)
