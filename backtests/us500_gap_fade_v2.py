"""US500 gap fade held up to 5 sessions, refining round (v2). Plan: results/plans/2026-12-23_US500_GapFade_v2_plan.md

Plain English: when the US500 opens far from yesterday's close, bet that it comes partly back. Twelve versions are tried on
2005-2015, one is picked by a rule written beforehand, and only that one is run on 2016-2023.

Usage (DIR holds the downloaded prices):
    python backtests/us500_gap_fade_v2.py --fetch DIR     # Oanda SPX500 2005-2015 (GitHub), SPY 2016-2025 (Alpaca)
    python backtests/us500_gap_fade_v2.py --gate DIR      # does SPY reproduce the v1 lead on Dec 2023-2025?
    python backtests/us500_gap_fade_v2.py --refine DIR    # step 1: 12 versions on 2005-2015, writes the results file
    python backtests/us500_gap_fade_v2.py --check DIR VERSION_ID   # step 2, once: 2016 to 13 Dec 2023
2026 is never downloaded or loaded here.
"""
from __future__ import annotations

import itertools
import json
import math
import subprocess
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from results_format import compute_stats, make_variation, write_results  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
TEST_ID = "2026-12-23_US500_GapFade_v2"
NY, NB = "America/New_York", 390
ENTRY, CLOSE, HOLD, ATR_N, SMA_N = 15, 388, 5, 20, 200     # 9:45 bar, 15:58 bar, sessions, sessions, sessions
SPREAD, SLIP, FEE = 0.00011, 0.000018, 0.0002              # share of price: per trade, per side, per night (second case)
RUNS = 2000
GRID = dict(side=["both", "trend", "long"], stop=[1.0, 2.0], gap=[0.25, 0.50])
ORIGINAL = dict(side="both", stop=1.0, gap=0.25)
SIDE_TEXT = {"both": "both directions", "trend": "with the 200-session average", "long": "buy only"}


# ---------- prices ----------
def fetch(d: Path):
    d.mkdir(parents=True, exist_ok=True)
    src = "pyfinancialdata/data/currencies/oanda/SPX500_USD"
    subprocess.run(["git", "clone", "-q", "--filter=blob:none", "--sparse", "--depth", "1",
                    "https://github.com/FutureSharks/financial-data", str(d / "repo")], check=True)
    subprocess.run(["git", "-C", str(d / "repo"), "sparse-checkout", "set", "--no-cone", src], check=True)
    o = pd.concat(pd.read_csv(f) for y in range(2005, 2016) for f in sorted((d / "repo" / src / str(y)).glob("*.csv")))
    o = o.sort_values("time")                                # the file names sort month 10 before month 2
    o.rename(columns=dict(time="t", open="o", high="h", low="l", close="c"))[list("tohlc")].to_csv(d / "oanda.csv.gz", index=False)
    rows, tok = [], None
    while True:
        q = dict(symbols="SPY", timeframe="1Min", start="2016-01-01T00:00:00Z", end="2025-12-31T23:59:00Z", limit=10000,
                 adjustment="all", feed="sip", **({"page_token": tok} if tok else {}))
        with urllib.request.urlopen("https://data.alpaca.markets/v2/stocks/bars?" + urllib.parse.urlencode(q), timeout=90) as r:
            j = json.load(r)
        rows += [(b["t"], b["o"], b["h"], b["l"], b["c"], b["v"]) for b in (j["bars"] or {}).get("SPY", [])]
        tok = j.get("next_page_token")
        if not tok:
            break
        time.sleep(0.33)                                     # free plan: 200 requests a minute
    pd.DataFrame(rows, columns=list("tohlcv")).to_csv(d / "spy.csv.gz", index=False)


