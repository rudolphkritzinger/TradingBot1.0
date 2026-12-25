"""Strategy search round 1: seven ideas that trade often. Plan: results/plans/2026-12-25_Search_Round1_plan.md

Plain English: runs 26 versions of seven ideas on the practice years (up to 2022), compares each with random versions, and locks at most three.
Then, as a separate command, checks the locked ones once on 2023 to 2025. 2026 is never downloaded.

Usage:  pip install numpy pandas numba pyarrow requests
        python backtests/search_data.py --out /tmp/s1 --part cfd        (then coins, then stocks)
        python backtests/search_round1.py --data /tmp/s1 --test         rules checked on made-up prices
        python backtests/search_round1.py --data /tmp/s1 --search       step 1, writes the locked versions
        python backtests/search_round1.py --data /tmp/s1 --check        step 2, once
        python backtests/search_round1.py --data /tmp/s1 --export       files for the dashboard

Results are in R after costs: 1R = the distance from entry to the hard stop.
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import json
import sys
from pathlib import Path

import numba as nb
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from results_format import compute_stats  # noqa: E402

RESULTS = Path(__file__).resolve().parents[1] / "results"
FOUND, CHECKED = RESULTS / "2026-12-25_Search_Round1_practice.json", RESULTS / "2026-12-25_Search_Round1_check.json"
RUNS, H, DAY = 300, 3600, 86400
ROUND, PLAN = 1, "results/plans/2026-12-25_Search_Round1_plan.md"          # round 2 (search_round2.py) reuses this engine with its own settings
TAG = SCRIPT = REPORT = None                                              # names for the dashboard file, if it is not a search round
sec = lambda s: int(pd.Timestamp(s).timestamp())  # noqa: E731
CUT, END = sec("2023-01-01"), sec("2026-01-01")

# market: (time zone, first hour of the exchange day, hour in which it closes, cost %)
INDEX = {"UK100GBP": ("Europe/London", 8, 16, .03), "US2000USD": ("America/New_York", 9, 16, .03), "JP225USD": ("Asia/Tokyo", 9, 15, .04),
         "HK33HKD": ("Asia/Hong_Kong", 9, 16, .04), "CHINAHHKD": ("Asia/Hong_Kong", 9, 16, .04), "CN50USD": ("Asia/Shanghai", 9, 15, .04),
         "SG30SGD": ("Asia/Singapore", 9, 17, .04), "AU200AUD": ("Australia/Sydney", 10, 16, .04),
         **{k: ("Europe/Berlin", 9, 17, .03) for k in ("FR40EUR", "EU50EUR", "CH20CHF", "NL25EUR", "ESPIXEUR")}}
RAW = {"XAGUSD": .10, "XPTUSD": .15, "XPDUSD": .35, "XCUUSD": .08, "NATGASUSD": .35, "CORNUSD": .20, "WHEATUSD": .20, "SOYBNUSD": .20, "SUGARUSD": .20}
LINKED = dict.fromkeys(("EURGBP", "EURCHF", "AUDNZD"), .025)
# pair: (+1 if the foreign currency is quoted first, its own time zone)
FX = {"EURUSD": (1, "Europe/Berlin"), "GBPUSD": (1, "Europe/London"), "USDCHF": (-1, "Europe/Zurich"), "AUDUSD": (1, "Australia/Sydney"),
      "NZDUSD": (1, "Pacific/Auckland"), "USDCAD": (-1, "America/Toronto")}
NAMES = {"A": "Buy an index that closes near its low", "B": "Currencies in their own working hours", "C": "The dollar around the London rate",
         "D": "Linked currencies snap back", "E": "Raw materials give back a huge day", "F": "Coins bounce after a crash", "G": "Big stocks bounce after a sharp fall"}
GRID = {"A": [(q, x) for q in (.1, .2) for x in ("1 day", "top half")], "B": [("own hours",), ("US hours",), ("both",)], "C": [("before",), ("after",), ("both",)],
        "D": [(k, x) for k in (1.5, 2.5) for x in ("average", "5 days")], "E": [(k, n) for k in (1.5, 2.5) for n in (1, 3)],
        "F": [(w, n) for w in (4, 24) for n in (12, 48)], "G": [(k, n) for k in (2, 3) for n in (3, 5)]}
START = {**dict.fromkeys("ABCDE", sec("2005-01-01")), "F": sec("2018-01-01"), "G": sec("2016-01-01")}
STOP = {"A": 2, "B": 1, "C": 1, "D": 2, "E": 1.5, "F": 2, "G": 2}
TWO_SIDED = "BCDE"


def load(folder, name):
    z = np.load(folder / f"{name}.npz")
    return {k: z[k] for k in "tohlc"}


def group(folder, name):
    out = []
    for f in sorted(folder.glob("*.npz")):
        if str(np.load(f)["meta"]) == name:
            out.append(f.stem)
    return out


def local(t, tz):
    x = pd.DatetimeIndex(pd.to_datetime(t, unit="s", utc=True)).tz_convert(tz)
    return x.hour.to_numpy(), (x.tz_localize(None).normalize().to_numpy().astype("datetime64[D]").astype(np.int64))


def daily_bar(t, tz, hour, late=3):
    """First bar at or after this local hour on each weekday (at most `late` hours after)."""
    h, d = local(t, tz)
    k = np.flatnonzero((h >= hour) & (h <= hour + late) & ((d + 3) % 7 < 5))
    k = k[k > 0]                                          # the first bar of a file has no bar before it
    return k[np.unique(d[k], return_index=True)[1]]


def ranges(m, dec):
    """ATR at each decision: average range of the last 20 decision-to-decision days, in % of price (as a fraction)."""
    hi, lo = np.maximum.reduceat(m["h"], dec), np.minimum.reduceat(m["l"], dec)
    r = pd.Series((hi - lo) / m["c"][dec])
    return r.rolling(20).mean().shift(1).to_numpy()


def decisions(idea, v, folder):
    """Per market: decision bars, ATR, wanted side (0 = no trade), strength, exit flags for longs and shorts, most decisions to hold, cost."""
    out = []
    if idea == "A":
        for name, (tz, h0, h1, cost) in INDEX.items():
            m = load(folder, name)
            dec = daily_bar(m["t"], tz, h1)
            hr, d = local(m["t"], tz)
            k = np.flatnonzero((hr >= h0) & (hr < h1))
            g = pd.DataFrame(dict(d=d[k], h=m["h"][k], l=m["l"][k], c=m["c"][k])).groupby("d").agg(h=("h", "max"), l=("l", "min"), c=("c", "last"), n=("c", "size"))
            g = g[g.n >= 3].reindex(d[dec])
            ibs = ((g.c - g.l) / (g.h - g.l)).to_numpy()
            side, top = np.where(ibs < v[0], 1, 0), ibs > .5
            out.append((name, m, dec, ranges(m, dec), side, np.nan_to_num(1 - ibs), top if v[1] == "top half" else np.zeros(len(dec), bool), None, 5 if v[1] == "top half" else 1, cost))
    if idea == "D":
        for name, cost in LINKED.items():
            m = load(folder, name)
            dec = daily_bar(m["t"], "Europe/London", 17)
            px = pd.Series(m["c"][dec - 1])
            avg, atr = px.rolling(20).mean(), ranges(m, dec)
            z = ((px - avg) / px).to_numpy() / atr
            back = v[1] == "average"
            no = np.zeros(len(dec), bool)
            out.append((name, m, dec, atr, np.where(z > v[0], -1, np.where(z < -v[0], 1, 0)), np.nan_to_num(abs(z)), z >= 0 if back else no, z <= 0 if back else no, 10 if back else 5, cost))
    if idea == "E":
        for name, cost in RAW.items():
            m = load(folder, name)
            dec = daily_bar(m["t"], "America/New_York", 14)
            atr = ranges(m, dec)
            z = pd.Series(m["c"][dec - 1]).pct_change().to_numpy() / atr
            out.append((name, m, dec, atr, np.where(z > v[0], -1, np.where(z < -v[0], 1, 0)), np.nan_to_num(abs(z)), None, None, v[1], cost))
    if idea == "F":
        for name in group(folder, "Coins"):
            m = load(folder, name)
            day = m["t"] // DAY
            g = pd.DataFrame(dict(d=day, h=m["h"], l=m["l"], c=m["c"])).groupby("d").agg(h=("h", "max"), l=("l", "min"), c=("c", "last"))
            atr = ((g.h - g.l) / g.c).rolling(20).mean().shift(1).reindex(day).to_numpy()
            mv = pd.Series(np.log(m["c"])).diff(v[0])
            z = (mv / mv.rolling(720).std().shift(v[0])).shift(1).to_numpy()
            out.append((name, m, np.arange(len(day)), atr, np.where(z < -3, 1, 0), np.nan_to_num(-z), None, None, v[1], .30))
    if idea == "G":
        for name in group(folder, "Stocks"):
            m = load(folder, name)
            atr = pd.Series((m["h"] - m["l"]) / m["c"]).rolling(20).mean().shift(1).to_numpy()
            r = pd.Series(np.log(m["c"]))
            z = (r.diff(3) / (r.diff().rolling(60).std().shift(3) * 3 ** .5)).shift(1).to_numpy()
            out.append((name, m, np.arange(len(r)), atr, np.where(z < -v[0], 1, 0), np.nan_to_num(-z), None, None, v[1], .08))
    return out


@nb.njit(cache=True)
def trades(mk, k, side, off, doff, O, Hi, Lo, T, dec, atr, xl, xs, hold, stopx, end):
    """Walk each wanted trade alone. Returns gross move (fraction), exit time, stop distance (fraction, 0 = no trade)."""
    n = len(mk)
    g, tx, sd = np.zeros(n), np.zeros(n, np.int64), np.zeros(n)
    for a in range(n):
        m, q, s = mk[a], k[a] + doff[mk[a]], side[a]
        last = doff[m + 1]
        if not (atr[q] > 0) or q + 1 >= last:
            continue
        e = off[m] + dec[q]
        stop = O[e] * (1 - s * stopx * atr[q])
        u = 1
        while q + u < last - 1 and u < hold and not (xl[q + u] if s > 0 else xs[q + u]):
            u += 1
        x = off[m] + dec[q + u]
        if T[x] >= end:
            continue
        px, tt = O[x], T[x]
        for b in range(e, x):
            if s > 0 and Lo[b] <= stop or s < 0 and Hi[b] >= stop:
                px, tt = (stop if b == e or s * (O[b] - stop) > 0 else O[b]), T[b]
                break
        g[a], tx[a], sd[a] = s * (px / O[e] - 1), tt, stopx * atr[q]
    return g, tx, sd


@nb.njit(cache=True)
def pick(order, te, tx, mk, sd):
    """At most 2 trades open at once and one per market, in the order given (time, then strongest)."""
    keep = np.zeros(len(order), nb.boolean)
    xa, xb, ma, mb = 0, 0, -1, -1
    for a in order:
        if sd[a] <= 0:
            continue
        if te[a] >= xa and not (mk[a] == mb and te[a] < xb):
            keep[a], xa, ma = True, tx[a], mk[a]
        elif te[a] >= xb and not (mk[a] == ma and te[a] < xa):
            keep[a], xb, mb = True, tx[a], mk[a]
    return keep


class Dated:
    """Ideas A, D, E, F, G: signals on certain dates. Random = the same signals moved together to other dates."""

    def __init__(self, idea, v, folder, start, end):
        self.start, self.end, self.stopx = start, end, STOP[idea]
        ms = decisions(idea, v, folder)
        self.names = [x[0] for x in ms]
        self.off = np.cumsum([0] + [len(x[1]["t"]) for x in ms])
        self.doff = np.cumsum([0] + [len(x[2]) for x in ms])
        cat = lambda k: np.concatenate([x[1][k] for x in ms])  # noqa: E731
        self.T, self.O, self.Hi, self.Lo = cat("t"), cat("o"), cat("h"), cat("l")
        self.dec, self.atr = np.concatenate([x[2] for x in ms]), np.concatenate([x[3] for x in ms])
        f = lambda i: np.concatenate([np.zeros(len(x[2]), bool) if x[i] is None else x[i] for x in ms])  # noqa: E731
        self.xl, self.xs = f(6), f(7)
        self.hold, self.cost = ms[0][8], np.array([x[9] / 100 for x in ms])
        self.td = [x[1]["t"][x[2]] for x in ms]
        sig = [(np.flatnonzero((x[4] != 0) & (t >= start) & (t < end)), x) for x, t in zip(ms, self.td)]
        self.mk = np.concatenate([np.full(len(k), i) for i, (k, _) in enumerate(sig)])
        self.k = np.concatenate([k for k, _ in sig])
        self.side = np.concatenate([x[4][k] for k, x in sig])
        self.strength = np.concatenate([x[5][k] for k, x in sig])
        self.ts = np.concatenate([self.td[i][k] for i, (k, _) in enumerate(sig)])

    def run(self, shift=0, rng=None):
        k, mk, side, st = self.k, self.mk, self.side, self.strength
        if shift:
            t = self.start + (self.ts - self.start + shift) % (self.end - self.start)
            k = np.zeros(len(t), np.int64)
            ok = np.zeros(len(t), bool)
            for i, td in enumerate(self.td):
                w = mk == i
                p = np.searchsorted(td, t[w])
                q = np.minimum(p, len(td) - 1)
                k[w], ok[w] = q, abs(td[q] - t[w]) <= 4 * DAY
            k, mk, side, st = k[ok], mk[ok], side[ok], st[ok]
        te = self.T[self.off[mk] + self.dec[self.doff[mk] + k]]
        if rng is not None:
            month = pd.to_datetime(te, unit="s").to_period("M").astype("int64")
            side = side * rng.choice([-1, 1], 5000)[month - month.min()]
        g, tx, sd = trades(mk, k, side, self.off, self.doff, self.O, self.Hi, self.Lo, self.T, self.dec, self.atr, self.xl, self.xs, self.hold, self.stopx, self.end)
        keep = pick(np.lexsort((mk, -st, te)), te, tx, mk, sd)
        o = np.flatnonzero(keep)
        o = o[np.lexsort((mk[o], te[o]))]
        c = self.cost[mk[o]] / sd[o]
        return te[o], g[o] / sd[o], c, side[o], mk[o]

    def shifts(self):
        span = (self.end - self.start) // (7 * DAY)
        return [int(w) * 7 * DAY for w in np.random.default_rng(1).choice(np.arange(8, span - 8), RUNS, replace=span - 16 < RUNS)]


class Clock:
    """Ideas B and C: the same hours every day, all pairs together. Random = the same trades at every other hour."""

    def __init__(self, idea, v, folder, start, end):
        self.cost, self.legs = .015 / 100, []
        for name, (q, tz) in FX.items():
            if idea == "B" and name == "USDCAD":
                continue
            m = load(folder, name)
            day = daily_bar(m["t"], "America/New_York", 17, 6)
            dd = m["t"][day]
            atr = ranges(m, day)
            plan = {"B": [("own hours", tz, 8, 16, -1), ("US hours", "America/New_York", 11, 16, 1)],
                    "C": [("before", "Europe/London", 13, 16, -1), ("after", "Europe/London", 16, 20, 1)]}[idea]
            for leg, z, h0, h1, s in plan:
                if v[0] in (leg, "both"):
                    self.legs.append((name, m, dd, atr, z, h0, h1 - h0, s * q))
        self.start, self.end = start, end

    def leg(self, x, dh):
        name, m, dd, atr, z, h0, n, side = x
        t = m["t"]
        h, _ = local(t, z)
        e = np.flatnonzero(h == (h0 + dh) % 24)
        wd, ny = (t[e] // DAY + 3) % 7, local(t[e], "America/New_York")[0]
        j = np.searchsorted(t, t[e] + n * H)
        ok = (wd < 5) & ~((wd == 4) & (ny >= 17)) & (t[e] >= self.start) & (j < len(t))
        e, j = e[ok], j[ok]
        k = t[j] - t[e] <= (n + 2) * H
        e, j = e[k], j[k]
        a = atr[np.maximum(np.searchsorted(dd, t[e], "right") - 1, 0)]
        k = (a > 0) & (t[j] < self.end)
        e, j, a = e[k], j[k], a[k]
        out = []
        for s in (side, -side):
            g = s * (m["o"][j] / m["o"][e] - 1)
            for b in range(n):
                live = e + b < j
                i = np.minimum(e + b, len(t) - 1)
                bad = (m["l"][i] <= m["o"][e] * (1 - a)) if s > 0 else (m["h"][i] >= m["o"][e] * (1 + a))
                first = bad & live & (g == g) & ~getattr(self, "_hit", np.zeros(len(e), bool)) if b else bad & live
                fill = -a if not b else np.minimum(-a, s * (m["o"][i] / m["o"][e] - 1))
                g = np.where(first, fill, g)
                self._hit = first if not b else self._hit | first
            out.append(g / a)
        return t[e], out[0], out[1], self.cost / a

    def run(self, shift=0, rng=None):
        d = pd.concat([pd.DataFrame(dict(t=a, g=b, f=f, c=c)) for a, b, f, c in (self.leg(x, shift) for x in self.legs)])
        d["day"] = d.t // DAY
        if rng is not None:
            flip = rng.random(5000) < .5
            month = pd.to_datetime(d.t, unit="s").dt.to_period("M").astype("int64")
            d["g"] = np.where(flip[month - month.min()], d.f, d.g)
        d = d.groupby("day").agg(t=("t", "min"), g=("g", "mean"), c=("c", "mean"))
        return d.t.to_numpy(), d.g.to_numpy(), d.c.to_numpy(), np.ones(len(d), int), np.zeros(len(d), int)

    def shifts(self):
        return list(range(1, 24))


def make(idea, v, folder, start, end):
    return (Clock if idea in "BC" else Dated)(idea, v, folder, start, end)


def pf(r):
    loss = -r[r <= 0].sum()
    return float(r[r > 0].sum() / loss) if loss > 0 else 0.0


def numbers(t, g, c, start, end):
    r = g - c
    half = (start + end) // 2
    return dict(n=len(r), pf=pf(r), pf2=pf(g - 2 * c), late=pf(r[t >= half]), mean=float(r.mean()) if len(r) else -9., per_year=len(r) / ((end - start) / (365.25 * DAY)))


def near(idea, i):
    g = GRID[idea]
    if len(g[0]) == 1:
        return [2] if i < 2 else [0, 1]
    return [j for j in range(len(g)) if sum(a != b for a, b in zip(g[i], g[j])) == 1]


def gate(idea, rows, i, beats):
    x, nb_pf = rows[i], [rows[j]["pf"] for j in near(idea, i)]
    return dict(profitable=x["pf"] > 1, double_costs=x["pf2"] >= 1, beats_80=beats >= 80, neighbours=np.mean(np.array(nb_pf) > 1) >= .5, later_half=x["late"] > 1, trades_50=x["per_year"] >= 50)


def middle(idea, rows, i):
    return float(np.median([rows[i]["pf"]] + [rows[j]["pf"] for j in near(idea, i)]))


def one(job):
    idea, i, folder, start, end = job
    x = make(idea, GRID[idea][i], folder, start, end)
    t, g, c, side, mk = x.run()
    real = numbers(t, g, c, start, end)
    moved = [numbers(*x.run(s)[:3], start, end) for s in x.shifts()]
    flips = [numbers(*x.run(0, np.random.default_rng(1000 + s))[:3], start, end)["mean"] for s in range(RUNS)] if idea in TWO_SIDED else None
    names = getattr(x, "names", ["basket"])
    listed = [[str(pd.Timestamp(int(a), unit="s"))[:16], names[m], int(s), round(float(b - k), 4)] for a, b, k, s, m in zip(t, g, c, side, mk)]
    return idea, i, real, moved, flips, listed


def summary(real, moved, flips):
    b = {"other dates or hours": 100 * float(np.mean([m["mean"] < real["mean"] for m in moved]))}
    if flips:
        b["coin flip"] = 100 * float(np.mean(np.array(flips) < real["mean"]))
    return b


def label(idea, i):
    v = GRID[idea][i]
    return {"A": lambda: f"lowest {v[0]:.0%}, out {'after 1 day' if v[1] == '1 day' else 'at first close in the top half'}", "B": lambda: v[0], "C": lambda: v[0],
            "D": lambda: f"{v[0]} ATR away, out {'at the average' if v[1] == 'average' else 'after 5 days'}", "E": lambda: f"{v[0]} ATR day, hold {v[1]} days",
            "F": lambda: f"{v[0]}-hour crash, hold {v[1]} hours", "G": lambda: f"{v[0]} times normal, hold {v[1]} days"}[idea]()


def search(data, pool):
    folder = data / "practice"
    jobs = [(a, i, folder, START[a], CUT) for a in GRID for i in range(len(GRID[a]))]
    res = {(a, i): r for a, i, *r in pool.map(one, jobs)}
    out, best = {}, []
    for a in GRID:
        rows = [res[a, i][0] for i in range(len(GRID[a]))]
        out[a] = []
        for i, x in enumerate(rows):
            b = summary(*res[a, i][:3])
            ok = gate(a, rows, i, min(b.values()))
            st = compute_stats([z[3] for z in res[a, i][3]])
            years = pd.Series([z[3] for z in res[a, i][3]], index=[z[0][:4] for z in res[a, i][3]]).groupby(level=0).sum()
            out[a].append(dict(version=label(a, i), **{k: round(v, 3) for k, v in x.items()}, total_r=st["tot_r"], drop_r=st["dd_r"], years=years.round(1).to_dict(),
                               beats={k: round(v, 1) for k, v in b.items()}, middle_pf=round(middle(a, rows, i), 3), checks={k: bool(v) for k, v in ok.items()}, passed=bool(all(ok.values()))))
        good = [i for i in range(len(rows)) if out[a][i]["passed"]]
        if good:
            i = max(good, key=lambda i: out[a][i]["middle_pf"])
            best.append((out[a][i]["middle_pf"], a, i))
    lock = []
    for m, a, i in sorted(best, reverse=True):
        if len(lock) < 3 and not any({a, b["idea"]} in ({"B", "C"}, {"A", "G"}) for b in lock):
            lock.append(dict(idea=a, index=i, version=label(a, i), middle_pf=m))
    luck = {}
    for a in GRID:                                        # the same gate on the randomly moved signals
        n, R = len(GRID[a]), len(res[a, 0][1])
        hit = 0
        for s in range(R):
            rows = [res[a, i][1][s] for i in range(n)]
            pct = [100 * np.mean([m["mean"] < rows[i]["mean"] for m in res[a, i][1]]) for i in range(n)]
            hit += any(all(gate(a, rows, i, pct[i]).values()) for i in range(n))
        luck[a] = round(100 * hit / R, 1)
    doc = dict(plan=PLAN, practice="up to 2022", ideas={a: dict(name=NAMES[a], versions=out[a]) for a in GRID},
               locked=lock, luck_pct_per_idea=luck, luck_ideas_expected=round(sum(luck.values()) / 100, 2))
    FOUND.write_text(json.dumps(doc, indent=1) + "\n")
    (data / f"practice_trades_{ROUND}.json").write_text(json.dumps({f"{a}{i}": res[a, i][3] for a, i in res}))
    show(out)
    print("LOCKED", lock, "\nLUCK", luck, doc["luck_ideas_expected"])


def show(out):
    for a, rows in out.items():
        print(a, NAMES[a])
        for x in rows:
            fails = [k for k, v in x["checks"].items() if not v]
            print(f"   {x['version']:44s} n {x['n']:5d} ({x['per_year']:.0f}/y) PF {x['pf']:.2f} 2x {x['pf2']:.2f} late {x.get('late', 0):.2f} mean {x['mean']:+.3f} tot {x['total_r']:+.0f} dd {x['drop_r']:.0f} beats {x['beats']} {'PASS' if x['passed'] else 'miss: ' + ', '.join(fails)}")


def check(data, pool):
    if CHECKED.exists():
        sys.exit("The sealed years were already opened. No second look.")
    lock = json.loads(FOUND.read_text())["locked"]
    out = []
    for a, i, real, moved, flips, listed in pool.map(one, [(x["idea"], x["index"], data / "sealed", CUT, END) for x in lock]):
        b, st = summary(real, moved, flips), compute_stats([z[3] for z in listed])
        years = pd.Series([z[3] for z in listed], index=[z[0][:4] for z in listed]).groupby(level=0).sum()
        ok = dict(pf_1_2=real["pf"] >= 1.2, trades_150=real["n"] >= 150, drop_15=st["dd_r"] <= 15, beats_95=min(b.values()) >= 95, all_years=bool((years > 0).all() and len(years) == 3))
        grade = "Candidate, waiting for 2026" if all(ok.values()) else "Potential" if real["pf"] > 1 and min(b.values()) >= 80 else "Drop"
        out.append(dict(idea=a, index=i, name=NAMES[a], version=label(a, i), **{k: round(v, 3) for k, v in real.items() if k != "late"}, total_r=st["tot_r"], drop_r=st["dd_r"], win=st["win"],
                        years=years.round(1).to_dict(), beats={k: round(v, 1) for k, v in b.items()}, checks={k: bool(v) for k, v in ok.items()}, passed=bool(all(ok.values())), grade=grade, trades=listed))
    CHECKED.write_text(json.dumps(dict(sealed="2023 to 2025", opened="2026-12-25", results=out)) + "\n")
    for x in out:
        print({k: v for k, v in x.items() if k != "trades"})


MARKET = dict(A=("INDICES", "13 stock indices"), B=("FX", "5 dollar pairs"), C=("FX", "6 dollar pairs"), D=("FX", "3 linked pairs"), E=("COMMODITIES", "9 raw materials"), F=("COINS", "25 coins"), G=("STOCKS", "136 US stocks"))
CHECKS = dict(profitable="Profit factor above 1 after costs", double_costs="At least 1 at double costs", beats_80="Beats 80% of random versions", neighbours="Half of its neighbours make money",
              later_half="The later half of the years makes money too", trades_50="50 trades a year")


def export(data):
    """Standard results files for the dashboard: one per idea, one row per version, practice years only."""
    from results_format import make_variation, write_results
    doc, listed = json.loads(FOUND.read_text()), json.loads((data / f"practice_trades_{ROUND}.json").read_text())
    market = MARKET
    for a, x in doc["ideas"].items():
        vs = []
        for i, v in enumerate(x["versions"]):
            tr = [[t[:10], s, int(t[11:13]) * 60 + int(t[14:16]), r, "exit or stop"] for t, _, s, r in listed[f"{a}{i}"]]
            vs.append(make_variation(f"{a}{i + 1}", v["version"], dict(version=v["version"]), tr, v["checks"], v["passed"],
                                     dict(kind="harder of: other dates or hours, coin flip per month", runs=RUNS if a not in "BC" else 23, beats_pct=min(v["beats"].values())),
                                     dict(pf_cost_2x=v["pf2"], pf_later_half=v["late"], trades_per_year=round(v["per_year"]))))
        first = str(pd.Timestamp(START[a], unit="s"))[:10]
        write_results(dict(schema="tradingbot-results/1", test_id=f"2026-12-25_{market[a][0]}_{TAG or f'SEARCH{ROUND}{a}_v1'}", run_date="2026-12-25", kind="backtest", market=market[a][0], symbol=market[a][1], strategy=NAMES[a], strategy_id=TAG or f"SEARCH{ROUND}{a}",
                           version="v1", period="in_sample", data={"file": "Oanda (Hugging Face), Binance, Alpaca", "from": first, "to": "2022-12-31"}, costs=dict(note="Assumed round trip, see the plan. No overnight fee"),
                           script=SCRIPT or f"backtests/search_round{ROUND}.py", pass_bar=dict(text=["To be locked: " + "; ".join(CHECKS.values())], checks=CHECKS), fixed_settings={}, grid=dict(versions=len(vs)),
                           verdict="fail", summary=f"See {REPORT or f'results/2026-12-25_Search_Round{ROUND}.md'}", next="Locked, then checked once on 2023 to 2025: see the report" if a in [x["idea"] for x in doc["locked"]] else "2023 to 2026 not opened for this idea", variations=vs))


def test():
    """Made-up prices with a known answer."""
    t = np.arange(10, dtype=np.int64) * H
    O = np.array([100, 100, 101, 102, 103, 90, 91, 92, 93, 94.]); Hi, Lo = O + .5, O - .5  # noqa: E702
    base = dict(off=np.array([0, 10]), doff=np.array([0, 10]), O=O, Hi=Hi, Lo=Lo, T=t, dec=np.arange(10), atr=np.full(10, .01), xl=np.zeros(10, bool), xs=np.zeros(10, bool), stopx=2., end=10**9)
    f = lambda k, s, hold: [float(x[0]) for x in trades(np.array([0]), np.array([k]), np.array([s]), hold=hold, **base)]  # noqa: E731
    g, x, s = f(1, 1, 2); assert abs(g - .02) < 1e-9 and x == 3 * H and s == .02  # noqa: E702
    g, x, _ = f(3, 1, 5); assert abs(g - (90 / 102 - 1)) < 1e-9 and x == 5 * H, "a jump past the stop fills at the open"  # noqa: E702
    g, x, _ = f(2, -1, 5); assert abs(g - (1 - 103 / 101)) < 1e-3 or abs(g + .02) < 1e-9  # noqa: E702
    te, tx = np.array([0, 0, 0, 5]), np.array([9, 4, 9, 9])
    assert list(pick(np.arange(4), te, tx, np.array([0, 1, 2, 3]), np.ones(4))) == [True, True, False, True], "at most 2 open"
    assert list(pick(np.arange(3), np.array([0, 1, 2]), np.array([9, 9, 9]), np.array([0, 0, 1]), np.ones(3))) == [True, False, True], "one per market"
    print("rules OK")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", type=Path, required=True)
    for k in ("test", "search", "check", "export"):
        ap.add_argument(f"--{k}", action="store_true")
    a = ap.parse_args()
    if a.test:
        test()
    if a.export:
        export(a.data)
    with cf.ProcessPoolExecutor(4) as pool:
        if a.search:
            search(a.data, pool)
        if a.check:
            check(a.data, pool)


if __name__ == "__main__":
    main()
