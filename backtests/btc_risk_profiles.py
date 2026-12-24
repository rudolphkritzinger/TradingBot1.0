"""Risk profiles (Safe, Balanced, Bold, Extra Bold, Extreme) for the BTC trend bot: account simulation with the bot's own brakes.

Plan (committed before the run): results/plans/2026-12-24_BTC_risk_profiles_plan.md

Plain English: takes the bot's 427 past trades, follows each one hour by hour, and replays 10,000 random three-year
stretches at different bet sizes. The daily cap, weekly cap, losing-streak pause and kill switch work as they do in
mql5/Include/TradingBot/Guard/PortfolioGuard.mqh. 2026 prices are never used.

Run:    pip install numpy pandas numba
        python backtests/btc_risk_profiles.py --data /folder/with/BTCUSDm_M1_csv
Writes: results/2026-12-24_BTC_risk_profiles.json (every number); prints the same.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
from numba import njit, prange

sys.path.insert(0, str(Path(__file__).resolve().parent))
import btc_trend_mql5_check as C  # noqa: E402
import btc_trend_step7 as S7  # noqa: E402
import niche_ideas_v1 as N  # noqa: E402
import niche_lib as L  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/2026-12-24_BTC_risk_profiles.json"
SIMS, SEED, BLOCK, YEARS = 10_000, 7, 8, 3
DAY, WEEK, YEAR = 1440, 10080, 525_960
RISKS = {"Safe": 0.25, "Balanced": 0.5, "Bold": 1.0, "Extra Bold": 2.0, "Extreme": 4.0}
DAILY_R, WEEKLY_R = (2, 3, 4), (4, 6, 8, 12)
KILLS = (12, 15, 20, 25, 30, 35, 40)
MORE_KILLS = {"Extra Bold": (45, 50, 55, 60, 65), "Extreme": (45, 50, 55, 60, 65, 70, 75, 80, 85, 90)}
CURVE = (.25, .5, 1, 1.5, 2, 2.5, 3, 3.5, 4, 5)
MAX_EXPOSURE = 3.0                                # the bot refuses a trade bigger than 3x the account
EDGE_UNSEEN, EDGE_WEAK = 69.8 / 283, 8.2 / 62      # step7.md; holdout_log.json
OFF = 1e9


# ---------------------------------------------------------------- trades as hourly paths
def build_paths(m):
    """Every backtest trade as (minutes since entry, open result in R after costs), high and low of each hour in the
    order they happened. The last point is the exit. Entry-bar shortcut copied, so these are the backtest's 427 trades."""
    end = L.to_min(L.HOLDOUT)
    trades = C.add_r(m, C.replay_mql5(m, 0, end, cautious_entry_bar=True))
    trades = [t for t in trades if t["exit_min"] < end]
    pt, pr, ps, start, info = [], [], [], [0], []
    for t in trades:
        s, risk = t["side"], abs(t["fill"] - t["init_stop"])
        i0, i1 = m.idx(t["entry_min"]), m.idx(t["exit_min"])
        cs, sw = L.m1_cost(m, i0, min(i1, len(m.t) - 1), s)
        c_r, s_r = cs / risk, sw / risk
        gross = (t["exit"] - t["fill"]) * s / risk
        dur = max(t["exit_min"] - t["entry_min"], 1)
        if i1 > i0:
            tt = m.t[i0:i1] - t["entry_min"]
            hi = ((m.h if s > 0 else m.l)[i0:i1] - t["fill"]) * s / risk
            lo = ((m.l if s > 0 else m.h)[i0:i1] - t["fill"]) * s / risk
            lo = np.maximum(lo, min(-1.0, gross))         # a price past the stop would have closed the trade
            hi = np.maximum(hi, lo)
            cut = np.flatnonzero(np.r_[True, np.diff((tt + t["entry_min"]) // 60) != 0])
            for a, b in zip(cut, np.r_[cut[1:], len(tt)]):
                kh, kl = a + int(np.argmax(hi[a:b])), a + int(np.argmin(lo[a:b]))
                for k, v in sorted([(kh, hi[kh]), (kl, lo[kl])], key=lambda x: x[0]):
                    pt.append(int(tt[k])), pr.append(v - c_r), ps.append(s_r * tt[k] / dur)
        pt.append(dur), pr.append(gross - c_r), ps.append(s_r)
        start.append(len(pt))
        info.append(dict(entry=t["entry_min"], exit=t["exit_min"], stop_pct=risk / t["fill"] * 100, stop_usd=risk,
                         r_fee=t["r"], r=gross - c_r))
    return np.array(pt, np.int64), np.array(pr), np.array(ps), np.array(start, np.int64), info


def shrink_winners(pr, start, target):
    """Scale every positive value by one factor so the average closed trade equals `target` R."""
    fin = pr[start[1:] - 1]
    gain, loss = fin[fin > 0].sum(), fin[fin <= 0].sum()
    f = (target * len(fin) - loss) / gain
    return np.where(pr > 0, pr * f, pr), f


# ---------------------------------------------------------------- the account
@njit(cache=True)
def account(order, pt, pr, start, mod, gap, size_x, horizon, risk, day_cap, week_cap, kill, streak_max, max_new):
    """One account. order: trade numbers; each keeps the wait that came before it in real life. Returns (final equity, worst drop,
    minute the kill switch fired or -1, trades taken, skipped, cut short by a cap, longest losing streak)."""
    bal, peak, worst = 1.0, 1.0, 0.0
    now = 0
    day, week, day_bal, week_bal = -1, -1, 1.0, 1.0
    streak, pause_day, new_day, new_n = 0, -1, -1, 0
    taken = skipped = cut = longest = run = 0
    for k in range(len(order)):
        i = order[k]
        t0 = now + gap[i]
        t0 += (mod[i] - t0) % DAY                      # keep the trade's own time of day
        if t0 >= horizon:
            break
        a, b = start[i], start[i + 1]
        now = t0 + pt[b - 1]
        if t0 // DAY != day:
            day, day_bal = t0 // DAY, bal
        if t0 // WEEK != week:
            week, week_bal = t0 // WEEK, bal
        if day != new_day:
            new_day, new_n = day, 0
        bet = bal * risk
        if (pause_day == day or new_n >= max_new or risk * size_x[i] > MAX_EXPOSURE
                or (max(day_bal - bal, 0.0) + bet) / day_bal > day_cap + 1e-9
                or (max(week_bal - bal, 0.0) + bet) / week_bal > week_cap + 1e-9):
            skipped += 1
            continue
        taken += 1
        new_n += 1
        res = pr[b - 1]
        for q in range(a, b):
            t = t0 + pt[q]
            if t // DAY != day:
                day, day_bal = t // DAY, bal
            if t // WEEK != week:
                week, week_bal = t // WEEK, bal
            eq = bal + bet * pr[q]
            if eq > peak:
                peak = eq
            # lowest equity a brake allows: whichever is hit first on the way down closes the trade there
            floor_cap = max(day_bal * (1 - day_cap), week_bal * (1 - week_cap))
            floor_kill = peak * (1 - kill)
            if eq <= floor_kill and floor_kill >= floor_cap:
                end = min(floor_kill, bal + bet * (pr[q - 1] if q > a else 0.0))
                worst = max(worst, 1 - end / peak)
                return end, worst, t, taken, skipped, cut, longest
            if eq <= floor_cap and q < b - 1:
                res = (min(floor_cap, bal + bet * (pr[q - 1] if q > a else 0.0)) - bal) / bet
                now = t
                cut += 1
                break
            worst = max(worst, 1 - eq / peak)
        bal += bet * res
        if res < 0:
            streak += 1
            run += 1
            longest = max(longest, run)
            if streak >= streak_max:
                pause_day, streak = now // DAY, 0
        else:
            streak = run = 0
    return bal, worst, -1, taken, skipped, cut, longest


@njit(cache=True, parallel=True)
def many(sims, seed, block, pt, pr, start, mod, gap, size_x, horizon, risk, day_cap, week_cap, kill, streak_max, max_new):
    n = len(start) - 1
    out = np.empty((sims, 7))
    size = 3000 if horizon > 4 * YEAR else 700
    for s in prange(sims):
        np.random.seed(seed * 1_000_003 + s)          # same draws for every profile, whatever the number of cores
        order = np.empty(size, np.int64)
        for j in range(0, size, block):
            i = np.random.randint(0, n)
            for q in range(min(block, size - j)):
                order[j + q] = (i + q) % n
        out[s, 0], out[s, 1], out[s, 2], out[s, 3], out[s, 4], out[s, 5], out[s, 6] = account(
            order, pt, pr, start, mod, gap, size_x, horizon, risk, day_cap, week_cap, kill, streak_max, max_new)
    return out


def stats(o, years):
    eq, dd, killed = o[:, 0], o[:, 1] * 100, o[:, 2] >= 0
    yr = (np.maximum(eq, 1e-9) ** (1 / years) - 1) * 100
    r = lambda x, d=1: round(float(x), d)  # noqa: E731
    return dict(growth_median=r(np.median(yr)), growth_p5=r(np.percentile(yr, 5)), growth_p95=r(np.percentile(yr, 95)),
                lose_pct=r((eq < 1).mean() * 100), drop_median=r(np.median(dd)), drop_p95=r(np.percentile(dd, 95)),
                drop_p99=r(np.percentile(dd, 99)), half_lost_pct=r((dd >= 50).mean() * 100), kill_pct=r(killed.mean() * 100, 2),
                kill_month_median=r(np.median(o[killed, 2]) / YEAR * 12) if killed.any() else None,
                trades_per_year=r(o[:, 3].mean() / years), skipped_per_year=r(o[:, 4].mean() / years, 2),
                cut_per_year=r(o[:, 5].mean() / years, 2), end_10k_median=r(np.median(eq) * 10_000, 0),
                end_10k_p5=r(np.percentile(eq, 5) * 10_000, 0))


# ---------------------------------------------------------------- why the two earlier estimates differ
def closed_only(r, risk, n, block, seed=SEED):
    """Worst drop on closed trades only, no brakes (what both earlier estimates measured)."""
    rng = np.random.default_rng(seed)
    first = rng.integers(0, len(r), size=(SIMS, -(-n // block)))
    idx = ((first[:, :, None] + np.arange(block)) % len(r)).reshape(SIMS, -1)[:, :n]
    dd = S7.path_stats(r[idx], risk)[0]
    return dict(drop_p95=round(float(np.percentile(dd, 95) * 100), 1), over_12_pct=round(float((dd >= .12).mean() * 100), 1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    a = ap.parse_args()
    m = L.load_m1("BTC", Path(a.data) / N.FILES["BTC"])
    pt, pr, ps, start, info = build_paths(m)
    n = len(info)
    fin, fee = np.array([x["r"] for x in info]), np.array([x["r_fee"] for x in info])
    ref = next(v for v in json.loads(S7.RUN.read_text())["variations"] if v["id"] == S7.FROZEN)
    ref_r = np.array([t[3] for t in ref["trades"]])
    entry, exit_ = np.array([x["entry"] for x in info]), np.array([x["exit"] for x in info])
    mod, gap = entry % DAY, np.r_[0, np.maximum(entry[1:] - exit_[:-1], 0)]
    stop_pct, stop_usd = np.array([x["stop_pct"] for x in info]), np.array([x["stop_usd"] for x in info])
    assert len(pt) and (np.diff(start) > 0).all()
    doc = dict(sims=SIMS, seed=SEED, block=BLOCK, years=YEARS, source_run=S7.RUN.name,
               trades=n, total_r_no_fee=round(fin.sum(), 1), avg_r_no_fee=round(fin.mean(), 3),
               total_r_with_fee=round(fee.sum(), 1), total_r_results_file=round(ref_r.sum(), 1),
               worst_trade_r=round(fin.min(), 2), smallest_stop_pct=round(stop_pct.min(), 2),
               stop_usd_2025=dict(zip(("median", "p90", "max"),
                                      [round(float(x)) for x in np.percentile(stop_usd[entry >= L.to_min("2025-01-01")],
                                                                              (50, 90, 100))])))
    print(json.dumps(doc, indent=1))
    assert n == len(ref_r), "trade list no longer matches the backtest"

    edges, factor = {"backtest": pr}, {}
    for name, target in (("unseen", EDGE_UNSEEN), ("weak", EDGE_WEAK), ("none", 0.0)):
        edges[name], factor[name] = shrink_winners(pr, start, target)
    doc["winner_scale"] = {k: round(float(v), 3) for k, v in factor.items()}

    def sim(name, risk, day=OFF, week=OFF, kill=OFF, years=YEARS, block=BLOCK, streak=4, path=None):
        o = many(SIMS, SEED, block, pt, edges[name] if path is None else path, start, mod, gap, 100 / stop_pct,
                 int(years * YEAR), risk / 100,
                 day / 100, week / 100, min(kill / 100, 1.0), streak, 3)
        return stats(o, years)

    # 1. the gap between the earlier estimates, one change at a time (0.5% risk, closed trades, old fee)
    shift = ref_r - (ref_r.mean() - EDGE_WEAK)
    scale, _ = shrink_winners(ref_r, np.arange(len(ref_r) + 1), EDGE_WEAK)
    doc["gap"] = [dict(step=s, **closed_only(r, .005, k, b)) for s, r, k, b in (
        ("Step 7: backtest edge, 427 trades, single trades", ref_r, 427, 1),
        ("165 trades instead of 427", ref_r, 165, 1),
        ("165 trades, blocks of 8", ref_r, 165, 8),
        ("weak edge by shrinking winners (the chat table)", scale, 165, 8),
        ("weak edge by cutting every trade (step 7's way)", shift, 165, 8),
        ("weak edge, single trades", scale, 165, 1),
        ("weak edge, 427 trades, single trades", scale, 427, 1))]
    # 2. what open trades add: no brakes at all
    doc["no_brakes"] = {p: {e: sim(e, r, streak=10 ** 6) for e in edges} for p, r in RISKS.items()}

    # 2b. added after the Extreme result: how growth and drops change with the bet size (no caps, no kill switch)
    doc["bet_size_curve"] = {str(r): {e: {q: v[q] for q in ("growth_median", "drop_p95", "half_lost_pct", "lose_pct")}
                                      for e in edges for v in [sim(e, r, streak=10 ** 6)]} for r in CURVE}

    # 3. choose the brakes by the plan's rules
    doc["chosen"], doc["cap_search"], doc["kill_search"] = {"Safe": dict(risk=.25, day=1.0, week=3.0, kill=12.0)}, {}, {}
    for p in ("Balanced", "Bold", "Extra Bold", "Extreme"):
        r = RISKS[p]
        base = sim("backtest", r)["growth_median"]
        rows = [dict(week_r=w, day_r=d, growth=(g := sim("backtest", r, d * r, w * r))["growth_median"],
                     skipped=g["skipped_per_year"], cut=g["cut_per_year"], cost_pct=round((1 - g["growth_median"] / base) * 100, 1))
                for w in WEEKLY_R for d in DAILY_R if d <= w]
        doc["cap_search"][p] = dict(no_caps_growth=base, rows=rows)
        best = next(x for x in rows if x["cost_pct"] <= 5)
        dc, wc = best["day_r"] * r, best["week_r"] * r
        ks = [dict(kill=k, **{e: {q: v[q] for q in ("kill_pct", "growth_median", "drop_p95", "kill_month_median", "end_10k_median")}
                              for e in edges for v in [sim(e, r, dc, wc, k)]}) for k in KILLS + MORE_KILLS.get(p, ())]
        doc["kill_search"][p] = ks
        ok = [x["kill"] for x in ks if x["weak"]["kill_pct"] <= 10 and x["backtest"]["kill_pct"] <= 1]
        doc["chosen"][p] = dict(risk=r, day=dc, week=wc, kill=float(ok[0]) if ok else None)

    # 4. final table, and checks on the choices
    doc["final"], doc["checks"] = {}, {}
    for p, c in doc["chosen"].items():
        k = c["kill"]
        run = lambda e, **kw: sim(e, c["risk"], c["day"], c["week"], k, **kw)  # noqa: E731
        doc["final"][p] = {e: run(e) for e in edges}
        fee_path = pr - ps
        doc["checks"][p] = dict(
            one_year={e: run(e, years=1) for e in ("backtest", "weak", "none")},
            step7_length={e: run(e, years=7.85) for e in ("backtest", "weak")},
            single_trades={e: run(e, block=1) for e in ("backtest", "weak")},
            old_overnight_fee=run("backtest", path=fee_path),
            old_limits_1_3_12=sim("backtest", c["risk"], 1.0, 3.0, 12.0),
            old_limits_weak=sim("weak", c["risk"], 1.0, 3.0, 12.0),
            min_equity_usd=round(0.01 * doc["stop_usd_2025"]["median"] / (c["risk"] / 100)),
            max_exposure_x=round(c["risk"] / doc["smallest_stop_pct"], 2),
            trades_over_3x=int((c["risk"] / stop_pct > MAX_EXPOSURE).sum()),
            real_order=dict(zip(("end_10k", "worst_drop_pct", "killed_at", "taken", "skipped", "cut", "longest_streak"),
                                [round(float(x), 2) for x in (lambda z: (z[0] * 1e4, z[1] * 100) + z[2:])(account(
                                    np.arange(n), pt, pr, start, mod, gap, 100 / stop_pct, 10 ** 9, c["risk"] / 100,
                                    c["day"] / 100, c["week"] / 100, k / 100, 4, 3))])))
    OUT.write_text(json.dumps(doc, indent=1) + "\n")
    for k in ("gap", "no_brakes", "bet_size_curve", "cap_search", "kill_search", "chosen", "final", "checks", "winner_scale"):
        print("==", k)
        v = doc[k]
        for x in (v if isinstance(v, list) else [(a, b) for a, b in v.items()]):
            if isinstance(x, tuple) and isinstance(x[1], dict):
                print("-", x[0])
                for a, b in x[1].items():
                    for y in (b if isinstance(b, list) else [b]):
                        print("   ", a, y)
            elif isinstance(x, tuple) and isinstance(x[1], list):
                print("-", x[0], *x[1], sep="\n   ")
            else:
                print("  ", x)


if __name__ == "__main__":
    main()