class Prices:
    """Continuous 1-minute bars plus full New York sessions [day, minute from 9:30, o/h/l/c]."""

    def __init__(self, path: Path, first: str, last: str):
        df = pd.read_csv(path)
        ts = pd.to_datetime(df.t, utc=True)
        ny = ts.dt.tz_convert(NY)
        day = ny.dt.strftime("%Y-%m-%d")
        keep = ((day >= first) & (day <= last)).to_numpy()
        df, ts, ny, day = df[keep], ts[keep], ny[keep], day[keep]
        self.t = ts.dt.tz_localize(None).to_numpy().astype("datetime64[m]").astype(np.int64)
        assert (np.diff(self.t) > 0).all()
        self.o, self.h, self.l, self.c = (df[k].to_numpy(float) for k in "ohlc")
        m = (ny.dt.hour * 60 + ny.dt.minute - 570).to_numpy()
        self.dates, blocks = [], []
        s = pd.DataFrame(dict(day=day.to_numpy(), m=m, i=np.arange(len(m)), v=df.v.to_numpy() if "v" in df else 0.0))
        s = s[(s.m >= 0) & (s.m < NB) & (ny.dt.weekday < 5).to_numpy()]
        for d, g in s.groupby("day", sort=True):
            gm = g.m.to_numpy()
            if gm[0] > 2 or gm[-1] < NB - 5 or len(g) < 180:  # not a full session (holiday, half day, hole in the data)
                continue
            if "v" in df and g.v[g.m >= 215].median() < 0.1 * g.v[g.m < 200].median():
                continue                                     # half day: the fund only trades after hours from 13:00
            a = np.full((NB, 4), np.nan)
            a[gm] = np.c_[self.o[g.i], self.h[g.i], self.l[g.i], self.c[g.i]]
            a[:gm[0]] = a[gm[0], 0]
            miss = np.isnan(a[:, 3])
            last_ok = np.maximum.accumulate(np.where(miss, 0, np.arange(NB)))
            a[miss] = a[last_ok[miss], 3][:, None]           # a minute without a price change
            self.dates.append(d)
            blocks.append(a)
        self.bars = b = np.stack(blocks)
        self.n = n = len(b)
        dd = np.array(self.dates, dtype="datetime64[D]")
        gap_days = np.busday_count(dd[:-1], dd[1:])
        self.prev_ok = np.r_[False, gap_days == 1]
        self.next_ok = np.r_[gap_days == 1, False]
        self.fri = pd.DatetimeIndex(dd).weekday == 4
        self.open_t = pd.DatetimeIndex([f"{d} 09:30" for d in self.dates]).tz_localize(NY).tz_convert("UTC").tz_localize(None) \
            .to_numpy().astype("datetime64[m]").astype(np.int64)
        self.cut_t = (dd.astype("datetime64[m]").astype(np.int64)) + 19 * 60     # Friday 19:00 UTC, the weekend rule
        rng = b[:, :, 1].max(1) - b[:, :, 2].min(1)
        cl = b[:, NB - 1, 3]
        self.atr = pd.Series(rng).rolling(ATR_N).mean().shift().to_numpy()
        self.above = np.where(cl > 0, pd.Series(cl).shift() > pd.Series(cl).rolling(SMA_N).mean().shift(), False)
        self.gap = np.r_[np.nan, b[1:, 0, 0] - cl[:-1]]
        self.pc = np.r_[np.nan, cl[:-1]]
        self.exits = [self._exit(k) for k in range(n)]
        self.cache = {}

    def _exit(self, k):
        """(index of the exit bar, exit session) or None if the prices end first."""
        for j in range(HOLD + 1):
            d = k + j
            if d >= self.n:
                return None
            if self.fri[d]:
                return np.searchsorted(self.t, self.cut_t[d], "left") - 1, d
            if j == HOLD or not self.next_ok[d]:
                return np.searchsorted(self.t, self.open_t[d] + CLOSE, "right") - 1, d
        return None

    def result(self, k, side, stop_atr, cost=1.0, fee=0.0):
        """(R after costs, reason) for a trade entered at 9:45 on session k."""
        key = (k, side, stop_atr, cost, fee)
        if key in self.cache:
            return self.cache[key]
        px0 = self.bars[k, ENTRY, 0]
        slip = SLIP * cost * px0
        entry, risk = px0 + side * slip, stop_atr * self.atr[k]
        stop = entry - side * risk
        i0 = np.searchsorted(self.t, self.open_t[k] + ENTRY, "left")
        i1, d1 = self.exits[k]
        worst = self.l[i0:i1 + 1] if side == 1 else self.h[i0:i1 + 1]
        hit = np.flatnonzero(side * (worst - stop) <= 0)
        if len(hit):
            j, o = hit[0], self.o[i0 + hit[0]]
            gapped = j > 0 and side * (o - stop) <= 0
            px, why = (o, "gap") if gapped else (stop, "stop")
        else:
            px, why = self.c[i1], "time"
        px -= side * slip
        r = (side * (px - entry) - SPREAD * cost * px0 - fee * (d1 - k) * px0) / risk
        self.cache[key] = r, why
        return r, why


