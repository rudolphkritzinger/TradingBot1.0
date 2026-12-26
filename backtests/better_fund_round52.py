"""Search round 52: all three ways to improve one good fund, the Nasdaq-100. Plan: results/plans/2026-12-26_Search_Round52_plan.md

Plain English: hold less in wild times, step aside below the long average, let the Bitcoin bot trade beside it, and combinations. Always compared with simply holding the same fund.

Usage:  python backtests/nasdaq3x_trend_v1.py --data /tmp/n3 --fetch        (Nasdaq-100 and S&P 500 with dividends, from 1985)
        python backtests/better_fund_round52.py --test | --old | --check        (--check: 2013 to 2025, once; needs the committed file of --old)
"""
import argparse
import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd

import better_fund_round51 as F
import nasdaq3x_trend_v1 as N
import two_stretch as T

RESULTS = Path(__file__).resolve().parents[1] / "results"
OLDF, NEWF = (RESULTS / f"2026-12-26_Search_Round52_{k}.json" for k in ("old", "check"))
WAYS = dict(brake=(200, 100, 300), calm=(20, 10, 60), both=(200, 100, 300))
OLD, NEW = (("1989-01-01", "2000-12-31"), ("2001-01-01", "2012-12-31")), ("2013-01-01", "2025-12-31")
WANT, SURE = 1.1, 95
F.COST = .0005                                                        # one of the most traded funds in the world


def book(d, name, start, end):
    t = N.load(d)[("nasdaq", "sp500").index(name)][:end]
    r = t.tr.to_frame("fund")
    cash = (t.ff - N.CASH_CUT * t.days / 365).clip(lower=0)
    return F.Book(SimpleNamespace(r=r, cash=cash, t=t.index, start=start, end=end, w=pd.DataFrame(1.0, t.index, ["fund"]), level=t.price.to_frame("fund")))


def look(b, way, fast=False):
    n = WAYS[way]
    f = lambda x: T.fit(x)[0]  # noqa: E731
    x = b.line((way, n[0]))
    r = dict(growth=f(x), hold=f(b.x), double=f(b.line((way, n[0]), times=2)), late=f(b.line((way, n[0]), late=True)), near=[f(b.line((way, k))) for k in n[1:]], pay=T.pay(x), hold_pay=T.pay(b.x),
             drop_full=100 * float(np.max(1 - np.cumprod(1 + x) / np.maximum.accumulate(np.cumprod(1 + x)))), hold_drop=100 * float(np.max(1 - np.cumprod(1 + b.x) / np.maximum.accumulate(np.cumprod(1 + b.x)))),
             plain=100 * float(np.prod(1 + x) ** (365.25 / len(x)) - 1), hold_plain=100 * float(np.prod(1 + b.x) ** (365.25 / len(x)) - 1), years=T.years(b.days, x), hold_years=T.years(b.days, b.x))
    if not fast:
        rng = np.random.default_rng(0)
        r["beats"] = float(np.mean([f(b.fake(rng, (way, n[0]))) < r["growth"] for _ in range(T.TRIES)]) * 100)
        r["good"] = bool(r["growth"] >= WANT * r["hold"] and min(r["double"], r["late"], *r["near"]) > r["hold"] and r["beats"] >= SURE)
    return r


def show(label, r):
    print(f"{label:22s} %5.1f%% against %5.1f%% (x%.2f) | double %.1f late %.1f near %.1f %.1f | pay %.2f/%.2f | plain %.1f/%.1f drop %.0f/%.0f" % (r["growth"], r["hold"], r["growth"] / r["hold"], r["double"], r["late"], *r["near"], r["pay"], r["hold_pay"], r["plain"], r["hold_plain"], r["drop_full"], r["hold_drop"]),
          "| beats %.0f%% %s" % (r["beats"], "GOOD" if r["good"] else "miss") if "beats" in r else "")


def with_bot(a, b):
    """The same ways with the Bitcoin bot beside them at the size of round 51, on the check years."""
    k = json.loads((RESULTS / "2026-12-26_Paper_race_lock_fund.json").read_text())["runners"]["Nasdaq fund + bot"]["bot_size"]
    out = {}
    for times in (1, 2):
        bot = pd.concat([F.early_bot(a, times)["2013":], F.late_bot(a, times)[lambda z: z.index >= "2018-03-23"]]).reindex(b.days).fillna(0).to_numpy() * k
        base = b.x + bot
        for way in (None, *WAYS):
            y = base if way is None else b.line((way, WAYS[way][0]), times) + bot
            rng, n, wins = np.random.default_rng(0), len(y), 0
            for _ in range(300 if way and times == 1 else 0):
                i = (rng.integers(0, n, n // 30 + 1)[:, None] + np.arange(30)).ravel()[:n] % n
                wins += T.fit(y[i])[0] >= T.fit(base[i])[0]
            v = np.cumprod(1 + y)
            r = dict(growth=T.fit(y)[0], pay=T.pay(y), plain=float(100 * (v[-1] ** (365.25 / n) - 1)), drop=float(100 * np.max(1 - v / np.maximum.accumulate(v))), ahead=wins / 3)
            out[f"{way or 'hold'} + bot x{times}"] = r
            print(f"{way or 'hold'} + bot, costs x{times}: %.1f%% at a 20%% drop, pay %.2f, plain above cash %.1f%% (drop %.1f%%), ahead of hold + bot in %.0f%%" % tuple(r.values()))
    return out


def main():
    ap = argparse.ArgumentParser()
    for k, v in dict(prices="/tmp/n3", data="/tmp/s1", minutes="/tmp/chain/bs_m1.pkl").items():
        ap.add_argument(f"--{k}", type=Path, default=v)
    for k in ("test", "old", "check"):
        ap.add_argument(f"--{k}", action="store_true")
    a = ap.parse_args()
    if a.test:
        x, y = book(a.prices, "nasdaq", "1989-01-01", "2000-12-31"), book(a.prices, "nasdaq", "1989-01-01", "1995-06-30")
        for w, s in WAYS.items():
            for q in s:
                u, v = x.line((w, q)), y.line((w, q))
                assert np.allclose(u[:len(v)], v, atol=1e-12), w
        print("future hidden: same; first prices", x.b.t[0].date())
    if a.old:
        out = {}
        for name in ("nasdaq", "sp500"):
            B = [book(a.prices, name, *s) for s in OLD]
            j = T.Joined(B)
            for w in WAYS:
                out[f"{name} {w}"] = dict(whole=look(j, w), first=look(B[0], w, True), second=look(B[1], w, True))
                for k, r in out[f"{name} {w}"].items():
                    show(f"{name} {w} {k}", r)
        OLDF.write_text(json.dumps(out, indent=1, default=float) + "\n")
    if a.check:
        if NEWF.exists() or not OLDF.exists():
            raise SystemExit("Already opened, or the old years were not run first.")
        out = {}
        for name in ("nasdaq", "sp500"):
            b = book(a.prices, name, *NEW)
            for w in WAYS:
                out[f"{name} {w}"] = look(b, w)
                show(f"{name} {w}", out[f"{name} {w}"])
            if name == "nasdaq":
                out["with the bot"] = with_bot(a, b)
        NEWF.write_text(json.dumps(out, indent=1, default=float) + "\n")


if __name__ == "__main__":
    main()
