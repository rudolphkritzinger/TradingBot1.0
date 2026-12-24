"""Gold ideas, round 1. Plan: results/plans/2026-12-24_Gold_round1_plan.md

Plain English: three old gold ideas get one round of changes on 2017-2025 prices, and the best version of each is then
checked once on 2006-2016 prices nobody here had used. Two new ideas are scored on both periods without any tuning.

Run:  pip install pandas pyarrow
      python backtests/gold_round1.py --oanda <folder with the monthly XAUUSD parquet files> --exness <XAUUSDmM1_2016-2026.csv>
Prices: huggingface.co/datasets/bunqi/OANDA_XAUUSD_Gold, folder 1 (1-minute bars), and Rudolph's Exness export.

Results are in R after costs. The main case has no overnight fee; the second case charges 0.02% a night.
2026 is cut off when the prices are loaded.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

import niche_ideas_v1 as N1
import niche_lib as L
from pattern_lib import RESULTS, Minutes, beats, line, pf, summary
from results_format import make_variation, write_results

COST, FEE, RUNS = 0.0003, 0.0002, 2000       # round trip; per night; random runs
DAY, HOUR = 1440, 60
PRACTICE, EXAM = ("2017-05-01", "2025-12-31"), ("2006-06-01", "2016-12-31")
LAST = L.to_min(L.HOLDOUT)


class Market:
    """Minutes plus the daily and 4-hour figures the rules need. Every figure is known before the trade it is used for."""

    def __init__(self, t, o, h, l, c, period):
        k = t < LAST
        t, o, h, l, c = (x[k] for x in (t, o, h, l, c))
        self.m = L.M1("XAU", t, o, h, l, c, np.zeros(len(t)))
        self.a, self.b = L.to_min(period[0]), L.to_min(period[1]) + DAY
        d = L.add_indicators(L.daily_from_m1(self.m, True))
        self.dmin = d.d.values.astype("datetime64[m]").astype(np.int64)
        self.up50, self.atr = (d.close > d.sma50).values, d.atr20.values
        self.warm = ~np.isnan(d.sma50.values)

    def day(self, minute):
        """Row of the last daily bar that was complete before this minute's UTC day."""
        i = int(np.searchsorted(self.dmin, minute // DAY * DAY, side="left")) - 1
        return i if i >= 0 and self.warm[i] else None

    def inside(self, minute):
        return self.a <= minute < self.b


def finish(mk, i0, i1, side, entry, risk, px, why):
    """One trade in R: after costs, at double costs, and with the overnight fee."""
    gross, c = side * (px - entry) / risk, COST * entry / risk
    fee = L.rollovers("XAU", mk.m.t[i0], mk.m.t[min(i1, len(mk.m.t) - 1)]) * FEE * entry / risk
    return dict(date=N1.dstr(mk.m.t[i0]), minute=int(mk.m.t[i0] % DAY), side=side, r=gross - c, r2=gross - 2 * c, rf=gross - c - fee, why=why)


def timed(mk, start, end, side, stop_dist):
    """Enter at the first price from `start`, leave at the stop or at `end`. None if the market has a hole there."""
    i, j = mk.m.idx(start), mk.m.idx(end)
    if j >= len(mk.m.t) or mk.m.t[i] - start > 30 or mk.m.t[j] - end > 30:
        return None
    e = mk.m.o[i]
    px, k, why = L.walk(mk.m, i, side, e, e - side * stop_dist, j)
    return finish(mk, i, k, side, e, stop_dist, px, why)


# ---------- G1 trend breakout on 4-hour bars ----------
def trend_market(mk):
    B = N1.h4_bars(mk.m)
    H, Lo, C = B["H"], B["L"], B["C"]
    pc = np.r_[C[0], C[:-1]]
    tr = np.maximum(H - Lo, np.maximum(abs(H - pc), abs(Lo - pc)))
    ts = pd.to_datetime(B["T"] * 60, unit="s")
    return dict(B=B, atr=pd.Series(tr).rolling(20).mean().shift(1).values, sma=pd.Series(C).rolling(200).mean().shift(1).values,
                wd=ts.weekday.values, hr=ts.hour.values, yr=ts.year.values)


def trend_trade(mk, q, j, side, fill, flat):
    """Same walk as N1.trend_sim (first stop 2 ATR, trail 4 ATR), without its cost model."""
    B, atr = q["B"], q["atr"]
    O, H, Lo, C, T = B["O"], B["H"], B["L"], B["C"], B["T"]
    risk = 2 * atr[j]
    stop, ext, cut, x = fill - side * risk, (H[j] if side > 0 else Lo[j]), (N1.friday_cut(T[j]) if flat else None), j
    while True:
        if x > j and side * (O[x] - stop) <= 0:
            px, why, end = O[x], "stop", T[x]
            break
        if side * ((Lo[x] if side > 0 else H[x]) - stop) <= 0:
            px, why, end = stop, "stop", T[x] + 120
            break
        if cut is not None and T[x] + 240 > cut:
            px, why, end = mk.m.o[min(mk.m.idx(cut), len(mk.m.o) - 1)], "weekend", cut
            break
        ext = max(ext, H[x]) if side > 0 else min(ext, Lo[x])
        stop = max(stop, ext - 4 * atr[x]) if side > 0 else min(stop, ext + 4 * atr[x])
        x += 1
        if x >= len(O):
            px, why, end, x = C[-1], "end", T[-1] + 239, len(O) - 1
            break
    d = finish(mk, B["i1"][j], mk.m.idx(end), side, fill, risk, px, why)
    return dict(d, date=N1.dstr(T[j]), minute=int(T[j] % DAY), bar=x)


def can_enter(q, flat):
    ok = ~np.isnan(q["atr"]) & ~np.isnan(q["sma"]) & (q["hr"] != 20)
    fri = (q["wd"] == 4) & (q["hr"] >= 16) | (q["wd"] >= 5)
    return ok & ~fri if flat else ok


def g1(mk, q, n, flat, long_only, cache):
    B = q["B"]
    O, H, Lo, C, T = B["O"], B["H"], B["L"], B["C"], B["T"]
    hh, ll = pd.Series(H).rolling(n).max().shift(1).values, pd.Series(Lo).rolling(n).min().shift(1).values
    ok = can_enter(q, flat) & (T >= mk.a) & (T < mk.b)
    tr, j = [], 220
    while j < len(O):
        up = ok[j] and H[j] > hh[j] and C[j - 1] > q["sma"][j]
        dn = ok[j] and Lo[j] < ll[j] and C[j - 1] < q["sma"][j] and not long_only
        if up == dn:
            j += 1
            continue
        side = 1 if up else -1
        fill = max(O[j], hh[j]) if up else min(O[j], ll[j])
        t = trend_trade(mk, q, j, side, fill, flat)
        t["flip"] = trend_trade(mk, q, j, -side, fill, flat)["r"]
        tr.append(t)
        j = t["bar"] + 1
    if flat not in cache:       # every 4-hour bar as a random entry, both directions, by year
        js = np.flatnonzero(ok)[::2]
        cache[flat] = pd.DataFrame([(q["yr"][j], s, trend_trade(mk, q, j, s, O[j], flat)["r"]) for j in js for s in (1, -1)], columns=["y", "s", "r"])
    return tr, cache[flat]


# ---------- G2 Asia hours ----------
def g2(mk, exit_h, k, rng):
    ents = N1.night_entries(mk.m)
    rngs = []
    for e in ents:
        i, j = mk.m.idx(e), mk.m.idx((e + HOUR) // DAY * DAY + 8 * HOUR)
        rngs.append(mk.m.h[i:j].max() - mk.m.l[i:j].min() if j > i else np.nan)
    avg = pd.Series(rngs).rolling(20, min_periods=15).mean().shift(1).values
    tr, pool = [], []
    for e, ar in zip(ents, avg):
        morning = (e + HOUR) // DAY * DAY
        # 23:00 entry: that day's bar is all but complete, so use the day before it to stay clear of looking ahead
        d = mk.day(e)
        if not mk.inside(morning) or np.isnan(ar) or d is None or not mk.up50[d]:
            continue
        t = timed(mk, e, morning + exit_h * HOUR, 1, k * ar)
        if t is None:
            continue
        tr.append(dict(t, date=N1.dstr(morning)))
        hold = morning + exit_h * HOUR - e
        for _ in range(3):
            for _try in range(10):
                s = morning + int(rng.integers(0, DAY))
                if not N1.in_rollover(s) and N1.friday_cut(s) >= s + hold:
                    r = timed(mk, s, s + hold, 1, k * ar)
                    if r:
                        pool.append((int(r["date"][:4]), 1, r["r"]))
                        break
    return tr, pd.DataFrame(pool, columns=["y", "s", "r"])


# ---------- G3 London breakout ----------
def g3(mk, target, with_trend):
    m, tr = mk.m, []
    for d0 in range(mk.a, min(mk.b, int(m.t[-1])), DAY):
        if L.min_to_ts(d0).weekday() > 4:
            continue
        a, b, e, x = (m.idx(d0 + h * HOUR) for h in (0, 7, 16, 19))
        if b - a < 200 or e <= b or x >= len(m.t):
            continue
        hi, lo = m.h[a:b].max(), m.l[a:b].min()
        if not 0.30 <= (hi - lo) / m.c[b - 1] * 100 <= 1.60:
            continue
        u, w = np.flatnonzero(m.h[b:e] >= hi), np.flatnonzero(m.l[b:e] <= lo)
        fu, fw = (u[0] if len(u) else 10 ** 9), (w[0] if len(w) else 10 ** 9)
        if fu == fw:
            continue
        side, i = (1 if fu < fw else -1), b + min(fu, fw)
        if with_trend:
            d = mk.day(d0)
            if d is None or mk.up50[d] != (side > 0):
                continue
        entry = max(m.o[i], hi) if side > 0 else min(m.o[i], lo)
        risk = min(abs(entry - (lo if side > 0 else hi)), 0.006 * entry)
        res = []
        for s in (side, -side):
            px, k, why = L.walk(m, i, s, entry, entry - s * risk, x, entry + s * target * risk if target else None, 1.5)
            res.append(finish(mk, i, k, s, entry, risk, px, why))
        tr.append(dict(res[0], flip=res[1]["r"]))
    return tr, None


# ---------- G4 into the weekend, G5 Western hours ----------
def g4(mk, above):
    tr, pool = [], []
    for d0 in range(mk.a, mk.b, DAY):
        wd, d = L.min_to_ts(d0).weekday(), mk.day(d0)
        if wd > 3 or d is None or (above and not mk.up50[d]):
            continue
        both = [timed(mk, d0 + 20 * HOUR, d0 + DAY + 19 * HOUR, s, mk.atr[d]) for s in (1, -1)]
        if both[0] is None:
            continue
        if wd == 3:
            tr.append(dict(both[0], flip=both[1]["r"]))
        else:
            pool.append((int(both[0]["date"][:4]), 1, both[0]["r"]))
    return tr, pd.DataFrame(pool, columns=["y", "s", "r"])


def g5(mk, start_h, rng):
    tr, pool, hold = [], [], (15 - start_h) * HOUR
    for d0 in range(mk.a, mk.b, DAY):
        ts, d = L.min_to_ts(d0), mk.day(d0)
        if ts.weekday() > 4 or d is None:
            continue
        off = int(ts.replace(hour=12).tz_localize("Europe/London").utcoffset().total_seconds() // 60)
        s = d0 + start_h * HOUR - off
        both = [timed(mk, s, s + hold, x, mk.atr[d] / 2) for x in (-1, 1)]
        if both[0] is None:
            continue
        tr.append(dict(both[0], flip=both[1]["r"]))
        for _ in range(2):
            z = d0 + int(rng.integers(0, 19 * HOUR - hold))
            if abs(z - s) >= hold / 2:
                r = timed(mk, z, z + hold, -1, mk.atr[d] / 2)
                if r:
                    pool.append((int(r["date"][:4]), -1, r["r"]))
    return tr, pd.DataFrame(pool, columns=["y", "s", "r"])


# ---------- judging ----------
def judge(tr, pool, two_way, seed):
    rng = np.random.default_rng(seed)
    r = np.array([t["r"] for t in tr])
    comp = {}
    if pool is not None:
        sides = pd.Series([(int(t["date"][:4]), t["side"]) for t in tr]).value_counts()
        got = {k: g.r.to_numpy() for k, g in pool.groupby(["y", "s"])}
        tot = np.sum([rng.choice(got[k], (RUNS, n)).sum(axis=1) for k, n in sides.items() if k in got], axis=0)
        comp["random entries"] = beats(r.mean(), tot / len(r))
    if two_way:
        f = np.array([t["flip"] for t in tr])
        comp["coin flip"] = beats(r.mean(), np.where(rng.random((RUNS, len(r))) < .5, r, f).mean(axis=1))
    s = summary([t["date"] for t in tr], r, [t["r2"] for t in tr], comp)
    s["pf_with_fee"] = round(pf([t["rf"] for t in tr]), 3)
    s["total_with_fee"] = round(float(sum(t["rf"] for t in tr)), 1)
    longs = [t["r"] for t in tr if t["side"] > 0]
    s["longs"], s["long_total"], s["short_total"] = len(longs), round(sum(longs), 1), round(float(r.sum() - sum(longs)), 1)
    if two_way and 0 < len(longs) < len(tr):
        s["always_long_total"] = round(sum(t["r"] if t["side"] > 0 else t["flip"] for t in tr), 1)
    good, n = (int(x) for x in s["years_profitable"].split(" of "))
    st = s["stats"]
    s["checks"] = dict(pf_12=st["pf"] >= 1.2, trades_150=st["n"] >= 150, drop_15=st["dd_r"] <= 15, random_95=min(comp.values()) >= 95,
                       years=good >= int(np.ceil(.75 * n)), beats_long=st["tot_r"] > s.get("always_long_total", -1e9))
    return s


CHECKS = dict(pf_12="PF 1.2 or more", trades_150="150+ trades", drop_15="Worst drop 15R or less", random_95="Beats 95% of random",
              years="Three quarters of the years profitable", beats_long="More than always buying (two-way rules)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--oanda", required=True, type=Path)
    ap.add_argument("--exness", required=True, type=Path)
    a = ap.parse_args()
    o = Minutes(a.oanda)
    x = L.load_m1("XAU", a.exness, "2017-04-27")
    k = o.t // 60 < L.to_min("2017-01-02")
    exam = Market(o.t[k] // 60, o.o[k], o.h[k], o.l[k], o.c[k], EXAM)
    prac = Market(x.t, x.o, x.h, x.l, x.c, PRACTICE)
    qs = {id(mk): (trend_market(mk), {}) for mk in (exam, prac)}

    def run(name, mk):
        rng, p = np.random.default_rng(11), name.split("_")
        if p[0] == "G1":
            q, cache = qs[id(mk)]
            return *g1(mk, q, int(p[1]), p[2] == "flat", p[3] == "long", cache), p[3] != "long"
        if p[0] == "G2":
            return *g2(mk, int(p[1]), int(p[2]), rng), False
        if p[0] == "G3":
            return *g3(mk, 3 if p[1] == "3R" else None, p[2] == "trend"), True
        if p[0] == "G4":
            return *g4(mk, p[1] == "above"), True
        return *g5(mk, int(p[1]), rng), True

    old = {"G1": ([f"G1_{n}_{w}_{s}" for n in (100, 55) for w in ("flat", "hold") for s in ("both", "long")], "Trend breakout, 4-hour bars", "TRENDH4", "v2"),
           "G2": ([f"G2_{h}_{s}" for h in (12, 8) for s in (1, 2)], "Asia hours", "GOLDASIA", "v2"),
           "G3": ([f"G3_{t}_{d}" for t in ("3R", "none") for d in ("any", "trend")], "London breakout", "GOLDLDN", "v2")}
    new = {"G4": (["G4_all", "G4_above"], "Gold into the weekend", "WEEKEND", "v1"),
           "G5": (["G5_8", "G5_13"], "Sell gold in Western hours", "WESTERN", "v1")}
    out = {}
    for g, (names, title, sid, ver) in {**old, **new}.items():
        print(f"\n== {g} {title}")
        prc, trades = {}, {}
        for v in names:
            tr, pool, two = run(v, prac)
            trades[v], prc[v] = tr, judge(tr, pool, two, 1)
            print(line(v + " 2017-25", prc[v]), " fee PF", prc[v]["pf_with_fee"], "| long", prc[v]["long_total"], "short", prc[v]["short_total"])
        if g in old:        # neighbours differ in exactly one choice
            near = lambda v: [w for w in names if sum(p != q for p, q in zip(v.split("_"), w.split("_"))) <= 1]
            mid = {v: float(np.median([prc[w]["stats"]["pf"] for w in near(v)])) for v in names}
            pick = max(names, key=lambda v: mid[v])
            print("pick:", pick, {v: round(z, 3) for v, z in mid.items()})
            check = list(dict.fromkeys([pick, names[0]]))
        else:
            mid, pick, check = None, names[0], names
        ex = {}
        for v in check:
            tr, pool, two = run(v, exam)
            ex[v] = judge(tr, pool, two, 2)
            ex[v]["trades"] = [[t["date"], t["side"], t["minute"], round(t["r"], 4), t["why"]] for t in tr]
            print(line(v + " 2006-16", ex[v]), " fee PF", ex[v]["pf_with_fee"], "| long", ex[v]["long_total"], "short", ex[v]["short_total"],
                  "always long", ex[v].get("always_long_total"), "| missed:", [c for c, z in ex[v]["checks"].items() if not z])
        score = ex[pick]["score"] if g in old else min(ex[pick]["score"], prc[pick]["score"])
        print("SCORE THAT COUNTS:", score)
        out[g] = dict(title=title, pick=pick, middle_pf=mid, score=score, practice_2017_2025=prc, exam_2006_2016=ex)
        variations = []
        for v in names:
            s = prc[v]
            hard = min(s["beats"], key=s["beats"].get)
            e = ex.get(v)
            variations.append(make_variation(v, v.replace("_", " "), dict(version=v), [[t["date"], t["side"], t["minute"], t["r"], t["why"]] for t in trades[v]],
                              s["checks"], False, dict(kind=hard, runs=RUNS, beats_pct=s["beats"][hard]),
                              dict(pf_cost_2x=s["pf_cost_2x"], pf_with_fee=s["pf_with_fee"], score=s["score"], beats=s["beats"],
                                   exam_pf=e and e["stats"]["pf"], exam_score=e and e["score"])))
        p, e = prc[pick]["stats"], ex[pick]["stats"]
        write_results(dict(
            test_id=f"2026-12-24_XAU_{sid}_{ver}", run_date="2026-12-24", kind="backtest", market="XAU", symbol="XAUUSDm", strategy=title,
            strategy_id=sid, version=ver, period="in_sample", data={"file": a.exness.name, "from": PRACTICE[0], "to": PRACTICE[1]},
            costs=dict(round_trip_pct=0.03, swap="none (second case 0.02% a night)"), script="backtests/gold_round1.py",
            pass_bar=dict(text=["Judged on 2006-2016 prices. " + "; ".join(CHECKS.values())], checks=CHECKS), fixed_settings={}, grid=dict(version=names),
            verdict="fail" if not all(ex[pick]["checks"].values()) else "pass",
            summary=f"{pick}: PF {p['pf']:.2f} on 2017-2025, PF {e['pf']:.2f} on the unseen 2006-2016. Score {score}.",
            next="See results/2026-12-24_Gold_round1.md", variations=variations))
    (RESULTS / "2026-12-24_Gold_round1_check.json").write_text(json.dumps(out, separators=(",", ":"), default=lambda z: z.item()))


if __name__ == "__main__":
    main()
