"""Shared brakes for several players on one demo account. Plan: results/plans/2026-12-26_IndexDips_v2_and_TeamC_guard_plan.md, part 2

Plain English: takes every past trade of the Bitcoin rules, the ETH rules and index dips, follows each one hour by hour, and lets them share one account with the
bot's own brakes (mql5/Include/TradingBot/Guard/PortfolioGuard.mqh): daily cap, weekly cap, kill switch, and a losing-streak pause per player. 10,000 random three-year stretches,
drawn in blocks of eight real calendar weeks, so players that lose together stay together. Prices end in 2025.

Usage:  python backtests/team_guard_sim.py --btc /folder/with/BTCUSDm_M1_csv --coins /tmp/coins --dips /tmp/dips [--write]
        (coins: backtests/coin_data.py --coins ETH; dips: backtests/index_dips_v2.py --fetch)
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from numba import njit, prange

import btc_trend_mql5_check as C
import coins_trend_v1 as X
import index_dips_v2 as D
import niche_ideas_v1 as N
import niche_lib as L

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "2026-12-26_TeamC_guard.json"
SIMS, SEED, BLOCK, WEEKS = 10_000, 7, 8, 156
DAY, WEEK = 1440, 10080
PLAYERS = ("bitcoin", "eth", "nasdaq dips", "s&p dips")
STREAK_OF = np.array([0, 1, 2, 2])                    # both dips markets are one player
OFF = 1e9


def monday(minute):
    return (minute + 3 * DAY) // WEEK                  # week number, weeks begin on Monday 00:00 UTC


def points(t, hi, lo, stop, cost, entry_min):
    """Two points an hour, high and low in the order they came: (minutes since entry, result in R after costs, stop in R)."""
    cut = np.flatnonzero(np.r_[True, np.diff(t // 60) != 0])
    out = []
    for a, b in zip(cut, np.r_[cut[1:], len(t)]):
        kh, kl = a + int(np.argmax(hi[a:b])), a + int(np.argmin(lo[a:b]))
        for k, v in sorted([(kh, hi[kh]), (kl, lo[kl])], key=lambda x: x[0]):
            out.append((int(t[k] - entry_min), v - cost, stop[k] - cost))
    return out


def coin_trades(m, player):
    end = L.to_min(L.HOLDOUT)
    B = N.h4_bars(m)
    H, Lo, Cl, T = B["H"], B["L"], B["C"], B["T"]
    pc = np.r_[Cl[0], Cl[:-1]]
    atr = pd.Series(np.maximum(H - Lo, np.maximum(abs(H - pc), abs(Lo - pc)))).rolling(20).mean().shift(1).values
    out = []
    for t in C.replay_mql5(m, 0, end, cautious_entry_bar=True):
        if t["exit_min"] >= end:
            continue
        s, risk = t["side"], abs(t["fill"] - t["init_stop"])
        i0, i1 = m.idx(t["entry_min"]), m.idx(t["exit_min"])
        cost = L.m1_cost(m, i0, min(i1, len(m.t) - 1), s)[0] / risk        # swap-free account
        final = (t["exit"] - t["fill"]) * s / risk
        pts = []
        if i1 > i0:
            tt = m.t[i0:i1]
            hi = ((m.h if s > 0 else m.l)[i0:i1] - t["fill"]) * s / risk
            lo = ((m.l if s > 0 else m.h)[i0:i1] - t["fill"]) * s / risk
            # the trailing stop as it stood in each 4-hour bar
            j0, j1 = t["entry_bar"], int(np.searchsorted(T, t["exit_min"], side="right")) - 1
            level, ext, per = t["init_stop"], (H if s > 0 else Lo)[j0], [t["init_stop"]]
            for j in range(j0 + 1, j1 + 1):
                ext = max(ext, H[j - 1]) if s > 0 else min(ext, Lo[j - 1])
                trail = ext - s * 4.0 * atr[j - 1]
                level = max(level, trail) if s > 0 else min(level, trail)
                per.append(level)
            st = (np.array(per)[np.clip(np.searchsorted(T, tt, side="right") - 1 - j0, 0, len(per) - 1)] - t["fill"]) * s / risk
            lo = np.maximum(lo, np.minimum(st, 0) if len(st) else -1.0)
            pts = points(tt, np.maximum(hi, lo), lo, st, cost, t["entry_min"])
        pts.append((max(t["exit_min"] - t["entry_min"], 1), final - cost, final - cost))
        out.append(dict(player=player, entry=t["entry_min"], pts=pts, size_x=t["fill"] / risk))
    return out


def dip_trades(folder, flat):
    out = []
    for p, name in ((2, "NAS100"), (3, "US500")):
        b, x = D.intraday(folder, name)
        b["utc"] = pd.to_datetime(b.day + pd.to_timedelta(b["min"], unit="min")).dt.tz_localize("America/New_York").dt.tz_convert("UTC").dt.tz_localize(None).values.astype("datetime64[m]").astype(np.int64)
        for t in D.trades_5m(b, D.levels(x, **D.RULE), flat).itertuples():
            if t.date < pd.Timestamp("2018-02-09") or t.why == "end of data":
                continue
            q = b[(b.day >= t.date) & (b.day <= t.end)]
            if flat:
                q = q[(q.day > t.date) | (q["min"] >= 570 + D.SKIP_MIN)]
            risk = t.entry * t.stop_pct / 100
            cost, final = (t.entry + t.exit) * D.SIDE_COST / risk, (t.exit - t.entry) / risk
            tt, lo, hi = q.utc.to_numpy(), (q.l.to_numpy() - t.entry) / risk, (q.h.to_numpy() - t.entry) / risk
            if t.why == "stop":
                e = int(np.flatnonzero(lo <= -1)[0])
                tt, lo, hi, end = tt[:e], lo[:e], hi[:e], tt[e]
            elif t.why == "weekend":
                e = int(np.flatnonzero((q.day == t.end).to_numpy() & (q.utc_h >= D.FRIDAY_UTC).to_numpy())[0])
                tt, lo, hi, end = tt[:e], lo[:e], hi[:e], tt[e]
            else:
                end = tt[-1] + 5
            pts = points(tt, hi, lo, np.full(len(tt), -1.0), cost, q.utc.iloc[0]) if len(tt) else []
            pts.append((max(int(end - q.utc.iloc[0]), 1), final - cost, final - cost))
            out.append(dict(player=p, entry=int(q.utc.iloc[0]), pts=pts, size_x=t.entry / risk))
    return out


def pack(ts):
    ts = sorted(ts, key=lambda t: t["entry"])
    start = np.cumsum([0] + [len(t["pts"]) for t in ts])
    p = np.array([q for t in ts for q in t["pts"]], float)
    wk = np.array([monday(t["entry"]) for t in ts])
    entry = np.array([t["entry"] for t in ts])
    lo, hi = wk.min() + 1, wk.max()
    first = np.searchsorted(wk, np.arange(lo, hi + 1))
    return dict(pt=p[:, 0].astype(np.int64), pr=p[:, 1], ps=p[:, 2], start=start, player=np.array([t["player"] for t in ts]), offset=(entry + 3 * DAY) % WEEK,
                size_x=np.array([t["size_x"] for t in ts]), first=first.astype(np.int64))


def weaken(d, share):
    """Shrink the winners of each player until its average trade is `share` of the backtest's."""
    pr, fin = d["pr"].copy(), d["pr"][d["start"][1:] - 1]
    n = np.diff(d["start"])
    who = np.repeat(d["player"], n)
    for p in np.unique(d["player"]):
        f = fin[d["player"] == p]
        if f.mean() <= 0:
            continue
        k = (share * f.mean() * len(f) - f[f <= 0].sum()) / f[f > 0].sum()
        pr[(who == p) & (pr > 0)] *= k
    return dict(d, pr=pr)


