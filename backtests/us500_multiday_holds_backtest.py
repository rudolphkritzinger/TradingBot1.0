"""US500 ideas 1-4 retested with multi-day holds (v1): 32 planned settings.

Plain English: the four intraday ideas lost because their moves over a few hours were tiny next to
trading costs. Here we keep each idea's entry exactly as before but hold the trade for 1, 2, 3 or 5
trading days, so the moves are bigger. Two new costs come with that: the overnight fee (swap) and
weekend rules (we must be flat by Friday 21:00 SA time). Because the US500 rose in 2024-25, every
setting is also compared with taking the same trades always long, and with random directions.
Dec 2023 to Dec 2025 only; 2026 is never loaded.

Plan (committed before the run): results/plans/2026-12-15_US500_MultiDayHolds_v1_plan.md
- Entries (fixed, middle settings): ORB 15-min box; gap fade 0.25 ATR at 9:45; prev-close-to-10:00
  signal entered 15:30; drive 0.10 ATR with a 50% pullback limit.
- Hold: exit at the 15:58 bar close of the 1st/2nd/3rd/5th session after entry. Forced exits: Friday
  19:00 UTC (weekend rule) and the last full session before a holiday or half day.
- Stop: the strategy's original stop, or 1.0 ATR. Walked through every 1-minute bar, overnight included.
- Costs: 0.60 spread, 0.10 slippage per side (none on limit entries), swap ESTIMATE 0.02% of price per
  night for long and short (no triple: nothing is held over Friday). One position at a time.

Pass bar: PF >= 1.2 after costs, 150+ trades, profitable in 2024 AND 2025, worst drawdown <= 15R,
beats 95% of 200 random-direction runs, and total R above the same trades taken always long.
Then once, on frozen settings: 2026 PF >= 1.1, then the demo forward test.

Usage:
    python backtests/us500_multiday_holds_backtest.py data/US500m_M1_202312140000_202612141141.csv
Writes results/runs/2026-12-15_US500_MultiDayHolds_v1.json. Add --seeds 20 for a quick check (no file written).
"""
from __future__ import annotations

import itertools
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from results_format import compute_stats, make_variation, write_results  # noqa: E402
import us500_orb_backtest as orb  # noqa: E402
import us500_gap_fade_backtest as gf  # noqa: E402
import us500_last_half_hour_backtest as lh  # noqa: E402
import us500_drive_pullback_backtest as dp  # noqa: E402

TEST_ID = "2026-12-15_US500_MultiDayHolds_v1"
PLAN = dict(spread=0.60, slip=0.10, swap_pct_per_night=0.02, swap_mult=1.0, cost_mult=1.0,
            wide_stop_atr=1.0, close_bar=388, friday_cut_utc="19:00", atr_days=20)
GRID = dict(strategy=["ORB", "GAPFADE", "LASTHALF", "DRIVEPB"], hold=[1, 2, 3, 5], stop=["original", "wide"])
SEEDS = 200
TRIES_BEFORE = 120
NAMES = {"ORB": "Opening range breakout", "GAPFADE": "Gap fade", "LASTHALF": "First 30 min predicts last 30",
         "DRIVEPB": "Opening drive pullback"}


# ---------- data ----------
def raw_bars(csv_path):
    """Continuous 1-minute bars before 2026 (NY): t (UTC minutes), o, h, l, c in 0.01 points."""
    df = pd.read_csv(csv_path, sep="\t")
    df.columns = [c.strip("<>").lower() for c in df.columns]
    ts = pd.to_datetime(df["date"] + " " + df["time"], format="%Y.%m.%d %H:%M:%S").dt.tz_localize("UTC")
    keep = (ts < pd.Timestamp(orb.OOS_START, tz=orb.NY_TZ).tz_convert("UTC")).values
    t = ts[keep].values.astype("datetime64[m]").astype(np.int64)
    px = {k: np.round(df[k].values[keep] * 100).astype(np.int64) for k in ("open", "high", "low", "close")}
    return t, px["open"], px["high"], px["low"], px["close"]


def utc_min(day, hm, tz):
    return pd.Timestamp(f"{day} {hm}", tz=tz).tz_convert("UTC").value // 60_000_000_000