# ---------- rules ----------
def signals(P: Prices, v):
    """[(session, side)] before the one-trade-at-a-time rule."""
    out = []
    for k in range(SMA_N, P.n):
        g = P.gap[k]
        if not P.prev_ok[k] or P.exits[k] is None or abs(g) < v["gap"] * P.atr[k]:
            continue
        side = -1 if g > 0 else 1
        first, now = P.bars[k, :ENTRY], P.bars[k, ENTRY, 0]
        if (first[:, 2].min() <= P.pc[k]) if side == -1 else (first[:, 1].max() >= P.pc[k]):
            continue                                         # the gap has already closed
        if side * (P.pc[k] - now) <= 0:
            continue
        if (v["side"] == "long" and side == -1) or (v["side"] == "trend" and (side == 1) != P.above[k]):
            continue
        out.append((k, side))
    return out


def run(P, v, **kw):
    out, free = [], 0
    for k, side in signals(P, v):
        if k >= free:
            r, why = P.result(k, side, v["stop"], **kw)
            out.append((k, side, r, why))
            free = P.exits[k][1] + 1
    return out


def pf_of(r):
    loss = -r[r <= 0].sum()
    return r[r > 0].sum() / loss if loss > 0 else 99.0


def random_direction(P, v, trades, rng):
    r = np.array([[P.result(k, s, v["stop"])[0] for s in (1, -1)] for k, *_ in trades])
    pick = rng.integers(0, 2, (RUNS, len(trades)))
    return np.array([pf_of(r[np.arange(len(r)), p]) for p in pick])


def random_days(P, v, trades, rng):
    """Same number of trades on random days, never two at once, same stop and hold, same mix of sides."""
    days = np.array([k for k in range(SMA_N, P.n) if P.exits[k] is not None])
    long_r = {k: P.result(k, 1, v["stop"])[0] for k in days}
    short_r = {k: P.result(k, -1, v["stop"])[0] for k in days}
    share = np.mean([t[1] == 1 for t in trades])
    out = []
    for _ in range(RUNS):
        busy, rs = np.zeros(P.n + 1, bool), []
        for k in rng.permutation(days):
            end = P.exits[k][1] + 1
            if busy[k:end].any():
                continue
            busy[k:end] = True
            up = P.above[k] if v["side"] == "trend" else rng.random() < share
            rs.append(long_r[k] if up else short_r[k])
            if len(rs) == len(trades):
                break
        out.append(pf_of(np.array(rs)))
    return np.array(out)


def vid(v):
    return f"{v['side']}_s{v['stop']:g}_g{v['gap']:g}"


def label(v):
    return f"{SIDE_TEXT[v['side']]}, stop {v['stop']:g} ATR, gap {v['gap']:g} ATR"


def study(P, v):
    tr = run(P, v)
    st = compute_stats([t[2] for t in tr])
    ys = sorted({P.dates[t[0]][:4] for t in tr})
    years = {y: compute_stats([t[2] for t in tr if P.dates[t[0]][:4] == y]) for y in ys}
    rd = random_direction(P, v, tr, np.random.default_rng(1))
    ry = random_days(P, v, tr, np.random.default_rng(2))
    pf = lambda **kw: round(compute_stats([t[2] for t in run(P, v, **kw)])["pf"], 4)  # noqa: E731
    sides = {n: compute_stats([t[2] for t in tr if t[1] == s]) for n, s in (("long", 1), ("short", -1))}
    return dict(v=v, trades=tr, stats=st, years=years,
                beats_direction=float((rd < st["pf"]).mean() * 100), beats_days=float((ry < st["pf"]).mean() * 100),
                med_direction=float(np.median(rd)), med_days=float(np.median(ry)),
                always_long=sum(P.result(k, 1, v["stop"])[0] for k, *_ in tr),
                pf_fee=pf(fee=FEE), pf_2x=pf(cost=2.0), pf_no_costs=pf(cost=0.0), sides=sides,
                per_year=len(tr) / ((np.datetime64(P.dates[-1]) - np.datetime64(P.dates[SMA_N])).astype(int) / 365.25),
                exits={w: sum(t[3] == w for t in tr) for w in ("time", "stop", "gap")})