@njit(cache=True)
def account(weeks, first, pt, pr, ps, start, player, offset, size_x, risk, day_cap, week_cap, kill, streak_max, max_new, max_open, streak_of, out):
    bal, peak, worst = 1.0, 1.0, 0.0
    day, week, day_bal, week_bal = -1, -1, 1.0, 1.0
    # open positions, at most one per player: next point, trade, start time, bet, last result, last stop
    nx, tr, t0, bet, last, stp = np.full(4, -1), np.zeros(4, np.int64), np.zeros(4, np.int64), np.zeros(4), np.zeros(4), np.zeros(4)
    streak, pause, new_n, new_day = np.zeros(4, np.int64), np.full(4, -1), np.zeros(4, np.int64), np.full(4, -1)
    taken = skipped = cut = busy = 0
    halted_day, halted_week = -1, -1
    w, i = 0, first[weeks[0]]
    while True:
        while w < len(weeks) and i >= first[weeks[w] + 1]:
            w += 1
            if w < len(weeks):
                i = first[weeks[w]]
        te = w * WEEK + offset[i] if w < len(weeks) else 2 ** 62
        # next price point of an open position
        tp, p = 2 ** 62, -1
        for k in range(4):
            if nx[k] >= 0 and t0[k] + pt[nx[k]] < tp:
                tp, p = t0[k] + pt[nx[k]], k
        now = min(te, tp)
        if now == 2 ** 62:
            break
        if (now) // DAY != day:
            day, day_bal = now // DAY, bal
        if (now) // WEEK != week:
            week, week_bal = now // WEEK, bal
        if tp <= te:                                                  # price moves first
            q = nx[p]
            last[p], stp[p] = pr[q], ps[q]
            done = q == start[tr[p] + 1] - 1
            if done:
                bal += bet[p] * pr[q]
                nx[p] = -1
                s = streak_of[p]
                if pr[q] < 0:
                    streak[s] += 1
                    if streak[s] >= streak_max:
                        pause[s], streak[s] = day, 0
                else:
                    streak[s] = 0
            else:
                nx[p] = q + 1
            eq = bal
            for k in range(4):
                if nx[k] >= 0:
                    eq += bet[k] * last[k]
            peak = max(peak, eq)
            worst = max(worst, 1 - eq / peak)
            dead = eq <= peak * (1 - kill)
            if dead or eq <= day_bal * (1 - day_cap) or eq <= week_bal * (1 - week_cap):
                for k in range(4):                                    # a shared brake closes everything
                    if nx[k] >= 0:
                        bal += bet[k] * last[k]
                        nx[k] = -1
                        cut += 1
                if dead:
                    out[0], out[1], out[2], out[3], out[4], out[5], out[6] = bal, worst, now, taken, skipped, cut, busy
                    return
            continue
        # a signal
        p = player[i]
        s = streak_of[p]
        i += 1
        if nx[p] >= 0:
            busy += 1                                                  # only at the seam of two blocks
            continue
        if new_day[p] != day:
            new_day[p], new_n[p] = day, 0
        n, eq, risk_open = 0, bal, 0.0
        for k in range(4):
            if nx[k] >= 0:
                n += 1
                eq += bet[k] * last[k]
                risk_open += bet[k] * max(last[k] - stp[k], 0.0)
        b = min(eq, bal) * risk[p]
        if (pause[s] == day or new_n[p] >= max_new or n >= max_open or max(day_bal - eq, 0.0) + risk_open + b > day_cap * day_bal + 1e-9
                or max(week_bal - eq, 0.0) + risk_open + b > week_cap * week_bal + 1e-9 or risk[p] * size_x[i - 1] > 3.0):
            skipped += 1
            continue
        taken += 1
        new_n[p] += 1
        nx[p], tr[p], t0[p], bet[p], last[p], stp[p] = start[i - 1], i - 1, now, b, 0.0, -1.0
    out[0], out[1], out[2], out[3], out[4], out[5], out[6] = bal, worst, -1, taken, skipped, cut, busy