# ---------- entries: (day, side, session bar, entry price, original risk) ----------
def entries_orb(dates, wds, bars, end):
    p = dict(orb.PLAN, box=15, target=0.0, stop_frac=1.0)
    H, L, size, med = orb.box_info(bars, 15)
    slip = round(p["slip"] * 100)
    out = {}
    for d in orb.eligible_days(dates, wds, size, med, p, end):
        B, up, dn = bars[d], H[d], L[d]
        seg = B[15:p["cutoff"]]
        u, w = seg[:, 1] >= up, seg[:, 2] <= dn
        hit = np.flatnonzero(u | w)
        if not len(hit):
            continue
        k = hit[0]
        i, op = 15 + k, B[15 + k, 0]
        if u[k] and w[k]:
            s = 1 if op >= up else -1 if op <= dn else (1 if up - op <= op - dn else -1)
        else:
            s = 1 if u[k] else -1
        entry = (max(op, up) + slip) if s == 1 else (min(op, dn) - slip)
        stop = L[d] if s == 1 else H[d]
        risk = s * (entry - stop)
        if risk <= 0:
            risk = max(1, size[d])
        out[d] = (s, i, float(entry), float(risk))
    return out


def entries_gapfade(dates, bars, end):
    info = gf.day_info(dates, bars, end)
    p = dict(gf.PLAN, gap=0.25, entry="945", target="full", stop="extreme")
    slip = round(p["slip"] * 100)
    out = {}
    for d in range(end):
        t = gf.trade_day(bars[d], info[d], p)
        if t:
            s, i, risk = t[0], t[1], t[5]
            out[d] = (s, i, float(bars[d][i, 0] + s * slip), float(risk))
    return out


def entries_lasthalf(dates, bars, end):
    info = lh.signals(dates, bars, end)
    meds = {k: lh.medians(info, k, end) for k in ("pc10", "op10", "r12")}
    p = dict(lh.PLAN, signal="pc10", size="any", stop=0.20)
    slip = round(p["slip"] * 100)
    i = lh.PLAN["entry_bar"]
    out = {}
    for d in range(end):
        s = lh.direction(d, info[d], p, meds)
        if s is not None:
            out[d] = (s, i, float(bars[d][i, 0] + s * slip), float(np.ceil(0.20 * info[d]["atr"])))
    return out


def entries_drivepb(bars, end):
    info = dp.day_info(bars, end)
    out = {}
    for d in range(end):
        inf = info[d]
        if inf is None or abs(inf["drive"]) < 0.10 * inf["atr"]:
            continue
        s, op, ext, atr = inf["side"], inf["op"], inf["ext"], inf["atr"]
        lvl = ext - s * 0.50 * abs(ext - op)
        B = bars[d]
        seg = B[dp.PLAN["win_from"]:dp.PLAN["win_to"] + 1]
        hit = np.flatnonzero((seg[:, 2] <= lvl) if s == 1 else (seg[:, 1] >= lvl))
        if not len(hit):
            continue
        i = dp.PLAN["win_from"] + hit[0]
        o = float(B[i, 0])
        entry = min(o, lvl) if s == 1 else max(o, lvl)
        risk = float(np.ceil(max(s * (entry - op), 0.10 * atr)))
        out[d] = (s, i, entry, risk)
    return out


