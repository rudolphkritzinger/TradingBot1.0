"""Search round 61: the Bitcoin bot's own signals, traded with options. Plan: results/plans/2026-12-26_Search_Round61_plan.md

Plain English: when the bot buys, we buy a ticket that gains when Bitcoin rises; when the bot sells short, a ticket that gains when it falls. We sell the ticket when the bot closes its trade.
The ticket can never lose more than its price, so no stop can be jumped over.

Prices: hourly traded prices of Bitcoin options on Deribit, asked for each trade of the bot.
Usage:  python backtests/ticket_round61.py --out /tmp/ticket --span old --fetch
        python backtests/ticket_round61.py --out /tmp/ticket --test | --search | --check
"""
import argparse
import concurrent.futures as cf
import json
from pathlib import Path

import numpy as np
import pandas as pd

from beside_round53 import ahead  # noqa: I001   must come before option_round16, which changes the files it reads
import deribit_data as V
import option_round16 as P
import two_stretch as T

RESULTS = Path(__file__).resolve().parents[1] / "results"
FOUND, CHECKED = RESULTS / "2026-12-26_Search_Round61_practice.json", RESULTS / "2026-12-26_Search_Round61_check.json"
SPANS = dict(old=("2018-03-01", "2021-12-31"), new=("2022-01-01", "2025-12-31"))
HALVES = (("2018-03-01", "2020-03-31"), ("2020-04-01", "2021-12-31"))
FAR = dict(near=(.25, 0.0, .5), far=(1.0, .75, 1.25))                   # how far out of reach the ticket starts, in usual swings until its end; main setting first
STEPS = sorted({v for q in FAR.values() for v in q})
LAST, LEAST, MOST, WAIT = 30, 20, 60, 12                                # days to run: wanted, least, most; hours we look for a price after the bot acts
HOUR, YEAR = pd.Timedelta(hours=1), 365.25


def bot_trades(a):
    """The demo bot's trades with the minute of every entry and exit. Same rules as btc_trend_v1b.py; the results are compared with its file in --test."""
    import btc_hold_switch_v1 as B
    z = np.load(a.coins / "BTC.npz")
    ex = B.L.load_m1("BTC", a.exness / B.N.FILES["BTC"])
    k = ex.t < B.L.to_min(B.L.HOLDOUT)
    m = B.L.M1("BTC", *(q[k] for q in (ex.t, ex.o, ex.h, ex.l, ex.c, ex.spr)))
    mk = B.Market(m, B.daily(z["t"], z["c"]))
    O, H, L, C, S = mk.O, mk.H, mk.L, mk.C, mk.T
    out, side = [], 0

    def minute(j, level, above):
        i, e = np.searchsorted(m.t, [S[j], S[j] + 240])
        hit = np.flatnonzero(m.h[i:e] >= level if above else m.l[i:e] <= level)
        return int(m.t[i + hit[0]]) if len(hit) else int(S[j])

    for j in range(mk.j0, len(O)):
        done = False
        if side:
            px = O[j] if (stop - O[j]) * side >= 0 else (stop if (stop - (L[j] if side > 0 else H[j])) * side >= 0 else None)  # noqa: F821
            if px is not None:
                out.append((start, minute(j, px, side < 0), side, fill, risk, side * (px - fill) / risk))  # noqa: F821
                side, done = 0, True
        elif S[j] % 1440 != 1200:
            buy, sell = H[j] > mk.hh[j] and C[j - 1] > mk.sma[j], L[j] < mk.ll[j] and C[j - 1] < mk.sma[j]
            if buy != sell:
                side = 1 if buy else -1
                fill = max(O[j], mk.hh[j]) if buy else min(O[j], mk.ll[j])
                risk = 2 * mk.atr[j]
                stop, ext, start = fill - side * risk, (H[j] if buy else L[j]), minute(j, fill, buy)
                if (stop - (L[j] if buy else H[j])) * side >= 0:
                    out.append((start, minute(j, stop, side < 0), side, fill, risk, -1.0))
                    side, done = 0, True
        if side and not done:
            ext = max(ext, H[j]) if side > 0 else min(ext, L[j])
            trail = ext - side * 4 * mk.atr[j]
            stop = max(stop, trail) if side > 0 else min(stop, trail)
    d = pd.DataFrame(out, columns="start stop side fill risk r".split())
    d["start"], d["stop"] = pd.to_datetime(d.start, unit="m"), pd.to_datetime(d.stop, unit="m")
    return d


class Prices:
    def __init__(self, a, end):
        z = np.load(a.coins / "BTC.npz")
        s = pd.Series(z["c"], pd.to_datetime(z["t"], unit="m"))[:pd.Timestamp(end) + pd.Timedelta(days=30)]        # a trade still open at the end is closed after it
        self.at = s.resample("1h").first().ffill()
        self.mean = s.resample("1h").mean().ffill()
        self.day = s.resample("1D").last().ffill()
        self.swing = np.log(self.day).diff().rolling(30).std().shift(1) * YEAR ** .5      # yesterday's view of the usual swing
        d = pd.read_pickle(a.deribit / "BTC_list.pkl")
        self.list = d[d.end - d.made > pd.Timedelta(days=3)]


