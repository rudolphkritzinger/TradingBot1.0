"""One exam each on unseen prices for six ideas graded Potential. Plan: results/plans/2026-12-26_Retest_potential_plan.md

Plain English: the rules are frozen as they were when the idea earned its grade. Here they meet older years or other countries that never scored them. No tuning, one look.

Usage:  python backtests/retest_potential.py --test      the programs on made-up prices and on years already seen (R1 must repeat its old result)
        python backtests/retest_potential.py --exam      the six exams, once
Prices: --futures <pysystemtrade>/data/futures (commit bbf5cf8), --minutes the project files us500-minute, --h4 the unpacked transfer-h4 file. 2026 is in none of them after the cuts here.
"""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

import niche_ideas_v1 as N
import us500_gap_fade_v2 as GF
import us500_orb_backtest as ORB
from pattern_lib import RESULTS, beats, pf

OUT = RESULTS / "2026-12-26_Retest_potential.json"
RUNS, SHUFFLES = 2000, 5000
BONDS = "GILT BUND OAT BTP JGB CAD10 CH10".split()
PAIRS = [("FTSE100", "GILT"), ("DAX", "BUND"), ("TOPIX", "JGB"), ("CAC", "OAT"), ("SMI", "CH10")]
SHARES = "FTSE100 DAX CAC IBEX AEX SMI OMX TOPIX HANG KOSPI".split()
US_END, END = "1997-09-30", "2024-03-28"
MONTH_COST, GOLD_COST, SWITCH = .0002, .0003, .0005      # per side; both ways; per change of the whole position


# ---------- judging ----------
def drop(r):
    c = np.cumsum(r)
    return float((np.maximum.accumulate(np.maximum(c, 0)) - c).max())


def judge(dates, r, r2, beat, late=None):
    """All lines of the bar for a list of trades in R."""
    r, r2, y = np.asarray(r, float), np.asarray(r2, float), pd.to_datetime(pd.Series(dates)).dt.year.to_numpy()
    ys = np.unique(y)
    by = {int(k): r[y == k] for k in ys}
    good = 100 * np.mean([v.sum() > 0 for v in by.values()])
    last = np.concatenate([by[int(k)] for k in ys[-max(1, round(len(ys) / 3)):]])
    rng = np.random.default_rng(3)
    boot = []
    for _ in range(SHUFFLES):
        q = np.concatenate([by[int(k)] for k in rng.choice(ys, len(ys))])
        boot.append((q.mean(), pf(q)))
    lo, hi = np.percentile(np.array(boot), [5, 95], axis=0)
    s = dict(trades=len(r), first=str(min(dates))[:10], last=str(max(dates))[:10], pf=pf(r), total=float(r.sum()), average=float(r.mean()), average_range=[float(lo[0]), float(hi[0])], pf_range=[float(lo[1]), float(hi[1])],
             good_years=float(good), years={k: round(float(v.sum()), 2) for k, v in by.items()}, drop=drop(r), beats=beat, pf_double=pf(r2), pf_without_best_five=pf(np.sort(r)[:-5]), total_without_best_five=float(np.sort(r)[:-5].sum()), pf_later=pf(last), later_from=int(ys[-max(1, round(len(ys) / 3))]))
    lines = {"profit factor 1.2": s["pf"] >= 1.2, "150 trades": len(r) >= 150, "75% good years": good >= 75, "worst drop 15R": s["drop"] <= 15, "beats 95% random": beat >= 95, "double costs": s["pf_double"] > 1, "later part 1.1": s["pf_later"] >= 1.1}
    if late is not None:
        s["pf_one_day_late"] = pf(late)
        lines["one day late"] = s["pf_one_day_late"] > 1
    return dict(s, lines=lines, passed=all(lines.values()))


# ---------- prices ----------
def future(folder, sym):
    """Closing price and daily change of one future: change of the joined series over the price of the contract held."""
    px = {}
    for kind, col in (("adjusted_prices_csv", "price"), ("multiple_prices_csv", "PRICE")):
        d = pd.read_csv(folder / kind / f"{sym}.csv", parse_dates=["DATETIME"]).dropna(subset=[col])
        d = d[d.DATETIME.dt.dayofweek < 5]
        px[col] = d.groupby(d.DATETIME.dt.normalize())[col].last()
    d = pd.DataFrame(px).dropna()
    d = d[:END]
    r = d.price.diff() / d.PRICE.shift()
    return d.price, r.where(r.abs() < .25)