def show(s):
    x, L, S = s["stats"], s["sides"]["long"], s["sides"]["short"]
    print(f"{label(s['v']):58s} n={x['n']:3d} PF={x['pf']:.2f} R={x['tot_r']:+6.1f} DD={x['dd_r']:4.1f} dir {s['beats_direction']:5.1f}% "
          f"days {s['beats_days']:5.1f}% long-all {s['always_long']:+6.1f} fee {s['pf_fee']:.2f} 2x {s['pf_2x']:.2f} 0x {s['pf_no_costs']:.2f} "
          f"| buys {L['n']} PF {L['pf']:.2f}, sells {S['n']} PF {S['pf']:.2f}")


def gate(d):
    P = Prices(d / "spy.csv.gz", "2023-12-14", "2025-12-31")
    old = json.loads((ROOT / "results/runs/2026-12-15_US500_MultiDayHolds_v1.json").read_text())
    ref = {t[0]: t for v in old["variations"] if v["id"] == "gapfade_h5_wide" for t in v["trades"]}
    global SMA_N
    keep, SMA_N = SMA_N, ATR_N                               # v1 started after 20 sessions
    new = {P.dates[t[0]]: t for t in run(P, ORIGINAL, fee=FEE)}
    SMA_N = keep
    both = sorted(set(ref) & set(new))
    a, b = np.array([ref[k][3] for k in both]), np.array([new[k][2] for k in both])
    print(f"v1 on Exness: {len(ref)} trades {compute_stats([t[3] for t in ref.values()])}")
    print(f"SPY rebuild:  {len(new)} trades {compute_stats([t[2] for t in new.values()])}")
    print(f"same day {len(both)}, same side {sum(ref[k][1] == new[k][1] for k in both)}, R correlation {np.corrcoef(a, b)[0, 1]:.3f}, "
          f"median difference {np.median(np.abs(a - b)):.3f}R")
    print("only v1:", sorted(set(ref) - set(new)), "\nonly SPY:", sorted(set(new) - set(ref)))


def refine(d):
    P = Prices(d / "oanda.csv.gz", "2005-01-01", "2015-12-31")
    print(f"refining: trades from {P.dates[SMA_N]} to {P.dates[-1]}, {P.n - SMA_N} sessions")
    S = [study(P, dict(zip(GRID, c))) for c in itertools.product(*GRID.values())]
    by = {vid(s["v"]): s for s in S}
    out = []
    for s in S:
        near = [o["stats"]["pf"] for o in S if sum(o["v"][k] != s["v"][k] for k in GRID) == 1]
        s["middle"] = float(np.median([s["stats"]["pf"], *near]))
        s["checks"] = {"pf_1.0": s["stats"]["pf"] > 1, "random_direction_80": s["beats_direction"] >= 80,
                       "random_days_80": s["beats_days"] >= 80, "neighbours": np.mean(np.array(near) > 1) >= 0.5,
                       "trades_21y": s["per_year"] >= 21}
        s["ok"] = all(s["checks"].values())
        show(s)
        print(f"{'':10s}middle PF {s['middle']:.2f}, {s['per_year']:.0f} a year, misses: "
              f"{', '.join(k for k, x in s['checks'].items() if not x) or 'none: QUALIFIES'}")
        out.append(make_variation(
            vid(s["v"]), label(s["v"]), s["v"], [[P.dates[k], sd, ENTRY, r, w] for k, sd, r, w in s["trades"]],
            {k: bool(x) for k, x in s["checks"].items()}, False,   # step 1 only picks; passing is step 2
            baseline=dict(kind="random direction", runs=RUNS, pf_median=round(s["med_direction"], 4), beats_pct=round(s["beats_direction"], 2)),
            extra=dict(random_days_beats_pct=round(s["beats_days"], 2), random_days_pf_median=round(s["med_days"], 4),
                       always_long_tot_r=round(s["always_long"], 2), pf_overnight_fee=s["pf_fee"], pf_cost_2x=s["pf_2x"],
                       pf_no_costs=s["pf_no_costs"], middle_pf=round(s["middle"], 4), exits=s["exits"])))
    ok = [s for s in S if s["ok"]]
    pick = vid(max(ok, key=lambda s: s["middle"])["v"]) if ok else None
    print("qualify:", len(ok), "PICK:", pick)
    return P, out, by, pick


