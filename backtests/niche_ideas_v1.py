"""Niche ideas v1: 11 tests, 134 planned settings, on BTC, gold, 4 index daily files and US500 M1.

Plain English: each test below turns one idea from the "Niche strategy ideas to test" report into
exact rules, runs every planned setting on the in-sample years (before 2026), and judges it on the same
fixed pass bar as every earlier test. Each test writes one standard results file for the dashboard.

Plan (committed before any results): results/plans/2026-12-15_Niche_v1_plan.md

Rules shared by all tests: hard stop on every trade; no new entries 20:30-22:30 UTC (rollover);
gold and indices flat by Friday 19:00 UTC (daily-bar tests: Friday's daily close); BTC may hold at
weekends; one position at a time per market; costs and swap are ESTIMATES (see niche_lib.COSTS).

T1/T2 Trend breakout, H4 bars built from M1 (UTC 00/04/08/12/16/20).
  Long when a bar trades above the highest high of the previous N bars, short below the lowest low
  (fill at the level, or the bar's open if it opened beyond it). Skip if both in one bar. No entries on
  the 20:00 bar (rollover) or, for gold, after Friday 16:00. Initial stop 2 x ATR(20 H4 bars).
  Chandelier trail: highest high since entry minus k x ATR (never loosens), checked at each bar.
  Filter: none, or longs only above / shorts only below the 200-bar average close.
  Gold exits Friday 19:00 UTC. Grid N 20/55/100 x k 2/3/4 x filter = 18 per market.
T3 Gold Asia drift. Long at 23:00 UTC Mon-Thu nights and 00:00 UTC Monday (Sunday reopen skipped).
  Exit 06:00 / 08:00 / 12:00 UTC. Stop k x average 23:00-08:00 range of the previous 20 nights (k 0.5/1.0).
  Filter none / previous New York session (13:30-20:00 UTC) closed down / last daily close above its
  50-day average. Baseline: same nights, entries at random times of day, same holding time and stop.
T4 Index washout dip-buy, daily, US500/USTEC/US30/DE30 pooled. Signal at the close of a Mon-Wed day with
  close above its 200-day average and: close lowest of 5 days / RSI(2) under 10 / 3 lower lows in a row.
  Enter next day's open, stop s x ATR(14) (s 1.5/2.5). Exit at the close when close > 5-day average, or
  at the close of the 3rd day; always out at Friday's close. Baseline: all Mon-Wed days above the
  200-day average (no trigger), same entry and exit rules.
T5 BTC Monday Asia open. Signal at Sunday 23:00 UTC. Weekend momentum: direction of Friday 20:00 ->
  Sunday 23:00. Weekend range breakout: stop orders at the Friday 20:00-Sunday 23:00 high/low, live 4 h.
  Always long (baseline-style). Hold 8 / 24 h from entry. Stop 1 / 2 x daily ATR(20).
T6 Turn of month, daily, 4 indices + gold + BTC pooled. Long from the open of trading day -1 / -3 / -4
  of the month to the close of day +3 of the next. Weekday markets go flat Friday close and re-enter
  Monday open (extra round-trip cost; not re-entered if Monday opens through the stop).
  Stop 2 / 3 x ATR(14) from the first entry. Filter none / close above 200-day average.
  Baseline: windows of the same length starting on random days.
T7 Narrow-range breakout, daily, same 6 markets pooled. Setup day = smallest range of the last 4 / 7
  days (optionally also an inside day). Next day: buy stop above its high, sell stop below its low; if
  both trade that day, counted as a full loss. Stop = other side of the setup day. Exit at the close
  of the entry day / of the 3rd day / at a 2R target (max 5 days). Weekday markets out by Friday close.
T8 Gold London breakout. Box = high/low from 00:00 or 02:00 to 07:00 UTC; stop orders live 07:00-16:00;
  stop at the other side, capped at 0.6% of price; target 2 / 2.5 / 3 R; stop to breakeven at +1.5R;
  out 19:00 UTC. Range filter: skip boxes under 0.30% or over 1.60% of price.
T9 BTC late evening. Long 22:30 -> 00:00 UTC every day, stop 1 x daily ATR(20). Baseline: random
  90-minute windows outside the rollover window.
T10 BTC CME weekend gap. Friday CME close = 16:00 Chicago. Enter Sunday 23:00 UTC towards that price if the
  gap is at least 0.25 / 0.5 / 1.0 daily ATR; target the Friday close; stop 1 x gap or 1 x ATR beyond entry;
  out Friday 20:00 UTC.
T11 Noise-area intraday momentum, US500 M1 2024-2025. At checkpoints every 30 / 60 min from 10:00 NY,
  boundaries = max/min(open, previous close) x (1 +/- w x average absolute move from the open at that
  time over the previous L days). Break above -> long, below -> short. Exit at a checkpoint back inside
  the boundary, at the hard stop (1 noise width from entry, checked every minute) or at 15:58.
  Grid L 14/20 x step 30/60 x w 1.0/1.25/1.5. VWAP part of the paper's trailing stop not used.

Usage:
  python backtests/niche_ideas_v1.py --data /path/to/data/folder [--only T1,T3] [--seeds 200]
  python backtests/niche_ideas_v1.py --data ... --holdout T3:var_id   (once, frozen settings)
Data folder must hold the BTC, gold and US500 M1 files and a daily/ subfolder with the 4 daily files.
"""
from __future__ import annotations

import argparse
import itertools
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import niche_lib as L  # noqa: E402
from results_format import make_variation, write_results  # noqa: E402

RUN_DATE = "2026-12-15"
TRIES_BEFORE = 152
FILES = dict(BTC="BTCUSDm_M1_201802091000_202612151232.csv", XAU="XAUUSDmM1_2016-2026.csv",
             US500M1="US500m_M1_202312140000_202612141141.csv",
             US500="daily/US500m_Daily_201806290000_202612150000.csv",
             USTEC="daily/USTECm_Daily_201806290000_202612150000.csv",
             US30="daily/US30m_Daily_201806290000_202612150000.csv",
             DE30="daily/DE30m_Daily_201801040000_202612150000.csv")