# ---------- multi-day walk ----------
class Market:
    def __init__(self, csv_path, dates, bars, end):
        self.dates, self.bars, self.end = dates, bars, end
        self.t, self.o, self.h, self.l, self.c = raw_bars(csv_path)
        self.open930 = [utc_min(d, "09:30", orb.NY_TZ) for d in dates[:end]]
        rng = (bars[:, :, 1].max(axis=1) - bars[:, :, 2].min(axis=1)).astype(float)
        self.atr = [rng[d - 20:d].mean() if d >= 20 else None for d in range(end)]
        self.fri = [pd.Timestamp(d).weekday() == 4 for d in dates[:end]]
        self.next_ok = [d + 1 < end and np.busday_count(np.datetime64(dates[d]), np.datetime64(dates[d + 1])) == 1
                        for d in range(end)]

    def plan_exit(self, k, entry_bar, hold):
        """(index of exit bar in raw arrays, exit session, reason) or None if no legal hold."""
        entry_ts = self.open930[k] + entry_bar
        for j in range(hold + 1):
            d = k + j
            if d >= self.end:
                return None
            if self.fri[d]:
                cut = utc_min(self.dates[d], PLAN["friday_cut_utc"], "UTC")
                if cut <= entry_ts + 1:
                    return None
                return np.searchsorted(self.t, cut, "left") - 1, d, "friday"
            close_ts = self.open930[d] + PLAN["close_bar"]
            if j == hold:
                return np.searchsorted(self.t, close_ts, "right") - 1, d, "time"
            if not self.next_ok[d]:
                return np.searchsorted(self.t, close_ts, "right") - 1, d, "holiday"
        return None

    def walk(self, k, entry_bar, side, entry, risk, ex, p):
        """R after spread, slippage and swap. ex = (raw exit index, exit session, reason)."""
        slip = round(p["slip"] * 100 * p["cost_mult"])
        spread = p["spread"] * 100 * p["cost_mult"]
        i0 = np.searchsorted(self.t, self.open930[k] + entry_bar, "left")
        i1, d1, why = ex
        stop = entry - side * risk
        if (side == 1 and self.l[i0] <= stop) or (side == -1 and self.h[i0] >= stop):
            px, why = stop - side * slip, "stop"
        else:
            o, h, lw = self.o[i0 + 1:i1 + 1], self.h[i0 + 1:i1 + 1], self.l[i0 + 1:i1 + 1]
            gap = (o <= stop) if side == 1 else (o >= stop)
            st = (lw <= stop) if side == 1 else (h >= stop)
            hit = np.flatnonzero(gap | st)
            if len(hit):
                j = hit[0]
                px, why = (o[j], "gap") if gap[j] else (stop, "stop")
                px -= side * slip
            else:
                px = self.c[i1] - side * slip
        nights = d1 - k                                  # rollovers crossed (never over a weekend)
        swap = nights * entry * p["swap_pct_per_night"] / 100 * p["swap_mult"]
        return (side * (px - entry) - spread - swap) / risk, why


def run(mkt, ents, p):
    """Trades: (day, side, entry bar, R, reason, risk, exit tuple, entry_price)."""
    out, free = [], 0
    for k in sorted(ents):
        if k < free or mkt.atr[k] is None:
            continue
        s, i, entry, risk0 = ents[k]
        risk = float(np.ceil(p["wide_stop_atr"] * mkt.atr[k])) if p["stop"] == "wide" else risk0
        ex = mkt.plan_exit(k, i, p["hold"])
        if ex is None:
            continue
        r, why = mkt.walk(k, i, s, entry, risk, ex, p)
        out.append((k, s, i, r, why, risk, ex))
        free = ex[1] + 1
    return out


def mirror(mkt, trades, p, side_fn):
    """Same entry times, stops and exits with another direction (random or always long)."""
    slip = round(p["slip"] * 100 * p["cost_mult"])
    rs = []
    for t in trades:
        k, i, risk, ex = t[0], t[2], t[5], t[6]
        s = side_fn(k)
        rs.append(mkt.walk(k, i, s, float(mkt.bars[k][i, 0] + s * slip), risk, ex, p)[0])
    return rs


PASS_BAR_TEXT = [
    "Profit factor 1.2 or more after spread, slippage and swap (fixed bar)",
    "150 or more trades",
    "Profitable in 2024 and in 2025, each on its own",
    "Worst drawdown 15R or less",
    "Better than 95% of 200 random-direction runs",
    "Total R above the same trades taken always long (drift check for multi-day holds)",
    "Later, once only, on frozen settings: 2026 profitable with profit factor 1.1 or more, then the demo forward test",
]
CHECK_LABELS = {"pf_1.2": "PF >= 1.2", "trades_150": "150+ trades", "profit_2024": "2024 profitable",
                "profit_2025": "2025 profitable", "dd_15R": "Drawdown <= 15R",
                "beats_random_95": "Beats 95% random", "beats_long": "Beats always-long"}


def vid(c):
    return f"{c['strategy'].lower()}_h{c['hold']}_{c['stop']}"


def label_of(c):
    st = "original stop" if c["stop"] == "original" else "1.0 ATR stop"
    return f"{NAMES[c['strategy']]}, hold {c['hold']} day{'s' if c['hold'] > 1 else ''}, {st}"


