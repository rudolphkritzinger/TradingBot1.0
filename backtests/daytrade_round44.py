"""Search round 44: Bitcoin trades that open and close within one day. Plan: results/plans/2026-12-26_Search_Round44_plan.md

Plain English: some days Bitcoin picks a direction and keeps it. We look for signs of that early in the day, trade long or short with a hard stop, and are always out by midnight (UTC).

Usage:  python backtests/daytrade_round44.py --prepare BITSTAMP.zip --bars /tmp/chain/bars5.npz          (Kaggle mczielinski/bitcoin-historical-data)
        python backtests/daytrade_round44.py --bars /tmp/chain/bars5.npz --bot /tmp/s1/bot_1.npz --test | --search | --luck 0 40 | --check
"""
import argparse
import itertools
import json
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

import chain_round29 as C

RESULTS = Path(__file__).resolve().parents[1] / "results"
FOUND, CHECKED = RESULTS / "2026-12-26_Search_Round44_practice.json", RESULTS / "2026-12-26_Search_Round44_check.json"
FIRST, SECOND, NEW = ("2013-01-01", "2018-03-31"), ("2018-04-01", "2022-12-31"), ("2023-01-01", "2025-12-31")
COST = {FIRST: .002, SECOND: .001, NEW: .001}                          # one trade, in and out together
PLAYERS = dict(morning=(12, 8, 16), open=(60, 30, 120), follow=(3, 2, 4), fade=(3, 2, 4), range=(7, 5, 9))
STOP, LAST, B, TRIES = .5, 20, 288, 500                                # stop in usual day ranges; no entry after 20:00; five-minute bars a day; random copies