def tickets(p, t):
    """The options worth asking for: {step: row}, chosen with what was known when the bot acted."""
    now = t.start.ceil("h")
    s, k = float(p.at[now]), p.list
    k = k[(k.made <= now) & (k.kind == ("call" if t.side > 0 else "put"))]
    left = (k.end - now) / pd.Timedelta(days=1)
    k, left = k[(left >= LEAST) & (left <= MOST)], left[(left >= LEAST) & (left <= MOST)]
    if not len(k):
        return now, {}
    e = k.end[(left - LAST).abs().idxmin()]
    k = k[k.end == e]
    swing = float(p.swing[now.normalize()]) * ((e - now) / pd.Timedelta(days=YEAR)) ** .5
    x = np.log(k.strike / s) / swing * t.side
    return now, {v: k.loc[(x - v).abs().idxmin()] for v in STEPS if (x - v).abs().min() <= .4}


def fetch(a, span):
    trades = bot_trades(a)
    lo, hi = (pd.Timestamp(x) for x in SPANS[span])
    trades = trades[(trades.start >= lo) & (trades.start < hi)]
    p, jobs = Prices(a, hi), {}
    for i, t in trades.iterrows():
        now, q = tickets(p, t)
        for r in q.values():
            jobs[(i, r["name"])] = (r["name"], now - 24 * HOUR, min(t.stop.ceil("h") + 24 * HOUR, r.end, V.LAST + V.DAY))
    with cf.ThreadPoolExecutor(6) as pool:
        got = dict(zip(jobs, pool.map(lambda j: V.bars(*j, "60"), jobs.values())))
    pd.to_pickle(dict(trades=trades, bars=got), a.out / f"{span}.pkl")
    print(span, "trades", len(trades), "options asked for", len(jobs), "with any trade", sum(len(x) > 0 for x in got.values()))


class Book:
    def __init__(self, a, start, end, span):
        d = pd.read_pickle(a.out / f"{span}.pkl")
        self.p, self.bars = Prices(a, SPANS[span][1]), d["bars"]
        self.trades = d["trades"][lambda x: (x.start >= start) & (x.start < pd.Timestamp(end) + V.DAY)]
        self.days, self.kept, self.n = pd.date_range(start, end), {}, {}
        z = np.load(a.bot)
        v = pd.Series(z["v"], z["d"]).groupby(level=0).last()
        v.index = pd.to_datetime(v.index, unit="D")
        self.x = v.pct_change().reindex(self.days).fillna(0).to_numpy()
        z = np.load(a.bot.with_name("bot_2.npz")) if a.bot.with_name("bot_2.npz").exists() else None
        self.x2 = self.x if z is None else pd.Series(z["v"], pd.to_datetime(z["d"], unit="D")).groupby(level=0).last().pct_change().reindex(self.days).fillna(0).to_numpy()

    def swings(self, i, r):
        """Swings read from this option's own trades, hour by hour."""
        b = self.bars[(i, r["name"])]
        if not len(b):
            return pd.Series(dtype=float, index=pd.DatetimeIndex([]))
        s = self.p.mean.reindex(b.t).to_numpy()
        v = P.implied(((b.h + b.l + b.c) / 3).to_numpy() * s, s, r.strike, ((r.end - b.t) / pd.Timedelta(days=YEAR)).to_numpy(), r.kind == "put")
        return pd.Series(v, b.t.to_numpy()).dropna()

    def one(self, i, t, v, times):
        now, q = tickets(self.p, t)
        if v not in q:
            return None
        r = q[v]
        # its own trades first, then those of the other tickets of the same trade
        for w in sorted(q, key=lambda w: abs(w - v)):
            vol = self.swings(i, q[w])
            if len(vol[now:now + WAIT * HOUR]):
                break
        first = vol[now:now + WAIT * HOUR]
        if not len(first):
            return None
        put, buy = r.kind == "put", first.index[0]
        out = min(max(t.stop.ceil("h"), buy + HOUR), r.end.floor("h"))
        later = vol[out:out + WAIT * HOUR]
        last = float(later.iloc[0]) if len(later) else float(vol[:out].iloc[-1])
        value = lambda h, x: float(P.price(self.p.at[h], r.strike, (r.end - h) / pd.Timedelta(days=YEAR), x, put))  # noqa: E731
        fee = lambda h, x: min(P.FEE * self.p.at[h], .125 * x) + max(P.GAP * x, P.LEAST * self.p.at[h])  # noqa: E731
        paid = value(buy, float(first.iloc[0]))
        days = pd.date_range(buy.normalize() + V.DAY, out.normalize())
        marks = {h: value(h, float(vol[:h].iloc[-1])) for h in days if h < out}
        marks[out] = value(out, last)
        s = pd.Series(marks).sort_index()
        cost0, cost1 = times * fee(buy, paid), times * fee(out, marks[out])
        g = np.diff(np.r_[paid, s.to_numpy()])
        g[0] -= cost0
        g[-1] -= cost1
        d = [(h - pd.Timedelta(seconds=1)).normalize() for h in s.index]
        return pd.Series(g / (paid + cost0), d).groupby(level=0).sum()

    def line(self, k, times=1):
        """Result a day when every ticket costs 1% of the account."""
        if (k, times) not in self.kept:
            x, n = pd.Series(0.0, self.days), 0
            for i, t in self.trades.iterrows():
                q = self.one(i, t, k[1], times)
                if q is not None:
                    x, n = x.add(q.reindex(self.days).fillna(0) * .01), n + 1
            self.kept[k, times], self.n[k] = x.to_numpy(), n
        return self.kept[k, times]