# ---------- R1 ----------
def orb_days(path, first, last, name):
    p = GF.Prices(path, first, last)
    scale = 5500 / p.bars[:, :1, :1]                      # fixed points of cost become a fixed share of price
    return [f"{d}" for d in p.dates], pd.DatetimeIndex(p.dates).weekday.to_numpy(), np.round(p.bars * scale * 100).astype(np.int64)


def orb(sets, seeds=ORB.SEEDS):
    p = dict(ORB.PLAN, box=30, target=0.0, stop_frac=1.0)
    dates, r, r2, rand = [], [], [], [[] for _ in range(seeds)]
    for ds, wd, bars in sets:
        t, arr = ORB.run(ds, wd, bars, p, len(ds))
        t2, _ = ORB.run(ds, wd, bars, dict(p, cost_mult=2.0), len(ds))
        dates += [ds[x[0]] for x in t]
        r += [x[3] for x in t]
        r2 += [x[3] for x in t2]
        for s in range(seeds):
            H, L, size = arr
            for x in t:
                d = x[0]
                q = ORB.trade_day(bars[d], p, H[d], L[d], size[d], rand=(1 if ORB.rnd(s, d, 0) < .5 else -1, 30 + int(ORB.rnd(s, d, 1) * 90)))
                if q:
                    rand[s].append(q[2])
    return judge(dates, r, r2, float(100 * np.mean([pf(q) < pf(r) for q in rand])))


# ---------- R2 and R3 ----------
def hold(r, i, n, cost):
    """Own from the close of day i for n days, with a stop at 4 average days that is checked at the close. In R."""
    stop = 4 * np.abs(r[i - 19:i + 1]).mean()
    path = np.cumprod(1 + r[i + 1:i + n + 1]) - 1
    if not np.isfinite(stop) or stop <= 0 or not np.isfinite(path).all() or len(path) < n:
        return np.nan
    hit = np.flatnonzero(path <= -stop)
    return ((path[hit[0]] if len(hit) else path[-1]) - 2 * cost) / stop


def shifted(x, m, ends, n, smallest):
    """The whole laggard rule on made-up months that end 5 to 15 trading days after the real ones. Other days inside the same month would be unfair: a month is only
    picked when its gap has grown large, so the laggard must have kept falling before (found on noise, 26 December 2026; the first test of this idea had that flaw)."""
    out = {}
    for s in range(5, 16):
        e = ends + s
        for a, b in zip(e[:-1], e[1:]):
            i = b - n
            if a < 20 or b >= len(x):
                continue
            g = np.prod(1 + x[a + 1:i + 1], axis=0)
            if abs(g[0] - g[1]) >= smallest:
                v = hold(x[:, 1 if g[0] > g[1] else 0], i, n, MONTH_COST)
                if np.isfinite(v):
                    out.setdefault(m[b], []).append(v)
    return out