def save(P, variations, pick, summary, nxt):
    write_results(dict(
        test_id=TEST_ID, run_date="2026-12-23", kind="backtest", market="US500", symbol="SPX500 (Oanda)",
        strategy="Gap fade held for days, refined", strategy_id="GAPFADE5D", version="v2", period="in_sample",
        data={"file": "Oanda SPX500 1-minute, github.com/FutureSharks/financial-data", "from": P.dates[SMA_N], "to": P.dates[-1],
              "days": P.n - SMA_N},
        costs=dict(spread_pct=SPREAD * 100, slippage_pct_per_side=SLIP * 100, swap="none (swap-free account); 0.02% a night shown second"),
        script="backtests/us500_gap_fade_v2.py",
        pass_bar=dict(text=["Step 1, to be picked for the unseen check: profit factor above 1.0 after costs",
                            "Better than 80% of random directions", "Better than 80% of random days",
                            "Half or more of the neighbouring versions also make money", "21 or more trades a year",
                            "Step 2, once, on 2016 to 2023: the strict bar"],
                      checks={"pf_1.0": "PF > 1.0", "random_direction_80": "Beats 80% random direction",
                              "random_days_80": "Beats 80% random days", "neighbours": "Half of neighbours profitable",
                              "trades_21y": "21+ trades a year"}),
        fixed_settings=dict(entry="9:45 New York", hold_sessions=HOLD, tries_before=412), grid=GRID,
        verdict="fail", summary=summary, next=nxt, variations=variations))


def check(d, version):
    P = Prices(d / "spy.csv.gz", "2016-01-01", "2023-12-13")
    allv = [dict(zip(GRID, c)) for c in itertools.product(*GRID.values())]
    v = next(x for x in allv if vid(x) == version)
    print(f"unseen check: trades from {P.dates[SMA_N]} to {P.dates[-1]}")
    s = study(P, v)
    x = s["stats"]
    months = {y: len({q[:7] for q in P.dates[SMA_N:] if q[:4] == y}) for y in s["years"]}
    yrs = {y: q["tot_r"] for y, q in s["years"].items() if months[y] >= 6}
    need, good = math.ceil(0.75 * len(yrs)), sum(r > 0 for r in yrs.values())
    c = {"PF 1.2+": x["pf"] >= 1.2, "150+ trades": x["n"] >= 150, "worst drop 15R or less": x["dd_r"] <= 15,
         "beats 95% random direction": s["beats_direction"] >= 95, "beats 95% random days": s["beats_days"] >= 95,
         f"{need} of {len(yrs)} years profitable ({good})": good >= need}
    if v["side"] != "long":
        c["better than always long"] = x["tot_r"] > s["always_long"]
    show(s)
    print({y: q["tot_r"] for y, q in s["years"].items()}, s["exits"])
    for k, q in c.items():
        print("PASS" if q else "FAIL", k)
    o = study(P, ORIGINAL)
    print("for information, the original:")
    show(o)
    out = dict(test_id=TEST_ID + "_unseen", version=version, **{"from": P.dates[SMA_N], "to": P.dates[-1]}, passed=all(c.values()),
               checks={k: bool(q) for k, q in c.items()})
    for n, z in (("picked", s), ("original_for_information", o)):
        out[n] = {k: z[k] for k in ("stats", "years", "beats_direction", "beats_days", "med_direction", "med_days", "always_long",
                                    "pf_fee", "pf_2x", "pf_no_costs", "sides", "exits")}
    out["trades"] = [[P.dates[k], sd, round(r, 4), w] for k, sd, r, w in s["trades"]]
    p = ROOT / "results" / f"{TEST_ID}_unseen.json"
    assert not p.exists(), "the unseen check runs once"
    p.write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    mode, folder = sys.argv[1], Path(sys.argv[2])
    if mode == "--fetch":
        fetch(folder)
    elif mode == "--gate":
        gate(folder)
    elif mode == "--refine":
        P, var, _, pick = refine(folder)
        opt = {k: sys.argv[sys.argv.index(k) + 1] for k in ("--summary", "--next") if k in sys.argv}
        if opt:
            save(P, var, pick, opt["--summary"], opt["--next"])
    elif mode == "--check":
        check(folder, sys.argv[3])