DAILY_COST = {"IDX": (0.03, 0.02, False), "XAU": (0.03, 0.02, False), "BTC": (0.12, 0.05, True)}
# (round-trip spread+slippage %, swap % per night, charged every calendar night)
HOUR = 60
DAY = 1440


class Period:
    def __init__(self, holdout=False):
        self.holdout = holdout

    def ok(self, date_str):
        return (date_str >= L.HOLDOUT) if self.holdout else (date_str < L.HOLDOUT)


def dstr(minute):
    return L.min_to_ts(minute).strftime("%Y-%m-%d")


def in_rollover(minute):
    mod = minute % DAY
    return 1230 <= mod < 1350          # 20:30-22:30 UTC


def friday_cut(minute):
    """Next Friday 19:00 UTC at or after this minute."""
    ts = L.min_to_ts(minute)
    days = (4 - ts.weekday()) % 7
    cut = (ts.normalize() + pd.Timedelta(days=days) + pd.Timedelta(hours=19))
    if cut <= ts:
        cut += pd.Timedelta(days=7)
    return L.to_min(cut)


def tdict(date, side, minute, res, flip=None):
    d = dict(date=date, side=side, minute=int(minute % DAY), r=res["r"], c_r=res["c_r"], s_r=res["s_r"],
             why=res["why"])
    if flip is not None:
        d["r_flip"] = flip["r"]
    return d


# ======================= T1/T2 trend breakout on H4 =======================
def h4_bars(m: L.M1):
    b = m.t // 240
    starts = np.flatnonzero(np.r_[True, b[1:] != b[:-1]])
    ends = np.r_[starts[1:], len(b)]
    O = m.o[starts]
    H = np.maximum.reduceat(m.h, starts)
    Lo = np.minimum.reduceat(m.l, starts)
    C = m.c[ends - 1]
    T = b[starts] * 240
    return dict(O=O, H=H, L=Lo, C=C, T=T, i1=starts)


def trend_sim(m, B, j, side, fill, atr, k, weekend_flat, first=2):
    """Walk one trend trade from H4 bar j. Returns trade dict."""
    O, H, Lo, C, T = B["O"], B["H"], B["L"], B["C"], B["T"]
    stop = fill - side * first * atr[j]
    risk = abs(fill - stop)
    ext = H[j] if side > 0 else Lo[j]
    n = len(O)
    cut = friday_cut(T[j]) if weekend_flat else None
    jj = j
    exit_px, why, exit_min = None, None, None
    while True:
        # check stop in bar jj (entry bar: stop only, cautious)
        if jj > j:
            if (side > 0 and O[jj] <= stop) or (side < 0 and O[jj] >= stop):
                exit_px, why, exit_min = O[jj], "stop", T[jj]
                break
        if (side > 0 and Lo[jj] <= stop) or (side < 0 and H[jj] >= stop):
            exit_px, why, exit_min = stop, "stop", T[jj] + 120
            break
        if cut is not None and T[jj] + 240 > cut:
            i = m.idx(cut)
            exit_px, why, exit_min = m.o[min(i, len(m.o) - 1)], "weekend", cut
            break
        ext = max(ext, H[jj]) if side > 0 else min(ext, Lo[jj])
        trail = ext - side * k * atr[jj]
        stop = max(stop, trail) if side > 0 else min(stop, trail)
        jj += 1
        if jj >= n:
            exit_px, why, exit_min = C[n - 1], "end", T[n - 1] + 240
            break
    i0 = B["i1"][j]
    i1 = min(m.idx(exit_min), len(m.t) - 1)
    cs, sw = L.m1_cost(m, i0, i1, side)
    gross = (exit_px - fill) * side
    return dict(r=(gross - cs - sw) / risk, c_r=cs / risk, s_r=sw / risk, why=why, exit_bar=jj)


def test_trend(m: L.M1, per: Period, weekend_flat, only_ids=None):
    B = h4_bars(m)
    O, H, Lo, C, T = B["O"], B["H"], B["L"], B["C"], B["T"]
    pc = np.r_[C[0], C[:-1]]
    tr = np.maximum(H - Lo, np.maximum(abs(H - pc), abs(Lo - pc)))
    atr = pd.Series(tr).rolling(20).mean().shift(1).values          # known before the bar
    sma = pd.Series(C).rolling(200).mean().shift(1).values
    out = []
    for N, k, filt in itertools.product([20, 55, 100], [2, 3, 4], ["none", "sma200"]):
        if only_ids is not None and f"n{N}_k{k}_{filt}" not in only_ids:
            continue
        hh = pd.Series(H).rolling(N).max().shift(1).values
        ll = pd.Series(Lo).rolling(N).min().shift(1).values
        trades = []
        j = max(N, 220)
        while j < len(O):
            ts = L.min_to_ts(T[j])
            if np.isnan(atr[j]) or (T[j] % DAY) == 1200 or (weekend_flat and ts.weekday() == 4 and ts.hour >= 16) \
                    or (weekend_flat and ts.weekday() >= 5):
                j += 1
                continue
            up, dn = H[j] > hh[j], Lo[j] < ll[j]
            if filt == "sma200":
                up &= C[j - 1] > sma[j]
                dn &= C[j - 1] < sma[j]
            if up == dn:
                j += 1
                continue
            side = 1 if up else -1
            fill = max(O[j], hh[j]) if up else min(O[j], ll[j])
            res = trend_sim(m, B, j, side, fill, atr, k, weekend_flat)
            flip = trend_sim(m, B, j, -side, fill, atr, k, weekend_flat)
            date = ts.strftime("%Y-%m-%d")
            if per.ok(date):
                trades.append(tdict(date, side, T[j], res, flip))
            j = max(res["exit_bar"], j) + 1
        out.append(dict(id=f"n{N}_k{k}_{filt}", label=f"Breakout {N} H4 bars, trail {k} ATR, filter {filt}",
                        params=dict(lookback=N, trail_atr=k, filter=filt), trades=trades))
    return out


