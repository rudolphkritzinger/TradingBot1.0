"""Shared engine for the niche ideas v1 tests (BTC, gold, index daily, US500 M1).

Plain English: this file loads price history, charges realistic costs, walks each trade through the
price bars until its stop, target or time exit, and builds the random baselines every test is compared
with. The test rules themselves live in niche_ideas_v1.py.

Conventions
- Prices are MT5 bid prices. Every trade pays one spread plus slippage on entry and exit, plus swap
  for every rollover it is held through. Results are in R: 1R = distance from entry to the hard stop.
- Cautious fills: if one bar touches both stop and target, the stop counts. On the entry bar only the
  stop is checked.
- In-sample = before 2026-01-01. 2026 is the hold-out and is only used by --holdout on frozen settings.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from results_format import compute_stats  # noqa: E402

HOLDOUT = "2026-01-01"
CACHE = Path("/tmp/niche_cache")
SEEDS = 200

# ---------- cost estimates (no swap/spread screenshots were sent: ESTIMATES) ----------
COSTS = {
    "BTC": dict(point=0.01, pre2021_spread_pct=0.10, slip_pct=0.01, swap_pct=0.05, swap_days="all"),
    # Real BTCUSDm spec (Rudolph's MT5 screenshot, 2026-12-15): swap long -1047.3 points (= -10.473 USD per BTC
    # per night, Mon-Thu x1, Fri x3), swap short 0. As % of price at the time (BTC ~45,500): 0.0230% per night.
    "BTC_REAL": dict(swap_long_pct=10.473 / 45500 * 100, swap_short_pct=0.0, swap_long_usd=10.473),
    # Other coins (Binance prices, 2026-12-23 plan): assumed 0.10% spread, 0.02% slippage per side, BTC's real swap.
    "COIN": dict(spread_pct=0.10, slip_pct=0.02),
    "XAU": dict(point=0.001, pre2021_spread_abs=0.30, slip_abs=0.05, swap_pct=0.02, swap_days="wed3"),
    "IDX": dict(spread_pct=0.02, slip_pct=0.005, swap_pct=0.02),
}
BTC_SWAP_MODE = "estimate"      # "estimate" (v1) | "real_pct" (v1b main) | "real_usd" (v1b stress)


# ---------- M1 data ----------
class M1:
    """Continuous 1-minute bars. t = UTC minutes since epoch (int64). spr = spread in price units."""

    def __init__(self, name, t, o, h, l, c, spr):
        self.name, self.t, self.o, self.h, self.l, self.c, self.spr = name, t, o, h, l, c, spr

    def idx(self, minute):
        """First bar at or after this UTC minute."""
        return int(np.searchsorted(self.t, minute, side="left"))


def load_m1(name, csv_path, start=None):
    CACHE.mkdir(exist_ok=True)
    cp = CACHE / f"{name}.npz"
    if cp.exists():
        z = np.load(cp)
        t, o, h, l, c, sp = (z[k] for k in ("t", "o", "h", "l", "c", "sp"))
    else:
        df = pd.read_csv(csv_path, sep="\t")
        df.columns = [x.strip("<>").lower() for x in df.columns]
        ts = pd.to_datetime(df["date"] + " " + df["time"], format="%Y.%m.%d %H:%M:%S")
        t = ts.values.astype("datetime64[m]").astype(np.int64)
        o, h, l, c = (df[k].values.astype(float) for k in ("open", "high", "low", "close"))
        sp = df["spread"].values.astype(float)
        np.savez(cp, t=t, o=o, h=h, l=l, c=c, sp=sp)
    keep = np.ones(len(t), bool)
    if start:
        keep &= t >= to_min(start)
    t, o, h, l, c, sp = (a[keep] for a in (t, o, h, l, c, sp))
    k = COSTS[name]
    spr = sp * k["point"]
    pre = t < to_min("2021-01-01")
    if name == "BTC":
        spr = np.where(pre | (sp <= 0), c * k["pre2021_spread_pct"] / 100, spr)
    else:
        spr = np.where(pre | (sp <= 0), k["pre2021_spread_abs"], spr)
    return M1(name, t, o, h, l, c, spr)


def to_min(s):
    return int(pd.Timestamp(s).value // 60_000_000_000)


def min_to_ts(m):
    return pd.Timestamp(int(m) * 60_000_000_000)


def slip_of(m: M1, i):
    k = COSTS[m.name]
    return m.c[i] * k["slip_pct"] / 100 if "slip_pct" in k else k["slip_abs"]


def rollovers(name, t0, t1):
    """Swap nights charged between UTC minutes t0 and t1 (rollover taken as 21:30 UTC)."""
    d0 = (t0 - 1290) // 1440      # day index of the last rollover at/before t0 (21:30 = 1290 min)
    d1 = (t1 - 1290) // 1440
    n = int(d1 - d0)
    if n <= 0:
        return 0
    if name == "BTC" and BTC_SWAP_MODE == "estimate":
        return n
    if name in ("BTC", "COIN"):   # real Exness spec: Mon-Thu x1, Fri x3, Sat/Sun none
        tot = 0
        for d in range(d0 + 1, d1 + 1):
            wd = pd.Timestamp(d * 1440 * 60_000_000_000).weekday()
            tot += 3 if wd == 4 else (0 if wd >= 5 else 1)
        return tot
    # gold / FX style: weekdays only, Wednesday counts 3 (weekend charge)
    tot = 0
    for d in range(d0 + 1, d1 + 1):
        wd = (pd.Timestamp(d * 1440 * 60_000_000_000).weekday())
        tot += 3 if wd == 2 else (0 if wd >= 5 else 1)
    return tot


def m1_cost(m: M1, i0, i1, side=1):
    """Price-unit costs of a round trip entered at bar i0 and left at bar i1: (spread+slippage, swap)."""
    i1 = min(i1, len(m.t) - 1)
    spread = (m.spr[i0] + m.spr[i1]) / 2
    slip = slip_of(m, i0) * 2
    nights = rollovers(m.name, m.t[i0], m.t[i1])
    if m.name == "COIN" or (m.name == "BTC" and BTC_SWAP_MODE != "estimate"):
        rb = COSTS["BTC_REAL"]
        if m.name == "BTC" and BTC_SWAP_MODE == "real_usd":
            per = rb["swap_long_usd"] if side > 0 else 0.0
        else:
            per = m.c[i0] * (rb["swap_long_pct"] if side > 0 else rb["swap_short_pct"]) / 100
        return spread + slip, nights * per
    swap = nights * m.c[i0] * COSTS[m.name]["swap_pct"] / 100
    return spread + slip, swap


def walk(m: M1, i0, side, entry, stop, i_end, target=None, be_r=None):
    """Walk a trade from bar i0 (entry bar) to bar i_end (exclusive: time exit at open of i_end).
    Returns (exit_price, exit_bar, reason)."""
    risk = abs(entry - stop)
    i_end = min(i_end, len(m.t) - 1)
    if i_end <= i0:
        return m.o[i0], i0, "time"
    lo, hi = m.l[i0:i_end], m.h[i0:i_end]
    adverse = lo if side > 0 else hi
    fav = hi if side > 0 else lo

    def first(mask, start=0):
        k = np.flatnonzero(mask[start:])
        return k[0] + start if len(k) else None

    st = stop
    hit_stop = first((adverse <= st) if side > 0 else (adverse >= st))
    hit_tgt = None
    if target is not None:
        hit_tgt = first((fav >= target) if side > 0 else (fav <= target), 1)
    if be_r is not None:
        be_lvl = entry + side * be_r * risk
        k_be = first((fav >= be_lvl) if side > 0 else (fav <= be_lvl), 1)
        if k_be is not None and (hit_stop is None or k_be < hit_stop):
            hit2 = first((adverse <= entry) if side > 0 else (adverse >= entry), k_be + 1)
            hit_stop, st = hit2, entry
    cands = []
    if hit_stop is not None:
        cands.append((hit_stop, 0, "stop"))
    if hit_tgt is not None:
        cands.append((hit_tgt, 1, "target"))
    if not cands:
        return m.o[i_end], i_end, "time"
    k, pri, why = min(cands)
    i = i0 + k
    if why == "stop":
        px = m.o[i] if (side > 0 and m.o[i] < st and k > 0) or (side < 0 and m.o[i] > st and k > 0) else st
        if why == "stop" and st == entry:
            why = "breakeven"
        return px, i, why
    return target, i, why


def m1_trade(m: M1, i0, side, entry, stop, i_end, target=None, be_r=None):
    """Full trade in R after costs. entry: price before slippage.
    Returns r (net), c_r (spread+slippage in R), s_r (swap in R)."""
    risk = abs(entry - stop)
    if risk <= 0:
        return None
    px, i1, why = walk(m, i0, side, entry, stop, i_end, target, be_r)
    gross = (px - entry) * side
    cs, sw = m1_cost(m, i0, i1, side)
    if why == "target":           # limit order: no exit slippage
        cs -= slip_of(m, i0)
    return dict(r=(gross - cs - sw) / risk, c_r=cs / risk, s_r=sw / risk, i0=i0, i1=i1, why=why, side=side)


# ---------- daily bars ----------
def load_daily_csv(path):
    df = pd.read_csv(path, sep="\t")
    df.columns = [x.strip("<>").lower() for x in df.columns]
    df["d"] = pd.to_datetime(df["date"], format="%Y.%m.%d")
    return merge_sunday(df[["d", "open", "high", "low", "close"]])


def merge_sunday(df):
    """Fold Sunday stub bars into the following Monday."""
    rows = []
    carry = None
    for r in df.itertuples(index=False):
        if r.d.weekday() == 6:
            carry = r
            continue
        if r.d.weekday() == 5:
            continue
        if carry is not None and (r.d - carry.d).days == 1:
            rows.append((r.d, carry.open, max(carry.high, r.high), min(carry.low, r.low), r.close))
        else:
            rows.append((r.d, r.open, r.high, r.low, r.close))
        carry = None
    return pd.DataFrame(rows, columns=["d", "open", "high", "low", "close"])


def daily_from_m1(m: M1, weekdays_only):
    s = pd.DataFrame({"t": m.t, "o": m.o, "h": m.h, "l": m.l, "c": m.c})
    s["day"] = s.t // 1440
    g = s.groupby("day").agg(open=("o", "first"), high=("h", "max"), low=("l", "min"), close=("c", "last"),
                             n=("o", "size"))
    g = g[g.n >= 60]
    g["d"] = pd.to_datetime(g.index.values * 1440 * 60_000_000_000)
    df = g.reset_index(drop=True)[["d", "open", "high", "low", "close"]]
    if weekdays_only:
        df = merge_sunday(df)
    return df


def add_indicators(df):
    df = df.copy().reset_index(drop=True)
    c = df.close
    df["sma200"] = c.rolling(200).mean().shift(0)
    df["sma5"] = c.rolling(5).mean()
    df["sma50"] = c.rolling(50).mean()
    pc = c.shift(1)
    tr = pd.concat([df.high - df.low, (df.high - pc).abs(), (df.low - pc).abs()], axis=1).max(axis=1)
    df["atr14"] = tr.rolling(14).mean()
    df["atr20"] = tr.rolling(20).mean()
    d = c.diff()
    up, dn = d.clip(lower=0), (-d).clip(lower=0)
    rs = up.ewm(alpha=0.5, adjust=False).mean() / dn.ewm(alpha=0.5, adjust=False).mean()
    df["rsi2"] = 100 - 100 / (1 + rs)
    df["wd"] = df.d.dt.weekday
    df["year"] = df.d.dt.year
    df["ym"] = df.d.dt.year * 12 + df.d.dt.month
    return df


# ---------- judging ----------
def pf_of(rs):
    rs = np.asarray(rs, float)
    gw, gl = rs[rs > 0].sum(), -rs[rs <= 0].sum()
    return gw / gl if gl > 0 else 99.0


def beats_flip(rs, rs_flip, seeds=SEEDS):
    """Random direction: each trade randomly keeps or flips its side. % of runs the real PF beats."""
    rs, rf = np.asarray(rs, float), np.asarray(rs_flip, float)
    if len(rs) == 0:
        return 0.0, 0.0
    rng = np.random.default_rng(12345)
    real = pf_of(rs)
    pfs = []
    for _ in range(seeds):
        k = rng.random(len(rs)) < 0.5
        pfs.append(pf_of(np.where(k, rs, rf)))
    pfs = np.array(pfs)
    return float((real > pfs).mean() * 100), float(np.median(pfs))


def beats_pool(rs, pool, seeds=SEEDS):
    """Random timing: draw the same number of trades from a pool of random-time trades."""
    rs, pool = np.asarray(rs, float), np.asarray(pool, float)
    if len(rs) == 0 or len(pool) == 0:
        return 0.0, 0.0
    rng = np.random.default_rng(12345)
    real = pf_of(rs)
    pfs = np.array([pf_of(rng.choice(pool, len(rs), replace=True)) for _ in range(seeds)])
    return float((real > pfs).mean() * 100), float(np.median(pfs))


def judge(stats, years, beat, long_check=None, all_years=None):
    """Fixed pass bar. years: {year: stats}. all_years: list of in-sample years that must be profitable."""
    yrs = all_years or sorted(years)
    prof = {y: years.get(str(y), {}).get("tot_r", 0) > 0 for y in yrs}
    checks = {
        "pf_1.2": stats["pf"] >= 1.2,
        "trades_150": stats["n"] >= 150,
        "every_year": all(prof.values()),
        "dd_15R": stats["dd_r"] <= 15,
        "beats_random_95": beat >= 95,
    }
    if long_check is not None:
        checks["beats_long"] = bool(long_check)
    return checks, all(checks.values()), sum(prof.values()), len(prof)


CHECK_LABELS = {"pf_1.2": "PF >= 1.2", "trades_150": "150+ trades", "every_year": "Every in-sample year profitable",
                "dd_15R": "Drawdown <= 15R", "beats_random_95": "Beats 95% random",
                "beats_long": "Beats always-long"}
PASS_BAR_TEXT = [
    "Profit factor 1.2 or more after spread, slippage and swap (fixed bar)",
    "150 or more trades",
    "Profitable in every calendar year of the in-sample period, each on its own",
    "Worst drawdown 15R or less",
    "Better than 95% of 200 random runs (random direction, or random timing for long-only rules)",
    "Two-sided rules: total R above the same trades taken always long",
    "Later, once only, on frozen settings: 2026 profitable with profit factor 1.1 or more, then the demo forward test",
]


def summarize(trades):
    """trades: list of dicts with date (YYYY-MM-DD) and r. Returns stats, years."""
    rs = [t["r"] for t in trades]
    st = compute_stats(rs)
    years = {}
    for y in sorted({t["date"][:4] for t in trades}):
        years[y] = compute_stats([t["r"] for t in trades if t["date"][:4] == y])
    return st, years