def month_end(sets, n, smallest=None):
    """sets: name -> daily changes (one column), or with `smallest` two columns, shares and bonds. One result per calendar month: the average over the countries."""
    real, dear, late, other, by = {}, {}, {}, {}, {}
    for name, d in sets.items():
        d = d.dropna()
        x, m = d.to_numpy(), d.index.to_period("M")
        ends = np.flatnonzero(np.r_[m[1:] != m[:-1], False])
        moved = shifted(x, m, ends, n, smallest) if smallest is not None else {}
        for a, b in zip(ends[:-1], ends[1:]):
            i = b - n
            if a < 20 or i <= a:
                continue

            def one(k, cost=MONTH_COST, side=None):
                """The trade from the close of day k. The laggard is known at that close, or at the real one's close when it is traded a day late."""
                if smallest is None:
                    return hold(x[:, 0], k, n, cost)
                g = np.prod(1 + x[a + 1:(side if side is not None else k) + 1], axis=0) - 1
                g = g[0] - g[1]
                return np.nan if abs(g) < smallest else hold(x[:, 1 if g > 0 else 0], k, n, cost)
            v = one(i)
            if np.isnan(v):
                continue
            key = m[b]
            real.setdefault(key, []).append(v)
            by.setdefault(name, []).append(v)
            dear.setdefault(key, []).append(one(i, 2 * MONTH_COST))
            if i + 1 + n < len(x):
                late.setdefault(key, []).append(one(i + 1, side=i))
            if smallest is None:
                o = [q for q in (one(k) for k in range(a + 1, i - n + 1)) if np.isfinite(q)]
            else:
                o = moved.get(key, [])
            other.setdefault(key, []).append(o or [np.nan])
    rng, keys = np.random.default_rng(1), sorted(real)
    rand = np.nanmean([np.nanmean([rng.choice(o, RUNS) for o in other[k]], axis=0) for k in keys], axis=0)
    mean = lambda q: [float(np.nanmean(q[k])) for k in keys if k in q]  # noqa: E731
    out = judge([k.to_timestamp() for k in keys], mean(real), mean(dear), beats(np.mean(mean(real)), rand), mean(late))
    out["countries"] = {k: dict(trades=len(v), pf=pf(v), average=float(np.mean(v))) for k, v in by.items()}
    new = [k for k in keys if k.year >= 2015]
    if new:
        out["pf_2015_on"] = pf([np.nanmean(real[k]) for k in new])
    return out


# ---------- R4 ----------
def weekend(r):
    r = r.dropna()
    wd, x = r.index.dayofweek.to_numpy(), r.to_numpy()
    size = pd.Series(np.abs(x)).rolling(20).mean().shift().to_numpy() * 1.5      # about one average day's range
    ok = np.isfinite(size) & (size > 0)
    ok[1:] &= np.diff(r.index).astype("timedelta64[D]").astype(int) == 1         # yesterday's close was really yesterday's
    f = ok & (wd == 4)
    week = (r.index.to_series().dt.to_period("W")).to_numpy()
    others = pd.Series(((x - GOLD_COST) / size)[ok & (wd > 0) & (wd < 4)], week[ok & (wd > 0) & (wd < 4)]).groupby(level=0).apply(list)
    q = (x - GOLD_COST) / size
    rng = np.random.default_rng(1)
    rand = np.mean([rng.choice(others.get(w, [v]), RUNS) for w, v in zip(week[f], q[f])], axis=0)
    out = judge(list(r.index[f]), q[f], ((x - 2 * GOLD_COST) / size)[f], beats(q[f].mean(), rand))
    out["average_move_pct"] = {k: round(float(100 * x[ok & (wd == n)].mean()), 3) for n, k in enumerate(["Mon", "Tue", "Wed", "Thu", "Fri"]) if (ok & (wd == n)).any()}
    return out


# ---------- R5 ----------
def daily(path, last):
    z = np.load(path)
    d = pd.DataFrame({k.lower(): z[k] for k in "OHLC"}, index=pd.to_datetime(z["T"].astype("int64"), unit="m"))
    g = d.groupby(d.index.normalize())
    q = pd.DataFrame(dict(open=g.o.first(), high=g.h.max(), low=g.l.min(), close=g.c.last(), n=g.size()))
    q = q[(q.index.dayofweek < 5) & (q.n >= 3)]
    q = q[:last]
    q.insert(0, "d", q.index)
    q["wd"] = q.index.dayofweek
    return q.reset_index(drop=True)


def quiet(mk):
    v = next(v for v in N.test_nr(mk, N.Period()) if v["id"] == "nr7_any_1d")["trades"]
    r, cost, flip = (np.array([t[k] for t in v]) for k in ("r", "c_r", "r_flip"))
    fee = np.array([t["s_r"] for t in v])
    r, flip = r + fee, flip + fee                          # no overnight fee
    rng = np.random.default_rng(1)
    rand = np.where(rng.random((RUNS, len(r))) < .5, r, flip).mean(axis=1)
    out = judge([t["date"] for t in v], r, r - cost, beats(r.mean(), rand))
    out["markets"] = {m: dict(trades=int(sum(t["mkt"] == m for t in v)), pf=pf(r[[t["mkt"] == m for t in v]])) for m in mk}
    return out