# ======================= T3 gold Asia drift =======================
def night_entries(m: L.M1):
    """Entry minutes: 23:00 UTC Mon-Thu, 00:00 UTC Monday."""
    first = m.t[0] // DAY + 1
    last = m.t[-1] // DAY
    out = []
    for d in range(first, last):
        wd = L.min_to_ts(d * DAY).weekday()
        if wd in (0, 1, 2, 3):
            out.append(d * DAY + 23 * HOUR)
        if wd == 0:
            out.append(d * DAY)
    return sorted(out)


def test_gold_asia(m: L.M1, per: Period, seeds_pool=3):
    ents = night_entries(m)
    # previous 20 nights' 23:00-08:00 ranges
    ranges = []
    for e in ents:
        w_end = (e // DAY + (1 if e % DAY else 0)) * DAY + 8 * HOUR
        i0, i1 = m.idx(e), m.idx(w_end)
        ranges.append(m.h[i0:i1].max() - m.l[i0:i1].min() if i1 > i0 else np.nan)
    ranges = pd.Series(ranges).rolling(20).mean().shift(1).values
    daily = L.add_indicators(L.daily_from_m1(m, True))
    dmin = (daily.d.values.astype("datetime64[m]").astype(np.int64))
    rng = np.random.default_rng(7)
    out = []
    for ex, k, filt in itertools.product([6, 8, 12], [0.5, 1.0], ["none", "ny_down", "sma50"]):
        trades, pool = [], []
        for e, ar in zip(ents, ranges):
            if np.isnan(ar):
                continue
            i0 = m.idx(e)
            if i0 >= len(m.t) or m.t[i0] - e > 30:
                continue
            day0 = e // DAY * DAY if e % DAY else e
            exit_min = (e // DAY + (1 if e % DAY else 0)) * DAY + ex * HOUR
            # filters use data known at entry
            di = np.searchsorted(dmin, (e - e % DAY) if e % DAY else e - 1, side="right") - 1
            if di < 50:
                continue
            ref_day = e - (e % DAY) if e % DAY else e - 3 * DAY       # Monday 00:00 entry: use Friday
            if filt == "ny_down":
                a, b = m.idx(ref_day + 13 * HOUR + 30), m.idx(ref_day + 20 * HOUR) - 1
                if b <= a or not (m.c[b] < m.o[a]):
                    continue
            if filt == "sma50":
                row = daily.iloc[di]
                if not (row.close > row.sma50):
                    continue
            entry = m.o[i0]
            res = L.m1_trade(m, i0, 1, entry, entry - k * ar, m.idx(exit_min))
            date = dstr(e + (DAY - e % DAY if e % DAY else 0))   # trade date = the Asian morning
            if res and per.ok(date):
                trades.append(tdict(date, 1, e, res))
                hold = exit_min - e
                for _ in range(seeds_pool):           # random-time baseline, same night and hold
                    for _try in range(10):
                        s = day0 + DAY + int(rng.integers(0, DAY))
                        if not in_rollover(s) and friday_cut(s) >= s + hold and L.min_to_ts(s).weekday() < 5:
                            break
                    j0 = m.idx(s)
                    if j0 < len(m.t) - 1:
                        r2 = L.m1_trade(m, j0, 1, m.o[j0], m.o[j0] - k * ar, m.idx(s + hold))
                        if r2:
                            pool.append(r2["r"])
        out.append(dict(id=f"x{ex}_k{k}_{filt}", label=f"Exit {ex:02d}:00 UTC, stop {k} Asia range, filter {filt}",
                        params=dict(exit_utc=ex, stop_k=k, filter=filt), trades=trades, pool=pool))
    return out


# ======================= daily helpers =======================
def daily_markets():
    mk = {}
    for name in ("US500", "USTEC", "US30", "DE30"):
        mk[name] = ("IDX", L.add_indicators(L.load_daily_csv(DATA / FILES[name])))
    return mk


def dcost(kind, entry, nights, legs=1):
    rt, sw, _ = DAILY_COST[kind]
    return entry * rt / 100 * legs, entry * sw / 100 * nights


def walk_daily(df, j0, side, entry, stop, last, target=None, weekday_mkt=True, exit_rule=None, skip_day0=False):
    """Walk from entry day j0 (entered at open or intraday) to close of day `last` at most.
    skip_day0: no stop/target check on the entry day (used for random-direction twins of intraday
    breakout entries, whose real trade cannot be stopped on the entry day by construction).
    Returns exit price, exit day, reason."""
    o, h, lo, c, wd = df.open.values, df.high.values, df.low.values, df.close.values, df.wd.values
    for j in range(j0, min(last, len(df) - 1) + 1):
        if j > j0 and ((side > 0 and o[j] <= stop) or (side < 0 and o[j] >= stop)):
            return o[j], j, "stop"
        if skip_day0 and j == j0:
            pass
        elif (side > 0 and lo[j] <= stop) or (side < 0 and h[j] >= stop):
            return stop, j, "stop"
        if skip_day0 and j == j0:
            pass
        elif target is not None and ((side > 0 and h[j] >= target) or (side < 0 and lo[j] <= target)):
            return target, j, "target"
        if exit_rule is not None and exit_rule(j):
            return c[j], j, "rule"
        if weekday_mkt and wd[j] == 4:
            return c[j], j, "weekend"
    j = min(last, len(df) - 1)
    return c[j], j, "time"


def nights_between(df, j0, j1, every_night):
    if every_night:
        return int((df.d.iloc[j1] - df.d.iloc[j0]).days)
    return int(j1 - j0)


def daily_trade(kind, df, j0, side, entry, stop, last, target=None, exit_rule=None, skip_day0=False):
    weekday_mkt = kind != "BTC"
    px, j1, why = walk_daily(df, j0, side, entry, stop, last, target, weekday_mkt, exit_rule, skip_day0)
    risk = abs(entry - stop)
    cs, sw = dcost(kind, entry, nights_between(df, j0, j1, DAILY_COST[kind][2]))
    if why == "target":
        cs *= 0.75
    return dict(r=((px - entry) * side - cs - sw) / risk, c_r=cs / risk, s_r=sw / risk, why=why, j1=j1)


# ======================= T4 index dip-buy =======================
def test_dip(per: Period):
    mk = daily_markets()
    out = []
    for trig, s, ex in itertools.product(["low5", "rsi2", "ll3"], [1.5, 2.5], ["sma5", "3days"]):
        trades, pool = [], []
        for name, (kind, df) in mk.items():
            c, lo, wd = df.close.values, df.low.values, df.wd.values
            busy = -1
            for i in range(205, len(df) - 1):
                if wd[i] > 2 or not (c[i] > df.sma200.values[i]) or np.isnan(df.atr14.values[i]):
                    continue
                j0 = i + 1
                entry = df.open.values[j0]
                stop = entry - s * df.atr14.values[i]
                rule = (lambda j, df=df: df.close.values[j] > df.sma5.values[j]) if ex == "sma5" else None
                last = j0 + 2
                res = daily_trade(kind, df, j0, 1, entry, stop, last, exit_rule=rule)
                date = df.d.iloc[j0].strftime("%Y-%m-%d")
                if not per.ok(date):
                    continue
                pool.append(res["r"])
                if trig == "low5":
                    hit = c[i] <= c[i - 4:i + 1].min()
                elif trig == "rsi2":
                    hit = df.rsi2.values[i] < 10
                else:
                    hit = lo[i] < lo[i - 1] < lo[i - 2] < lo[i - 3]
                if hit and j0 > busy:
                    trades.append(dict(date=date, side=1, minute=0, r=res["r"], c_r=res["c_r"], s_r=res["s_r"],
                                       why=res["why"], mkt=name))
                    busy = res["j1"]
        trades.sort(key=lambda t: t["date"])
        out.append(dict(id=f"{trig}_s{s}_{ex}", label=f"Trigger {trig}, stop {s} ATR, exit {ex}",
                        params=dict(trigger=trig, stop_atr=s, exit=ex), trades=trades, pool=pool))
    return out


# ======================= T5 BTC Monday Asia =======================
def btc_daily_atr(m):
    d = L.add_indicators(L.daily_from_m1(m, False))
    return d, d.d.values.astype("datetime64[m]").astype(np.int64)


def atr_before(d, dmin, minute):
    i = np.searchsorted(dmin, minute - DAY, side="right") - 1     # last day fully completed
    return d.atr20.values[i] if i >= 0 else np.nan


def sundays(m):
    first = m.t[0] // DAY + 1
    return [d * DAY for d in range(first, m.t[-1] // DAY) if L.min_to_ts(d * DAY).weekday() == 6]


def test_btc_monday(m: L.M1, per: Period):
    d, dmin = btc_daily_atr(m)
    out = []
    for sig, hold, k in itertools.product(["momentum", "breakout", "long"], [8, 24], [1.0, 2.0]):
        trades, pool = [], []
        for sun in sundays(m):
            S = sun + 23 * HOUR
            fri = sun - 2 * DAY + 20 * HOUR
            atr = atr_before(d, dmin, S)
            iS, iF = m.idx(S), m.idx(fri)
            if np.isnan(atr) or iS >= len(m.t) - 1 or m.t[iS] - S > 30 or iF >= iS:
                continue
            date = dstr(S + HOUR)
            if not per.ok(date):
                continue
            if sig == "breakout":
                hi, lo = m.h[iF:iS].max(), m.l[iF:iS].min()
                iE = m.idx(S + 4 * HOUR)
                u = np.flatnonzero(m.h[iS:iE] >= hi)
                w = np.flatnonzero(m.l[iS:iE] <= lo)
                fu = u[0] if len(u) else 10 ** 9
                fw = w[0] if len(w) else 10 ** 9
                if fu == fw:
                    continue
                side = 1 if fu < fw else -1
                i0 = iS + min(fu, fw)
                entry = max(m.o[i0], hi) if side > 0 else min(m.o[i0], lo)
            else:
                i0 = iS
                entry = m.o[i0]
                side = 1 if sig == "long" else (1 if m.c[iS - 1] > m.c[iF - 1] else -1)
            iX = m.idx(m.t[i0] + hold * HOUR)
            res = L.m1_trade(m, i0, side, entry, entry - side * k * atr, iX)
            flip = L.m1_trade(m, i0, -side, entry, entry + side * k * atr, iX)
            if res:
                trades.append(tdict(date, side, m.t[i0], res, flip))
            if sig == "long":                       # pool: 23:00 entries on the other 6 nights
                for dd in range(1, 7):
                    s2 = S + dd * DAY
                    j0 = m.idx(s2)
                    if j0 < len(m.t) - 1 and m.t[j0] - s2 <= 30:
                        a2 = atr_before(d, dmin, s2)
                        r2 = L.m1_trade(m, j0, 1, m.o[j0], m.o[j0] - k * a2, m.idx(s2 + hold * HOUR))
                        if r2:
                            pool.append(r2["r"])
        out.append(dict(id=f"{sig}_h{hold}_k{k}", label=f"{sig}, hold {hold} h, stop {k} ATR",
                        params=dict(signal=sig, hold_h=hold, stop_atr=k), trades=trades,
                        pool=pool if sig == "long" else None))
    return out


# ======================= six daily markets for T6/T7 =======================
def six_markets(btc, xau):
    mk = daily_markets()
    mk["XAU"] = ("XAU", L.add_indicators(L.daily_from_m1(xau, True)))
    mk["BTC"] = ("BTC", L.add_indicators(L.daily_from_m1(btc, False)))
    return mk


def tom_trade(kind, df, a, b, s):
    """Long from open of day a to close of day b, flat over weekends for weekday markets."""
    o, h, lo, c, wd = df.open.values, df.high.values, df.low.values, df.close.values, df.wd.values
    entry = o[a]
    stop = entry - s * df.atr14.values[a - 1]
    risk = entry - stop
    gross, legs, nights, j_in, px_in = 0.0, 1, 0, a, entry
    why = "time"
    for j in range(a, b + 1):
        if j > j_in and o[j] <= stop:
            gross += o[j] - px_in
            why = "stop"
            break
        if lo[j] <= stop:
            gross += stop - px_in
            why = "stop"
            break
        if j == b:
            gross += c[j] - px_in
            break
        if kind != "BTC" and wd[j] == 4:          # weekend: flat Friday close, back Monday open
            gross += c[j] - px_in
            if o[j + 1] <= stop:
                why = "weekend"
                break
            legs += 1
            j_in, px_in = j + 1, o[j + 1]
        else:
            nights += (df.d.iloc[j + 1] - df.d.iloc[j]).days if kind == "BTC" else 1
    cs, sw = dcost(kind, entry, nights, legs)
    return dict(r=(gross - cs - sw) / risk, c_r=cs / risk, s_r=sw / risk, why=why)


def test_tom(mk, per: Period):
    out = []
    for a, s, filt in itertools.product([1, 3, 4], [2, 3], ["none", "sma200"]):
        trades, pool = [], []
        for name, (kind, df) in mk.items():
            ym = df.ym.values
            months = sorted(set(ym))
            idx = {mo: np.flatnonzero(ym == mo) for mo in months}
            for mo in months:
                if mo + 1 not in idx or len(idx[mo + 1]) < 3 or len(idx[mo]) < a:
                    continue
                st, en = idx[mo][-a], idx[mo + 1][2]
                if st < 201:
                    continue
                if filt == "sma200" and not (df.close.values[st - 1] > df.sma200.values[st - 1]):
                    continue
                date = df.d.iloc[st].strftime("%Y-%m-%d")
                if not per.ok(date):
                    continue
                res = tom_trade(kind, df, st, en, s)
                trades.append(dict(date=date, side=1, minute=0, r=res["r"], c_r=res["c_r"], s_r=res["s_r"],
                                   why=res["why"], mkt=name))
            # pool: same-length windows starting on every day (step 2 days)
            L_len = a + 2
            for st in range(201, len(df) - L_len - 1, 2):
                date = df.d.iloc[st].strftime("%Y-%m-%d")
                if not per.ok(date):
                    continue
                if filt == "sma200" and not (df.close.values[st - 1] > df.sma200.values[st - 1]):
                    continue
                pool.append(tom_trade(kind, df, st, st + L_len, s)["r"])
        trades.sort(key=lambda t: t["date"])
        out.append(dict(id=f"w{a}_s{s}_{filt}", label=f"Day -{a} to +3, stop {s} ATR, filter {filt}",
                        params=dict(start_day=-a, stop_atr=s, filter=filt), trades=trades, pool=pool))
    return out


# ======================= T7 narrow range breakout =======================
def test_nr(mk, per: Period):
    out = []
    for N, inside, ex in itertools.product([4, 7], [False, True], ["1d", "3d", "2R"]):
        trades = []
        for name, (kind, df) in mk.items():
            o, h, lo, c = df.open.values, df.high.values, df.low.values, df.close.values
            rng_ = h - lo
            busy = -1
            for i in range(max(N, 20), len(df) - 1):
                if rng_[i] > rng_[i - N + 1:i + 1].min() or rng_[i] <= 0:
                    continue
                if inside and not (h[i] < h[i - 1] and lo[i] > lo[i - 1]):
                    continue
                j = i + 1
                if j <= busy:
                    continue
                date = df.d.iloc[j].strftime("%Y-%m-%d")
                if not per.ok(date):
                    continue
                up, dn = h[j] >= h[i], lo[j] <= lo[i]
                if not (up or dn):
                    continue
                if up and dn:                     # both sides traded: counted as a full loss
                    entry = h[i] if abs(o[j] - h[i]) < abs(o[j] - lo[i]) else lo[i]
                    risk = rng_[i]
                    cs, _ = dcost(kind, entry, 0)
                    r = -1 - cs / risk
                    trades.append(dict(date=date, side=1, minute=0, r=r, c_r=cs / risk, s_r=0, why="both",
                                       r_flip=r, mkt=name))
                    busy = j
                    continue
                side = 1 if up else -1
                entry = max(o[j], h[i]) if up else min(o[j], lo[i])
                stop = lo[i] if up else h[i]
                risk = abs(entry - stop)
                last = j if ex == "1d" else (j + 2 if ex == "3d" else j + 4)
                tg = entry + side * 2 * risk if ex == "2R" else None
                res = daily_trade(kind, df, j, side, entry, stop, last, tg)
                fstop = entry + side * risk
                ftg = entry - side * 2 * risk if ex == "2R" else None
                flip = daily_trade(kind, df, j, -side, entry, fstop, last, ftg, skip_day0=True)
                trades.append(dict(date=date, side=side, minute=0, r=res["r"], c_r=res["c_r"], s_r=res["s_r"],
                                   why=res["why"], r_flip=flip["r"], mkt=name))
                busy = res["j1"]
        trades.sort(key=lambda t: t["date"])
        out.append(dict(id=f"nr{N}_{'in' if inside else 'any'}_{ex}",
                        label=f"NR{N}{' + inside day' if inside else ''}, exit {ex}",
                        params=dict(nr=N, inside=inside, exit=ex), trades=trades))
    return out


# ======================= T8 gold London breakout =======================
def test_london(m: L.M1, per: Period):
    out = []
    first, last = m.t[0] // DAY + 1, m.t[-1] // DAY
    days = [d * DAY for d in range(first, last) if L.min_to_ts(d * DAY).weekday() < 5]
    for bs, tp, filt in itertools.product([0, 2], [2.0, 2.5, 3.0], [True, False]):
        trades = []
        for d0 in days:
            date = dstr(d0)
            if not per.ok(date):
                continue
            a, b = m.idx(d0 + bs * HOUR), m.idx(d0 + 7 * HOUR)
            if b - a < 200:
                continue
            hi, lo = m.h[a:b].max(), m.l[a:b].min()
            px = m.c[b - 1]
            size = (hi - lo) / px * 100
            if filt and not (0.30 <= size <= 1.60):
                continue
            e = m.idx(d0 + 16 * HOUR)
            u = np.flatnonzero(m.h[b:e] >= hi)
            w = np.flatnonzero(m.l[b:e] <= lo)
            fu = u[0] if len(u) else 10 ** 9
            fw = w[0] if len(w) else 10 ** 9
            if fu == fw:
                continue
            side = 1 if fu < fw else -1
            i0 = b + min(fu, fw)
            entry = max(m.o[i0], hi) if side > 0 else min(m.o[i0], lo)
            stop = lo if side > 0 else hi
            if abs(entry - stop) > 0.006 * entry:
                stop = entry - side * 0.006 * entry
            risk = abs(entry - stop)
            iX = m.idx(d0 + 19 * HOUR)
            res = L.m1_trade(m, i0, side, entry, stop, iX, entry + side * tp * risk, 1.5)
            flip = L.m1_trade(m, i0, -side, entry, entry + side * risk, iX, entry - side * tp * risk, 1.5)
            if res:
                trades.append(tdict(date, side, m.t[i0], res, flip))
        out.append(dict(id=f"b{bs:02d}_tp{tp}_{'f' if filt else 'nof'}",
                        label=f"Box {bs:02d}-07 UTC, target {tp}R, range filter {'on' if filt else 'off'}",
                        params=dict(box_start=bs, target_r=tp, range_filter=filt), trades=trades))
    return out


# ======================= T9 BTC late evening =======================
def test_btc_evening(m: L.M1, per: Period):
    d, dmin = btc_daily_atr(m)
    rng = np.random.default_rng(9)
    trades, pool = [], []
    for day in range(m.t[0] // DAY + 21, m.t[-1] // DAY):
        e = day * DAY + 22 * HOUR + 30
        date = dstr(e)
        if not per.ok(date):
            continue
        atr = atr_before(d, dmin, e)
        i0 = m.idx(e)
        if np.isnan(atr) or i0 >= len(m.t) - 1 or m.t[i0] - e > 30:
            continue
        res = L.m1_trade(m, i0, 1, m.o[i0], m.o[i0] - atr, m.idx(e + 90))
        if res:
            trades.append(tdict(date, 1, e, res))
        for _ in range(3):
            while True:
                s = day * DAY + int(rng.integers(0, DAY))
                if not in_rollover(s):
                    break
            j0 = m.idx(s)
            if j0 < len(m.t) - 1:
                r2 = L.m1_trade(m, j0, 1, m.o[j0], m.o[j0] - atr, m.idx(s + 90))
                if r2:
                    pool.append(r2["r"])
    return [dict(id="long_2230_0000", label="Long 22:30-00:00 UTC, stop 1 daily ATR",
                 params=dict(entry="22:30", exit="00:00", stop_atr=1.0), trades=trades, pool=pool)]


# ======================= T10 BTC CME gap =======================
def test_cme_gap(m: L.M1, per: Period):
    d, dmin = btc_daily_atr(m)
    out = []
    for g, smode in itertools.product([0.25, 0.5, 1.0], ["gap", "atr"]):
        trades = []
        for sun in sundays(m):
            S = sun + 23 * HOUR
            fri = pd.Timestamp(L.min_to_ts(sun - 2 * DAY).strftime("%Y-%m-%d") + " 16:00", tz="America/Chicago")
            fmin = L.to_min(fri.tz_convert("UTC").tz_localize(None))
            iF, iS = m.idx(fmin), m.idx(S)
            atr = atr_before(d, dmin, S)
            if np.isnan(atr) or iS >= len(m.t) - 1 or m.t[iS] - S > 30 or iF >= iS:
                continue
            date = dstr(S + HOUR)
            if not per.ok(date):
                continue
            fpx = m.c[iF - 1]
            entry = m.o[iS]
            gap = entry - fpx
            if abs(gap) < g * atr:
                continue
            side = -1 if gap > 0 else 1
            dist = abs(gap) if smode == "gap" else atr
            iX = m.idx(S + 5 * DAY - 3 * HOUR)        # Friday 20:00 UTC
            res = L.m1_trade(m, iS, side, entry, entry - side * dist, iX, fpx)
            flip = L.m1_trade(m, iS, -side, entry, entry + side * dist, iX, entry - side * abs(gap))
            if res:
                trades.append(tdict(date, side, S, res, flip))
        out.append(dict(id=f"g{g}_{smode}", label=f"Gap >= {g} ATR, stop {'1x gap' if smode == 'gap' else '1 ATR'}",
                        params=dict(min_gap_atr=g, stop=smode), trades=trades))
    return out


# ======================= T11 noise area US500 =======================
def test_noise(per: Period):
    import us500_orb_backtest as orb
    dates, wds, bars = orb.load_days(DATA / FILES["US500M1"])
    C = bars[:, :, 3] / 100.0
    Lw = bars[:, :, 2] / 100.0
    Hh = bars[:, :, 1] / 100.0
    O = bars[:, 0, 0] / 100.0
    spread, slip = 0.60, 0.10
    out = []
    for Lk, step, w in itertools.product([14, 20], [30, 60], [1.0, 1.25, 1.5]):
        cps = list(range(30, 361, step))
        mv = np.abs(C[:, [c - 1 for c in cps]] / O[:, None] - 1)
        trades = []
        for d in range(Lk + 1, len(dates)):
            if not per.ok(dates[d]):
                continue
            sig = mv[d - Lk:d].mean(axis=0)
            pc = C[d - 1, -1]
            ub = max(O[d], pc) * (1 + w * sig)
            lb = min(O[d], pc) * (1 - w * sig)
            pos = None
            ci = 0
            while ci < len(cps):
                cp = cps[ci]
                p = C[d, cp - 1]
                if pos is None:
                    if cp >= 360:
                        break
                    side = 1 if p > ub[ci] else (-1 if p < lb[ci] else 0)
                    if side:
                        width = w * sig[ci] * O[d]
                        pos = dict(side=side, entry=p, stop=p - side * width, bar=cp, bar0=cp, risk=width)
                    ci += 1
                    continue
                # walk minutes from last check to this checkpoint for the hard stop
                s0 = pos["bar"]
                seg_l, seg_h = Lw[d, s0:cp], Hh[d, s0:cp]
                hit = np.flatnonzero(seg_l <= pos["stop"]) if pos["side"] > 0 else np.flatnonzero(seg_h >= pos["stop"])
                exit_px, why = None, None
                if len(hit):
                    exit_px, why, ebar = pos["stop"], "stop", s0 + hit[0]
                elif (pos["side"] > 0 and p < ub[ci]) or (pos["side"] < 0 and p > lb[ci]):
                    exit_px, why, ebar = p, "trail", cp
                elif cp >= 360:
                    pass
                if exit_px is None:
                    pos["bar"] = cp
                    ci += 1
                    continue
                trades.append(_noise_trade(dates[d], pos, exit_px, why, ebar, Lw[d], Hh[d], spread, slip))
                pos = None            # re-check the same checkpoint for a new entry
            if pos is not None:       # close at 15:58 bar close, stop checked to then
                s0 = pos["bar"]
                seg_l, seg_h = Lw[d, s0:389], Hh[d, s0:389]
                hit = np.flatnonzero(seg_l <= pos["stop"]) if pos["side"] > 0 else np.flatnonzero(seg_h >= pos["stop"])
                if len(hit):
                    trades.append(_noise_trade(dates[d], pos, pos["stop"], "stop", s0 + hit[0], Lw[d], Hh[d], spread, slip))
                else:
                    trades.append(_noise_trade(dates[d], pos, C[d, 388], "time", 389, Lw[d], Hh[d], spread, slip))
        out.append(dict(id=f"L{Lk}_s{step}_w{w}", label=f"Lookback {Lk} d, check every {step} min, width {w}",
                        params=dict(lookback=Lk, step=step, width=w), trades=trades))
    return out


def _noise_trade(date, pos, exit_px, why, ebar, Lw, Hh, spread, slip):
    side, entry, risk = pos["side"], pos["entry"], pos["risk"]
    cost = spread + 2 * slip
    r = ((exit_px - entry) * side - cost) / risk
    # flipped side: same entry and exit time, its own hard stop
    fstop = entry + side * risk
    seg = Hh[pos["bar0"]:ebar + 1] if side > 0 else Lw[pos["bar0"]:ebar + 1]
    fhit = (seg >= fstop).any() if side > 0 else (seg <= fstop).any()
    fexit = fstop if fhit else exit_px
    rf = ((fexit - entry) * -side - cost) / risk
    return dict(date=date, side=side, minute=int(pos["bar"]), r=r, c_r=cost / risk, s_r=0.0, why=why, r_flip=rf)


# ======================= judging and writing =======================
TESTS = {
    "T1": dict(market="BTC", symbol="BTCUSDm", strategy="Trend breakout H4", sid="TRENDH4", years=range(2018, 2026)),
    "T2": dict(market="XAU", symbol="XAUUSDm", strategy="Trend breakout H4", sid="TRENDH4", years=range(2017, 2026)),
    "T3": dict(market="XAU", symbol="XAUUSDm", strategy="Gold Asia-session drift", sid="GOLDASIA", years=range(2017, 2026)),
    "T4": dict(market="IDX4", symbol="US500m+USTECm+US30m+DE30m", strategy="Index washout dip-buy", sid="DIPBUY",
               years=range(2019, 2026)),
    "T5": dict(market="BTC", symbol="BTCUSDm", strategy="BTC Monday Asia open", sid="BTCMONDAY", years=range(2018, 2026)),
    "T6": dict(market="MULTI6", symbol="4 indices + XAUUSDm + BTCUSDm", strategy="Turn of month", sid="TOM",
               years=range(2018, 2026)),
    "T7": dict(market="MULTI6", symbol="4 indices + XAUUSDm + BTCUSDm", strategy="Narrow-range breakout", sid="NR7",
               years=range(2018, 2026)),
    "T8": dict(market="XAU", symbol="XAUUSDm", strategy="Gold London breakout", sid="GOLDLDN", years=range(2017, 2026)),
    "T9": dict(market="BTC", symbol="BTCUSDm", strategy="BTC late-evening hours", sid="BTCEVE", years=range(2018, 2026)),
    "T10": dict(market="BTC", symbol="BTCUSDm", strategy="BTC CME weekend gap", sid="CMEGAP", years=range(2018, 2026)),
    "T11": dict(market="US500", symbol="US500m", strategy="Noise-area intraday momentum", sid="NOISE",
                years=range(2024, 2026)),
}


def evaluate(var, years, seeds):
    tr = var["trades"]
    rs = [t["r"] for t in tr]
    st, yrs = L.summarize(tr)
    long_ok = None
    if var.get("pool") is not None:
        beat, med = L.beats_pool(rs, var["pool"], seeds)
        base = dict(kind="random timing (same rules)", runs=seeds, pf_median=round(med, 3), beats_pct=round(beat, 1),
                    pool=len(var["pool"]))
    elif tr and "r_flip" in tr[0]:
        rf = [t["r_flip"] for t in tr]
        beat, med = L.beats_flip(rs, rf, seeds)
        base = dict(kind="random direction", runs=seeds, pf_median=round(med, 3), beats_pct=round(beat, 1))
        long_tot = sum(t["r"] if t["side"] > 0 else t["r_flip"] for t in tr)
        long_ok = st["tot_r"] > long_tot
    else:
        beat, base = 0.0, None
    checks, passed, ny, nyears = L.judge(st, yrs, beat, long_ok, list(years))
    extra = dict(pf_cost_2x=round(L.pf_of([t["r"] - t["c_r"] - t["s_r"] for t in tr]), 3) if tr else 0,
                 pf_no_swap=round(L.pf_of([t["r"] + t["s_r"] for t in tr]), 3) if tr else 0,
                 years_profitable=f"{ny}/{nyears}",
                 exits={k: sum(1 for t in tr if t["why"] == k) for k in sorted({t['why'] for t in tr})})
    if long_ok is not None:
        extra["always_long_tot_r"] = round(sum(t["r"] if t["side"] > 0 else t["r_flip"] for t in tr), 2)
    if tr and "mkt" in tr[0]:
        extra["by_market"] = {mk: L.compute_stats([t["r"] for t in tr if t["mkt"] == mk])
                              for mk in sorted({t["mkt"] for t in tr})}
    trades = [[t["date"], t["side"], t["minute"], t["r"], t["why"]] for t in tr]
    return make_variation(var["id"], var["label"], var["params"], trades, checks, passed, base, extra)


def write_test(tid, variations, tries_before, seeds, data_desc):
    meta = TESTS[tid]
    vs = [evaluate(v, meta["years"], seeds) for v in variations]
    npass = sum(v["passed"] for v in vs)
    best = max(vs, key=lambda v: (v["stats"]["pf"] if v["stats"]["n"] >= 30 else 0))
    test_id = f"{RUN_DATE}_{meta['market']}_{meta['sid']}_v1"
    doc = dict(
        test_id=test_id, run_date=RUN_DATE, kind="backtest", market=meta["market"], symbol=meta["symbol"],
        strategy=meta["strategy"], strategy_id=meta["sid"], version="v1", period="in_sample",
        data=data_desc, costs=dict(estimate=True, note="No swap or spread screenshots: see niche_lib.COSTS and DAILY_COST"),
        script="backtests/niche_ideas_v1.py", pass_bar=dict(text=L.PASS_BAR_TEXT, checks=L.CHECK_LABELS),
        fixed_settings=dict(test=tid, tries_before=tries_before), grid={},
        verdict="pass" if npass else "fail",
        summary=(f"{npass} of {len(vs)} passed. Best: {best['label']}: {best['stats']['n']} trades, "
                 f"PF {best['stats']['pf']:.2f}, {best['stats']['tot_r']:+.1f}R, DD {best['stats']['dd_r']:.1f}R, "
                 f"years profitable {best['extra']['years_profitable']}, beats "
                 f"{(best['baseline'] or {}).get('beats_pct', 0):.0f}% random."),
        next="See results/2026-12-15_Niche_v1.md", variations=vs)
    path = write_results(doc)
    return doc, path


def table(doc):
    rows = []
    for v in doc["variations"]:
        s = v["stats"]
        b = (v["baseline"] or {}).get("beats_pct", 0)
        rows.append(f"  {v['id']:<24} n={s['n']:>5} PF={s['pf']:>5.2f} R={s['tot_r']:>+8.1f} DD={s['dd_r']:>6.1f} "
                    f"yrs={v['extra']['years_profitable']:>5} beat={b:>5.1f} PF2x={v['extra']['pf_cost_2x']:.2f} "
                    f"PFnoswap={v['extra']['pf_no_swap']:.2f} {'PASS' if v['passed'] else ''}")
    return "\n".join(rows)


def main():
    global DATA
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--only", default="")
    ap.add_argument("--seeds", type=int, default=L.SEEDS)
    ap.add_argument("--holdout", default="", help="T3:var_id,T1:var_id  (frozen settings, once)")
    a = ap.parse_args()
    DATA = Path(a.data)
    hold = dict(x.split(":") for x in a.holdout.split(",") if x)
    per = Period(holdout=bool(hold))
    only = [x for x in a.only.split(",") if x] or list(TESTS)
    if hold:
        only = list(hold)
    need_btc = any(t in only for t in ("T1", "T5", "T6", "T7", "T9", "T10"))
    need_xau = any(t in only for t in ("T2", "T3", "T6", "T7", "T8"))
    btc = L.load_m1("BTC", DATA / FILES["BTC"]) if need_btc else None
    xau = L.load_m1("XAU", DATA / FILES["XAU"], start="2017-04-27") if need_xau else None
    six = six_markets(btc, xau) if any(t in only for t in ("T6", "T7")) else None
    runners = {
        "T1": lambda: test_trend(btc, per, False), "T2": lambda: test_trend(xau, per, True),
        "T3": lambda: test_gold_asia(xau, per), "T4": lambda: test_dip(per),
        "T5": lambda: test_btc_monday(btc, per), "T6": lambda: test_tom(six, per),
        "T7": lambda: test_nr(six, per), "T8": lambda: test_london(xau, per),
        "T9": lambda: test_btc_evening(btc, per), "T10": lambda: test_cme_gap(btc, per),
        "T11": lambda: test_noise(per),
    }
    tries = TRIES_BEFORE
    order = ["T1", "T2", "T3", "T4", "T5", "T6", "T7", "T8", "T9", "T10", "T11"]
    for tid in order:
        n_settings = {"T1": 18, "T2": 18, "T3": 18, "T4": 12, "T5": 12, "T6": 12, "T7": 12, "T8": 12,
                      "T9": 1, "T10": 6, "T11": 12}[tid]
        if tid not in only:
            tries += n_settings
            continue
        vars_ = runners[tid]()
        if hold:
            v = [x for x in vars_ if x["id"] == hold[tid]][0]
            st, yrs = L.summarize(v["trades"])
            print(tid, v["id"], "HOLDOUT 2026:", st)
            log = Path(__file__).resolve().parents[1] / "results" / "holdout_log.json"
            j = json.loads(log.read_text())
            j["uses"].append(dict(date=RUN_DATE, kind="formal", strategy_id=TESTS[tid]["sid"],
                                  market=TESTS[tid]["market"], test_id=f"{RUN_DATE}_{TESTS[tid]['market']}_{TESTS[tid]['sid']}_v1",
                                  settings=v["label"], n=st["n"], pf=st["pf"], tot_r=st["tot_r"],
                                  note="Formal hold-out of frozen settings that passed in-sample. Bar: profitable, PF >= 1.1."))
            log.write_text(json.dumps(j, indent=1))
            continue
        fmap = {"BTC": FILES["BTC"], "XAU": FILES["XAU"], "US500": FILES["US500M1"]}
        desc = dict(file=fmap.get(TESTS[tid]["market"], "4 daily index files (+ BTC/XAU M1 for MULTI6)"),
                    to="2025-12-31")
        if a.seeds < L.SEEDS:
            for v in vars_:
                ev = evaluate(v, TESTS[tid]["years"], a.seeds)
                s = ev["stats"]
                print(f"{tid} {v['id']:<24} n={s['n']:>5} PF={s['pf']:.2f} R={s['tot_r']:+.1f} "
                      f"DD={s['dd_r']:.1f} yrs={ev['extra']['years_profitable']} "
                      f"beat={(ev['baseline'] or {}).get('beats_pct', 0)}")
            continue
        doc, path = write_test(tid, vars_, tries, a.seeds, desc)
        tries += n_settings
        print(f"== {tid} {doc['strategy']} -> {path.name}\n{table(doc)}\n   {doc['summary']}", flush=True)


DATA = Path(".")
if __name__ == "__main__":
    main()