@njit(cache=True, parallel=True)
def many(sims, seed, n_weeks, block, first, pt, pr, ps, start, player, offset, size_x, risk, day_cap, week_cap, kill, streak_max, max_new, max_open, streak_of):
    out = np.empty((sims, 7))
    have = len(first) - 1
    for s in prange(sims):
        np.random.seed(seed * 1_000_003 + s)
        weeks = np.empty(n_weeks, np.int64)
        for j in range(0, n_weeks, block):
            a = np.random.randint(0, have - block + 1)
            for q in range(min(block, n_weeks - j)):
                weeks[j + q] = a + q
        account(weeks, first, pt, pr, ps, start, player, offset, size_x, risk, day_cap, week_cap, kill, streak_max, max_new, max_open, streak_of, out[s])
    return out


def sim(d, risk, day=OFF, week=OFF, kill=100.0, streak=4, max_open=4, weeks=WEEKS):
    o = many(SIMS, SEED, weeks, BLOCK, d["first"], d["pt"], d["pr"], d["ps"], d["start"], d["player"], d["offset"], d["size_x"], np.array(risk) / 100, day / 100, week / 100,
             kill / 100, streak, 3, max_open, STREAK_OF)
    y = weeks * 7 / 365.25
    g = 100 * (np.maximum(o[:, 0], 1e-9) ** (1 / y) - 1)
    r = lambda x: round(float(x), 2)  # noqa: E731
    return dict(growth_median=r(np.median(g)), growth_p5=r(np.percentile(g, 5)), lose_pct=r(100 * (o[:, 0] < 1).mean()), drop_median=r(100 * np.median(o[:, 1])), drop_p95=r(100 * np.percentile(o[:, 1], 95)),
                kill_pct=r(100 * (o[:, 2] >= 0).mean()), trades_a_year=r(o[:, 3].mean() / y), skipped_a_year=r(o[:, 4].mean() / y), cut_a_year=r(o[:, 5].mean() / y))