def main(csv_path, seeds=SEEDS):
    dates, wds, bars = orb.load_days(csv_path)
    end = next(i for i, d in enumerate(dates) if d >= orb.OOS_START)   # 2026 is never traded
    bars = bars[:end]
    mkt = Market(csv_path, dates, bars, end)
    ents = {"ORB": entries_orb(dates, wds, bars, end), "GAPFADE": entries_gapfade(dates, bars, end),
            "LASTHALF": entries_lasthalf(dates, bars, end), "DRIVEPB": entries_drivepb(bars, end)}
    print(f"in-sample {dates[0]}..{dates[end - 1]} ({end} sessions); 2026 untouched; signals: "
          + ", ".join(f"{k} {len(v)}" for k, v in ents.items()))
    bh = (bars[end - 1, PLAN["close_bar"], 3] / bars[20, 0, 0] - 1) * 100
    print(f"buy and hold US500 {dates[20]}..{dates[end - 1]}: {bh:+.1f}%")
    combos = [dict(zip(GRID, v)) for v in itertools.product(*GRID.values())]
    variations, npass = [], 0
    for c in combos:
        p = dict(PLAN, **c)
        trades = run(mkt, ents[c["strategy"]], p)
        rs = [t[3] for t in trades]
        st = compute_stats(rs)
        years = {y: compute_stats([t[3] for t in trades if dates[t[0]][:4] == y]) for y in ("2024", "2025")}
        pfs = [compute_stats(mirror(mkt, trades, p, lambda k, s=s: 1 if orb.rnd(s, k, 0) < 0.5 else -1))["pf"]
               for s in range(seeds)]
        beat = float(np.mean(np.array(pfs) < st["pf"]) * 100)
        long_r = compute_stats(mirror(mkt, trades, p, lambda k: 1))["tot_r"]
        pf2 = compute_stats([t[3] for t in run(mkt, ents[c["strategy"]], dict(p, cost_mult=2.0, swap_mult=2.0))])["pf"]
        pf0 = compute_stats([t[3] for t in run(mkt, ents[c["strategy"]], dict(p, cost_mult=0.0, swap_mult=0.0))])["pf"]
        why = {}
        for t in trades:
            why[t[4]] = why.get(t[4], 0) + 1
        longs = sum(t[1] == 1 for t in trades)
        checks = {
            "pf_1.2": st["pf"] >= 1.2, "trades_150": st["n"] >= 150,
            "profit_2024": years["2024"]["tot_r"] > 0, "profit_2025": years["2025"]["tot_r"] > 0,
            "dd_15R": st["dd_r"] <= 15, "beats_random_95": beat >= 95, "beats_long": st["tot_r"] > long_r,
        }
        passed = all(checks.values())
        npass += passed
        variations.append(make_variation(
            vid(c), label_of(c), c, [[dates[t[0]], t[1], t[2], t[3], t[4]] for t in trades], checks, passed,
            baseline=dict(kind="random direction", runs=seeds, pf_median=round(float(np.median(pfs)), 4), beats_pct=beat),
            extra=dict(pf_cost_2x=round(pf2, 4), pf_no_costs=round(pf0, 4), always_long_tot_r=round(long_r, 2),
                       long_share_pct=round(longs / max(1, len(trades)) * 100, 1), exits=why)))
        print(f"{label_of(c):58s} n={st['n']:3d} PF={st['pf']:.2f} R={st['tot_r']:+6.1f} DD={st['dd_r']:5.1f} "
              f"24={years['2024']['tot_r']:+6.1f} 25={years['2025']['tot_r']:+6.1f} rand {beat:5.1f}% "
              f"long {long_r:+6.1f} longs {longs / max(1, len(trades)) * 100:3.0f}% PF0 {pf0:.2f} 2x {pf2:.2f} "
              f"{'PASS' if passed else 'fail'}")
    print(f"passed: {npass} of {len(combos)}  (tries before: {TRIES_BEFORE}, now {TRIES_BEFORE + len(combos)})")
    if seeds != SEEDS:
        print(f"quick run with {seeds} seeds: no files written")
        return
    return dict(dates=dates, end=end, variations=variations, npass=npass, csv=csv_path)


def save(out, summary, next_step):
    dates, end = out["dates"], out["end"]
    path = write_results(dict(
        test_id=TEST_ID, run_date="2026-12-15", kind="backtest",
        market="US500", symbol="US500m", strategy="Ideas 1-4 with multi-day holds",
        strategy_id="MULTIDAY", version="v1",
        period="in_sample", data=dict(file=Path(out["csv"]).name, **{"from": dates[0]}, to=dates[end - 1], days=end),
        costs=dict(spread_pts=PLAN["spread"], slippage_pts_per_side=PLAN["slip"],
                   swap="ESTIMATE 0.02% of price per night, long and short; no weekend holds"),
        script="backtests/us500_multiday_holds_backtest.py",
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
        save(o, opt.get("--summary", f"{o['npass']} of 32 planned settings passed."), opt.get("--next", ""))