def prepare(source, out):
    with zipfile.ZipFile(source) as z, z.open("btcusd_1-min_data.csv") as f:
        m = pd.read_csv(f, usecols=["Timestamp", "Open", "High", "Low", "Close"])
    m = m[(m.Timestamp >= 1325376000) & (m.Timestamp < 1767225600)].dropna()      # 2012 to 31 December 2025
    k = (m.Timestamp // 300).astype(int)
    g = m.groupby(k)
    b = pd.DataFrame(dict(o=g.Open.first(), h=g.High.max(), l=g.Low.min(), c=g.Close.last()))
    b = b.reindex(range(1325376000 // 300, 1767225600 // 300))
    b["c"] = b.c.ffill()
    for x in "ohl":
        b[x] = b[x].fillna(b.c)
    np.savez_compressed(out, **{x: b[x].to_numpy(float) for x in "ohlc"})
    print("bars:", len(b), "days:", len(b) / B)


class Days:
    def __init__(self, bars, end):
        z = np.load(bars)
        n = (pd.Timestamp(end) - pd.Timestamp("2012-01-01")).days + 1
        self.o, self.h, self.l, self.c = (z[k][:n * B].reshape(n, B) for k in "ohlc")
        self.days = pd.date_range("2012-01-01", periods=n)
        span = pd.Series((self.h.max(1) - self.l.min(1)) / self.o[:, 0])
        self.usual = span.rolling(20).mean().shift(1).to_numpy()       # of the 20 days before
        hour = self.c[:, 11::12] / self.o[:, ::12] - 1
        self.hour = hour
        self.calm = pd.Series(np.abs(hour).mean(1)).rolling(20).mean().shift(1).to_numpy()
        ny = [pd.Timestamp(f"{d.date()} 09:30", tz="America/New_York").tz_convert("UTC") for d in self.days]
        self.us = np.array([t.hour * 12 + t.minute // 5 for t in ny])

    def entry(self, player, n):
        """For every day: the bar at whose open we trade (-1: no trade), the direction, and the bar after which we are out."""
        N, r = len(self.days), np.arange(len(self.days))
        at, way, out = np.full(N, -1), np.zeros(N), np.full(N, B - 1)
        if player == "morning":
            at[:], way = n * 12, np.sign(self.c[:, n * 12 - 1] / self.o[:, 0] - 1)
        elif player == "open":
            at = self.us + n // 5
            way = np.sign(self.c[r, at - 1] / self.o[r, self.us] - 1)
            out = self.us + 77                                          # 16:00 in New York
            at = np.where(self.days.dayofweek < 5, at, -1)
        elif player in ("follow", "fade"):
            big = np.abs(self.hour[:, :LAST]) > n * self.calm[:, None]
            k = big.argmax(1)
            at = np.where(big.any(1), (k + 1) * 12, -1)
            way = np.sign(self.hour[r, k]) * (1 if player == "follow" else -1)
        else:
            top, low = self.h[:, :n * 12].max(1)[:, None], self.l[:, :n * 12].min(1)[:, None]
            c = self.c[:, n * 12:LAST * 12]
            hit = (c > top) | (c < low)
            k = hit.argmax(1)
            at = np.where(hit.any(1), n * 12 + k + 1, -1)
            way = np.where(c[r, k] > top[:, 0], 1., -1.)
        at = np.where(np.isfinite(self.usual) & np.isfinite(self.calm) & (way != 0), at, -1)
        return at, way, out

    def trade(self, at, out, side, late=0):
        """The result of going `side` (1 or -1) on every day, before costs, with the stop. A gap through the stop is filled at the bar's open."""
        x = np.zeros(len(at))
        for i in np.flatnonzero(at >= 0):
            a, e = at[i] + late, out[i]
            if a > e:
                continue
            p = self.o[i, a]
            s = p * (1 - side * STOP * self.usual[i])
            hit = self.l[i, a:e + 1] <= s if side > 0 else self.h[i, a:e + 1] >= s
            if hit.any():
                k = a + hit.argmax()
                q = min(s, self.o[i, k]) if side > 0 else max(s, self.o[i, k])
            else:
                q = self.c[i, e]
            x[i] = side * (q / p - 1)
        return x


class Book:
    """All players over one stretch. Money per trade is set so that the usual day range costs 2%; at most three times the money."""
    def __init__(self, D, span):
        self.D, self.span = D, span
        i = (D.days >= span[0]) & (D.days <= span[1])
        self.days, self.x = D.days[i], (D.c[i, -1] / D.o[i, 0] - 1)
        self.w = np.clip(.02 / D.usual[i], 0, 3)
        self.t = {}
        for p, ns in PLAYERS.items():
            for n in ns:
                at, way, out = D.entry(p, n)
                self.t[p, n] = dict(on=(at >= 0)[i], way=way[i], up=D.trade(at, out, 1)[i], down=D.trade(at, out, -1)[i])
                self.t[p, n]["late"] = np.where(way > 0, D.trade(at, out, 1, 1), D.trade(at, out, -1, 1))[i]

    def line(self, k, times=1, late=False, way=None):
        t = self.t[k]
        way = t["way"] if way is None else way
        x = t["late"] if late else np.where(way > 0, t["up"], t["down"])
        return np.where(t["on"], self.w * (x - times * COST[self.span]), 0)

    def team(self, keys, **k):
        L = [self.line(q, **k) for q in keys]
        return sum(x / self.line(q).std() for q, x in zip(keys, L)) * .01 / len(L)


def years(days, x):
    return {int(y): float(100 * (np.prod(1 + g) - 1)) for y, g in pd.Series(x, days).groupby(days.year)}


def look(b, team, seed=0, fast=False):
    keys = [(p, PLAYERS[p][0]) for p in team]
    x = b.team(keys)
    r = dict(pay=C.pay(x), double=C.pay(b.team(keys, times=2)), late=C.pay(b.team(keys, late=True)), growth=C.fit(x)[0], growth_double=C.fit(b.team(keys, times=2))[0], hold=C.fit(b.x)[0], hold_pay=C.pay(b.x), like=float(np.corrcoef(x, b.x)[0, 1]))
    near = [[(q, v if q == p else PLAYERS[q][0]) for q in team] for p in team for v in PLAYERS[p][1:]]
    r["near"] = float(np.median([C.pay(b.team(k)) for k in near]))
    y = years(b.days, x)
    r["years"], r["good"] = y, float(100 * np.mean([v > 0 for v in y.values()]))
    r["trades"] = float(sum(b.t[k]["on"].mean() * 365 for k in keys))
    r["before_costs"] = {p: float(100 * np.where(b.t[k]["way"] > 0, b.t[k]["up"], b.t[k]["down"])[b.t[k]["on"]].mean()) for p, k in zip(team, keys)}
    if not fast:
        rng = np.random.default_rng(seed)
        r["beats"] = float(100 * np.mean([C.pay(sum(b.line(k, way=rng.choice([-1, 1], len(b.x))) / b.line(k).std() for k in keys)) < r["pay"] for _ in range(TRIES)]))
    return r


def judge(books, real=True):
    rows = []
    for m in range(1, 5):
        for team in itertools.combinations(PLAYERS, m):
            if {"follow", "fade"} <= set(team):
                continue
            q = [look(b, team, fast=True) for b in books]
            av = lambda k: np.mean([r[k] for r in q])  # noqa: B023,E731
            helper = min(r["pay"] for r in q) >= .7 and av("pay") >= 1 and av("double") >= .7 and av("near") >= .8 and max(abs(r["like"]) for r in q) <= .3
            star = all(r["pay"] >= .7 and r["growth"] >= max(10, 1.1 * r["hold"]) and r["growth_double"] > r["hold"] and r["near"] > r["hold_pay"] for r in q)
            ok = bool((helper or star) and min(r["late"] for r in q) >= .5 and min(r["good"] for r in q) >= 60)
            if ok:
                q = [look(b, team) for b in books]
                ok = min(r["beats"] for r in q) >= 90
            rows.append(dict(team=team, helper=bool(helper), star=bool(star), passed=ok, first=q[0], second=q[1], weakest=min(r["pay"] for r in q)))
    rows.sort(key=lambda r: -r["weakest"])
    locked = []
    for r in rows:
        if r["passed"] and len(locked) < 3 and all(len(set(r["team"]) ^ set(q["team"])) >= 2 for q in locked):
            locked.append(r)
    return rows, locked


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bars", type=Path, required=True)
    ap.add_argument("--prepare", type=Path)
    ap.add_argument("--bot", type=Path)
    ap.add_argument("--luck", type=int, nargs=2)
    for k in ("test", "search", "check"):
        ap.add_argument(f"--{k}", action="store_true")
    a = ap.parse_args()
    if a.prepare:
        prepare(a.prepare, a.bars)
        return
    if a.test:                                                         # shows no results
        D, H = Days(a.bars, SECOND[1]), Days(a.bars, "2019-06-30")
        for p, ns in PLAYERS.items():
            for n in ns:
                (at, way, out), (at2, way2, _) = D.entry(p, n), H.entry(p, n)
                k = len(at2)
                bad = int((at[:k] != at2).sum() + (way[:k][at2 >= 0] != way2[at2 >= 0]).sum())
                E = Days.__new__(Days)                                 # the same day with everything after the entry bar scrambled: the decision may not change
                E.__dict__.update(D.__dict__)
                m = np.arange(B)[None, :] >= np.where(at >= 0, at, B)[:, None]
                E.o, E.h, E.l, E.c = (np.where(m, v * 1.1, v) for v in (D.o, D.h, D.l, D.c))
                hour = E.c[:, 11::12] / E.o[:, ::12] - 1
                E.hour = hour
                at3, way3, _ = E.entry(p, n)
                on = at >= 0
                print(p, n, "changed by hiding later days:", bad, "| by scrambling the rest of the day:", int(((at3 != at) | (way3 != way))[on].sum()), "| trades a year %.0f" % (365 * on[366:].mean()), "| yearly cost at usual size %.0f%%" % (100 * 365 * (on * np.clip(.02 / D.usual, 0, 3) * .001)[-1000:].mean()), "| long %.0f%%" % (100 * (way[on] > 0).mean()))
    if a.search or a.luck:
        D = Days(a.bars, SECOND[1])
        books = [Book(D, FIRST), Book(D, SECOND)]
    if a.search:
        for k in books[0].t:
            print(f"{k[0]:8s}{k[1]:4d}", " | ".join("pay %.2f, before costs %.3f%% a trade" % (C.pay(b.line(k)), 100 * np.where(b.t[k]["way"] > 0, b.t[k]["up"], b.t[k]["down"])[b.t[k]["on"]].mean()) for b in books))
        rows, locked = judge(books)
        for r in rows[:4] + locked:
            print("PASS" if r["passed"] else "miss", json.dumps(r, default=lambda v: round(float(v), 2))[:1500])
        print("teams", len(rows), "locked", [r["team"] for r in locked])
        single = {f"{k[0]} {k[1]}": [dict(pay=C.pay(b.line(k)), double=C.pay(b.line(k, times=2)), years=years(b.days, b.line(k))) for b in books] for k in books[0].t}
        FOUND.write_text(json.dumps(dict(players=single, teams=rows, locked=locked), indent=1, default=float) + "\n")
    if a.luck:
        hits = 0
        for seed in range(*a.luck):
            rng = np.random.default_rng(1000 + seed)
            for b in books:
                for p, ns in PLAYERS.items():
                    way = rng.choice([-1., 1.], len(b.x))
                    for n in ns:                                       # neighbours share the same fake directions; costs left out, so luck gets a fair chance
                        t = b.t[p, n]
                        t["way"] = way
                        t["late"] = np.where(way > 0, t["up"], t["down"])
            keep = dict(COST)
            COST.update({k: 0 for k in COST})
            hits += bool(judge(books)[1])
            COST.update(keep)
        print("luck seeds", a.luck, "searches that locked something:", hits, "of", a.luck[1] - a.luck[0])
    if a.check:
        if CHECKED.exists():
            raise SystemExit("The kept-aside years were already opened. No second look.")
        locked = json.loads(FOUND.read_text())["locked"]
        if not locked:
            raise SystemExit("Nothing is locked, so the kept-aside years stay closed.")
        b = Book(Days(a.bars, NEW[1]), NEW)
        z = np.load(a.bot)
        bot = pd.Series(z["v"], z["d"]).groupby(level=0).last()
        bot.index = pd.to_datetime(bot.index, unit="D")
        bot = bot.reindex(b.days).ffill().pct_change().fillna(0).to_numpy()
        out = []
        for q in locked:
            r, x = look(b, q["team"]), b.team([(p, PLAYERS[p][0]) for p in q["team"]])
            r.update(with_bot=float(np.corrcoef(x, bot)[0, 1]), bot_pay=C.pay(bot), both_pay=C.pay(x / x.std() + bot / bot.std()), bot_growth=C.fit(bot)[0])
            c = {}
            if q["helper"]:
                c.update(pay=r["pay"] >= .7, double=r["double"] >= .5, own_way=max(abs(r["like"]), abs(r["with_bot"])) <= .3, helps_the_bot=r["both_pay"] > r["bot_pay"])
            if q["star"]:
                c.update(growth=r["growth"] >= 1.1 * r["hold"], ahead_double=r["growth_double"] > r["hold"])
            c.update(late=r["late"] >= .35, years=r["good"] >= 60, beats=r["beats"] >= 90)
            r.update(team=q["team"], checks={k: bool(v) for k, v in c.items()}, passed=bool(all(c.values())), counts=bool(r["growth"] >= 1.1 * r["bot_growth"] and abs(r["with_bot"]) <= .6))
            print("PASS" if r["passed"] else "miss", r)
            out.append(r)
        CHECKED.write_text(json.dumps(dict(opened="2026-12-26", rows=out), indent=1, default=float) + "\n")


if __name__ == "__main__":
    main()