def real_order(d, risk, day=OFF, week=OFF, kill=100.0, streak=4, max_open=4):
    out = np.empty(7)
    account(np.arange(len(d["first"]) - 1), d["first"], d["pt"], d["pr"], d["ps"], d["start"], d["player"], d["offset"], d["size_x"], np.array(risk) / 100, day / 100, week / 100, kill / 100,
            streak, 3, max_open, STREAK_OF, out)
    return dict(total_pct=round(100 * (out[0] - 1), 1), drop_pct=round(100 * out[1], 1), killed=bool(out[2] >= 0), taken=int(out[3]), skipped=int(out[4]), cut=int(out[5]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--btc", type=Path, required=True)
    ap.add_argument("--coins", type=Path, required=True)
    ap.add_argument("--dips", type=Path, required=True)
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()
    coins = coin_trades(L.load_m1("BTC", a.btc / N.FILES["BTC"]), 0) + coin_trades(X.load_coin(a.coins, "ETH"), 1)
    dips = {v: dip_trades(a.dips, f) for v, f in (("A", False), ("B", True))}
    teams = {"bitcoin": ([t for t in coins if t["player"] == 0], (.25, 0, 0, 0)), "coins": (coins, (.25, .25, 0, 0)), "coins + dips A": (coins + dips["A"], (.25,) * 4),
             "coins + dips A, half size": (coins + dips["A"], (.25, .25, .125, .125)), "coins + dips B": (coins + dips["B"], (.25,) * 4)}
    doc = dict(sims=SIMS, weeks=WEEKS, block_weeks=BLOCK, teams={})
    for name, (ts, risk) in teams.items():
        d = pack(ts)
        fin = d["pr"][d["start"][1:] - 1]
        weak = weaken(d, 1 / 3)
        free, wfree = sim(d, risk, streak=10 ** 6), sim(weak, risk, streak=10 ** 6)
        x = dict(trades={PLAYERS[p]: dict(n=int((d["player"] == p).sum()), total_r=round(float(fin[d["player"] == p].sum()), 1), pf=round(float(L.pf_of(fin[d["player"] == p])), 2)) for p in np.unique(d["player"])},
                 no_brakes=free, no_brakes_weak=wfree, limits={})
        for day, week, kill in ((1, 3, 12), (1.5, 3, 12), (1.5, 4, 15), (2, 4, 15), (2, 5, 15), (2, 5, 20)):
            s, w = sim(d, risk, day, week, kill), sim(weak, risk, day, week, kill)
            cap = sim(d, risk, day, week, streak=10 ** 6)
            cost = 100 * (1 - cap["growth_median"] / free["growth_median"])
            x["limits"][f"{day}/{week}/{kill}"] = dict(caps_cost_pct=round(cost, 1), good_enough=bool(cost <= 5 and s["kill_pct"] <= 1 and w["kill_pct"] <= 10), backtest=s, weak=w, real_order=real_order(d, risk, day, week, kill))
        x["one coin at a time or two trades at most, 1/3/12"] = dict(two_open=sim(d, risk, 1, 3, 12, max_open=2), one_open=sim(d, risk, 1, 3, 12, max_open=1))
        x["shared streak, 1/3/12"] = None
        doc["teams"][name] = x
        print("==", name, x["trades"], "\n   no brakes", free, "\n   weak     ", wfree)
        for k, v in x["limits"].items():
            print("  ", k, "caps cost", v["caps_cost_pct"], "OK" if v["good_enough"] else "--", v["backtest"], "\n              weak", v["weak"], "\n              real", v["real_order"])
        print("   ", x["one coin at a time or two trades at most, 1/3/12"], flush=True)
        del x["shared streak, 1/3/12"]
    if a.write:
        OUT.write_text(json.dumps(doc, indent=1) + "\n")


if __name__ == "__main__":
    main()