# ---------- R6 ----------
def grow(x, target=.20):
    """Growth a year at the size with a 20% worst drop."""
    lo, hi = 0.0, 50.0
    f = lambda k: float((1 - np.cumprod(np.maximum(1 + k * x, 1e-9)) / np.maximum.accumulate(np.r_[1, np.cumprod(np.maximum(1 + k * x, 1e-9))])[1:]).max())  # noqa: E731
    for _ in range(50):
        k = (lo + hi) / 2
        lo, hi = (k, hi) if f(k) < target else (lo, k)
    return 100 * (np.prod(np.maximum(1 + lo * x, 1e-9)) ** (261 / len(x)) - 1)


def average_rule(prices, changes):
    pay = lambda x: float(np.mean(x) / np.std(x) * 261 ** .5)  # noqa: E731
    on, rows = {}, {}
    for k, p in prices.items():
        on[k] = (p > p.rolling(200).mean()).astype(float).where(p.rolling(200).mean().notna()).shift(2)      # today's change belongs to the decision of two closes ago
    R = pd.DataFrame(changes).sort_index()
    W = pd.DataFrame(on).reindex(R.index)
    live = W.notna() & R.notna()
    days = R.index[live.any(axis=1)]
    R, W, live = R.loc[days].fillna(0).where(live.loc[days], 0), W.loc[days].fillna(0), live.loc[days]

    def mix(w, times=1):
        return ((R * w - w.diff().abs().fillna(0) * SWITCH * times).sum(axis=1) / live.sum(axis=1)).to_numpy()
    rule, dear, own = mix(W), mix(W, 2), mix(live.astype(float), 0)
    for k in R:
        j = live[k]
        rows[k] = dict(first=str(R.index[j][0].date()), rule=grow((R[k] * W[k] - W[k].diff().abs().fillna(0) * SWITCH)[j].to_numpy()), hold=grow(R[k][j].to_numpy()))
    rng, luck = np.random.default_rng(1), []
    for s in rng.integers(261, len(R) - 261, 1000):
        luck.append(pay(mix(pd.DataFrame(np.roll(W.to_numpy(), s, axis=0), R.index, R.columns).where(live, 0))))
    h = len(R) // 2
    s = dict(first=str(days[0].date()), last=str(days[-1].date()), rule=grow(rule), hold=grow(own), double=grow(dear), pay=pay(rule), pay_hold=pay(own), beats=beats(pay(rule), luck), halves=[[grow(rule[:h]), grow(own[:h])], [grow(rule[h:]), grow(own[h:])]], split=str(days[h].date()),
             countries=rows, ahead=int(sum(v["rule"] > v["hold"] for v in rows.values())), changes_a_year=float(W.diff().abs().sum().sum() / live.sum().sum() * 261))
    lines = {"1.1 times holding": s["rule"] >= 1.1 * s["hold"] and s["rule"] > 0, "two thirds of the countries": s["ahead"] >= 2 / 3 * len(rows), "beats 95% random": s["beats"] >= 95, "both halves": all(a > b for a, b in s["halves"]), "double costs": s["double"] > s["hold"]}
    return dict(s, lines=lines, passed=all(lines.values()))


def show(name, s):
    if "pf" in s:
        print(f"\n{name}: {'PASS' if s['passed'] else 'MISS'}  {s['first']} to {s['last']}  n {s['trades']}  PF {s['pf']:.2f} [{s['pf_range'][0]:.2f} to {s['pf_range'][1]:.2f}]  avg {s['average']:+.3f}R [{s['average_range'][0]:+.3f} to {s['average_range'][1]:+.3f}]  total {s['total']:+.1f}R  drop {s['drop']:.1f}R  "
              f"good years {s['good_years']:.0f}%  beats {s['beats']:.1f}%  double {s['pf_double']:.2f}  from {s['later_from']} {s['pf_later']:.2f}  late {s.get('pf_one_day_late', 0):.2f}  without best five {s['pf_without_best_five']:.2f}")
    else:
        print(f"\n{name}: {'PASS' if s['passed'] else 'MISS'}", {k: (round(v, 2) if isinstance(v, float) else v) for k, v in s.items() if k not in ("lines", "countries")})
    print("   missed:", [k for k, v in s["lines"].items() if not v], {k: s[k] for k in ("countries", "markets", "average_move_pct", "pf_2015_on") if k in s})