def teams(b, f, v, times=1):
    x, bot = b.line((f, v), times), b.x if times == 1 else b.x2
    unit = b.line((f, v)).std()
    return {f"{f} tickets alone": x, f"bot and {f} tickets, half each": x / unit * b.x.std() / 2 + bot / 2}


def look(b):
    out, base, base2 = {}, T.fit(b.x)[0], T.fit(b.x2)[0]
    plain = lambda x: 100 * float(np.prod(1 + x) ** (365.25 / len(x)) - 1)  # noqa: E731
    for f, (main, *near) in FAR.items():
        two, close = teams(b, f, main, 2), [teams(b, f, v) for v in near]
        for n, x in teams(b, f, main).items():
            r = dict(growth=T.fit(x)[0], bot=base, double=T.fit(two[n])[0], bot_double=base2, near=[T.fit(c[n])[0] for c in close], ahead=ahead(x, b.x), pay=T.pay(x), bot_pay=T.pay(b.x), used=b.n[f, main], trades=len(b.trades), years=T.years(b.days, x), plain=plain(x))
            r["good"] = bool(r["growth"] >= 1.1 * base and r["double"] > base2 and min(r["near"]) > base and r["ahead"] >= 80)
            out[n] = r
            print("good" if r["good"] else "miss", n, "%s to %s | %.1f%% against the bot's %.1f%% at a 20%% drop | double costs %.1f/%.1f | neighbours %.1f %.1f | ahead %.0f%% | gain for risk %.2f/%.2f | tickets %d of %d trades" % (b.days[0].date(), b.days[-1].date(), r["growth"], base, r["double"], base2, *r["near"], r["ahead"], r["pay"], r["bot_pay"], r["used"], r["trades"]))
    return out


def main():
    ap = argparse.ArgumentParser()
    for k, v in dict(out="/tmp/ticket", deribit="/tmp/deribit", coins="/tmp/coins", exness="/mnt/project-files", bot="/tmp/s1/bot_1.npz").items():
        ap.add_argument(f"--{k}", type=Path, default=v)
    ap.add_argument("--span", default="old", choices=list(SPANS))
    for k in ("fetch", "test", "search", "check"):
        ap.add_argument(f"--{k}", action="store_true")
    a = ap.parse_args()
    a.out.mkdir(exist_ok=True)
    if a.fetch:
        if a.span == "new" and not json.loads(FOUND.read_text())["locked"]:
            raise SystemExit("Nothing is locked, so 2022 to 2025 stays closed.")
        fetch(a, a.span)
    if a.test:
        t = bot_trades(a)
        d = json.loads((RESULTS / "runs" / "2026-12-15_BTC_TRENDH4_v1b.json").read_text())
        f = pd.DataFrame(next(v for v in d["variations"] if v["id"] == "n20_k4_sma200")["trades"], columns="day side minute r why".split())
        same = (t.start.dt.strftime("%Y-%m-%d").to_numpy() == f.day.to_numpy()) & (t.side.to_numpy() == f.side.to_numpy()) if len(t) == len(f) else [False]
        print("trades", len(t), "in the demo bot's file", len(f), "same day and side", int(np.sum(same)), "; sum of R before costs %.1f, in the file after costs %.1f" % (t.r.sum(), f.r.sum()))
        b = Book(a, *SPANS["old"], "old")
        for f_, q in FAR.items():
            b.line((f_, q[0]))
            print(f_, "tickets found for", b.n[f_, q[0]], "of", len(b.trades), "trades")
    if a.search:
        R = [look(Book(a, *h, "old")) for h in HALVES]
        ok = [n for n in R[0] if R[0][n]["good"] and R[1][n]["good"]]
        locked = sorted(ok, key=lambda n: -min(r[n]["growth"] / r[n]["bot"] for r in R))[:1]
        print("locked:", locked)
        FOUND.write_text(json.dumps(dict(first=R[0], second=R[1], locked=locked), indent=1, default=float) + "\n")
    if a.check:
        if CHECKED.exists():
            raise SystemExit("The kept-aside years were already opened. No second look.")
        locked = json.loads(FOUND.read_text())["locked"]
        if not locked:
            raise SystemExit("Nothing is locked, so 2022 to 2025 stays closed.")
        r = look(Book(a, *SPANS["new"], "new"))[locked[0]]
        print("PASS" if r["good"] else "miss", locked[0], r)
        CHECKED.write_text(json.dumps({locked[0]: r}, indent=1, default=float) + "\n")


if __name__ == "__main__":
    main()