def test(a):
    spy = orb([orb_days(a.minutes / "SPY_Alpaca_M1_2016-2025_adjusted.csv.gz", "2023-12-14", "2025-12-31", "SPY")], 50)
    show("R1 on years already seen (was 401 trades, PF 1.16, +23.4R on Exness prices)", spy)
    rng = np.random.default_rng(5)
    days = pd.bdate_range("1980-01-01", "2010-12-31")
    fake = pd.DataFrame(rng.normal(0, .004, (len(days), 2)), days)
    left = pd.Series(range(len(days)), days).groupby(days.to_period("M")).transform(lambda q: range(len(q) - 1, -1, -1))
    lift = fake.copy()
    lift[1] += np.where(left < 3, .002, 0)
    show("R2 on noise", month_end({"x": fake[[1]]}, 3))
    show("R2 with a planted gain", month_end({"x": lift[[1]]}, 3))
    show("R3 on noise", month_end({"x": fake * [2, 1]}, 5, .02))
    show("R4 on noise", weekend(fake[1]))
    show("R4 with a planted gain", weekend(fake[1] + np.where(days.dayofweek == 4, .002, 0)))
    show("R6 on noise", average_rule({k: (1 + fake[k]).cumprod() for k in fake}, dict(fake)))
    US = pd.concat([future(a.futures, m)[1] for m in ("SP500", "US20")], axis=1)["1997-10-01":"2015-12-31"]
    show("R2 on the US years already seen (was PF 2.08)", month_end({"US": US.iloc[:, [1]]}, 3))
    show("R3 on the US years already seen (was PF 1.87)", month_end({"US": US}, 5, .02))


def exam(a):
    assert not OUT.exists(), "the exam was already taken"
    F = lambda m: future(a.futures, m)[1]  # noqa: E731
    res = {}
    res["R1 opening range"] = orb([orb_days(a.minutes / "SPX500_Oanda_M1_2005-2015.csv.gz", "2005-01-01", "2015-12-31", "o"), orb_days(a.minutes / "SPY_Alpaca_M1_2016-2025_adjusted.csv.gz", "2016-01-01", "2023-12-13", "s")])
    res["R2 bonds at month end"] = month_end({**{m: F(m).to_frame() for m in BONDS}, "US": F("US20")[:US_END].to_frame()}, 3)
    res["R3 month-end laggard"] = month_end({**{s: pd.concat([F(s), F(b)], axis=1) for s, b in PAIRS}, "US": pd.concat([F("SP500"), F("US20")], axis=1)[:US_END]}, 5, .02)
    res["R4 gold into the weekend"] = weekend(F("GOLD")[:"2006-05-31"])
    cfd = dict(US500="SPX500USD", USTEC="NAS100USD", US30="US30USD", DE30="DE30EUR", XAU="XAUUSD")
    res["R5 after a quiet day"] = quiet({k: ("XAU" if k == "XAU" else "IDX", daily(a.h4 / f"{v}.npz", "2017-04-30")) for k, v in cfd.items()})
    p = {m: future(a.futures, m) for m in SHARES}
    res["R6 above the 200-day average"] = average_rule({m: v[0] for m, v in p.items()}, {m: v[1] for m, v in p.items()})
    OUT.write_text(json.dumps(res, indent=1, default=float) + "\n")
    for k, v in res.items():
        show(k, v)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--futures", type=Path, default=Path("/home/user/robcarver17/pysystemtrade/data/futures"))
    ap.add_argument("--minutes", type=Path, default=Path("/mnt/project-files/us500-minute"))
    ap.add_argument("--h4", type=Path, default=Path("/tmp/h4/cfd"))
    ap.add_argument("--test", action="store_true")
    ap.add_argument("--exam", action="store_true")
    a = ap.parse_args()
    if a.test:
        test(a)
    if a.exam:
        exam(a)
