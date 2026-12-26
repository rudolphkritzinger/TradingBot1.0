"""Judging shared by search rounds that test on two old stretches and then check once. Used from round 45 on.
From round 47 on, pass judge=judge_together: the two old stretches are judged as one (docs/search-scorecard.md). The check is unchanged.

A round gives a `Book` per stretch: days, x (the yardstick we compare with holding, daily), line(key, times, late) = daily result after costs,
and fake(rng, key) = the same trades with the skill taken out. PLAYERS maps a name to (main setting, neighbour, neighbour).
"""
import itertools
import json

import numpy as np
import pandas as pd

from futures_round14 import fit as fit261

YEAR, TRIES = 365, 300
HELPER = dict(pay=.7, average=1.0, double=.7, near=.8, like=.3)
CHECK = dict(pay=.7, double=.5, late=.35, like=.3)


def pay(x):
    return float(np.mean(x) / np.std(x) * YEAR ** .5) if np.std(x) > 0 else 0.0


def fit(x):
    g, d, k = fit261(x)
    return 100 * ((1 + g / 100) ** (YEAR / 261) - 1), d, min(k, 20)


def years(days, x):
    return {int(y): float(100 * (np.prod(1 + g) - 1)) for y, g in pd.Series(np.asarray(x), days).groupby(days.year)}


def team(b, keys, **k):
    """Equal risk: every player is scaled to the same usual day."""
    return sum(b.line(q, **k) / max(b.line(q).std(), 1e-9) for q in keys) * .01 / len(keys)


def look(b, names, players, fast=False):
    keys = [(p, players[p][0]) for p in names]
    x, x2 = team(b, keys), team(b, keys, times=2)
    r = dict(pay=pay(x), double=pay(x2), late=pay(team(b, keys, late=True)), growth=fit(x)[0], growth_double=fit(x2)[0], hold=fit(b.x)[0], hold_pay=pay(b.x), like=float(np.corrcoef(x, b.x)[0, 1]))
    r["near"] = float(np.median([pay(team(b, [(q, v if q == p else players[q][0]) for q in names])) for p in names for v in players[p][1:]]))
    r["years"] = years(b.days, x)
    r["good"] = float(100 * np.mean([v > 0 for v in r["years"].values()]))
    if not fast:
        rng = np.random.default_rng(0)
        r["beats"] = float(100 * np.mean([pay(sum(b.fake(rng, k) / max(b.line(k).std(), 1e-9) for k in keys)) < r["pay"] for _ in range(TRIES)]))
    return r


def judge(books, players, never=()):
    rows = []
    for m in range(1, min(4, len(players)) + 1):
        for names in itertools.combinations(players, m):
            if any(set(n) <= set(names) for n in never):
                continue
            q = [look(b, names, players, True) for b in books]
            av = lambda k: np.mean([r[k] for r in q])  # noqa: B023,E731
            helper = min(r["pay"] for r in q) >= HELPER["pay"] and av("pay") >= HELPER["average"] and av("double") >= HELPER["double"] and av("near") >= HELPER["near"] and max(abs(r["like"]) for r in q) <= HELPER["like"]
            star = all(r["pay"] >= .7 and r["growth"] >= max(10, 1.1 * r["hold"]) and r["growth_double"] > r["hold"] and r["near"] > r["hold_pay"] for r in q)
            ok = bool((helper or star) and min(r["late"] for r in q) >= .5 and min(r["good"] for r in q) >= 60)
            if ok:
                q = [look(b, names, players) for b in books]
                ok = min(r["beats"] for r in q) >= 90
            rows.append(dict(team=names, helper=bool(helper), star=bool(star), passed=ok, first=q[0], second=q[1], weakest=min(r["pay"] for r in q)))
    rows.sort(key=lambda r: -r["weakest"])
    locked = []
    for r in rows:
        if r["passed"] and len(locked) < 3 and all(len(set(r["team"]) ^ set(q["team"])) >= 2 for q in locked):
            locked.append(r)
    return rows, locked


class Joined:
    """Two old stretches seen as one (first change of the search method, docs/search-scorecard.md)."""
    def __init__(self, books):
        self.books, self.days, self.x = books, books[0].days.append(books[1].days), np.r_[books[0].x, books[1].x]

    def line(self, k, **a):
        return np.concatenate([b.line(k, **a) for b in self.books])

    def fake(self, rng, k):
        return np.concatenate([b.fake(rng, k) for b in self.books])


TOGETHER = dict(pay=.7, each=.3, sure=2.2, double=.5, late=.35, near=.8, like=.3, beats=95, most=2)


def judge_together(books, players, never=(), beats=None):
    """Used from round 47 on. The old years are judged as one long stretch, and neither half may be poor. The check on unseen years stays as it was."""
    j, rows = Joined(books), []
    need = max(TOGETHER["pay"], TOGETHER["sure"] / (len(j.days) / YEAR) ** .5)
    for m in range(1, min(4, len(players)) + 1):
        for names in itertools.combinations(players, m):
            if any(set(n) <= set(names) for n in never):
                continue
            r, q = look(j, names, players, True), [look(b, names, players, True) for b in books]
            weak = min(v["pay"] for v in q)
            helper = r["pay"] >= need and r["double"] >= TOGETHER["double"] and max(abs(v["like"]) for v in q) <= TOGETHER["like"]
            star = r["pay"] >= .7 and r["growth"] >= max(10, 1.1 * r["hold"]) and r["growth_double"] > r["hold"]
            ok = bool((helper or star) and weak >= TOGETHER["each"] and r["late"] >= TOGETHER["late"] and r["near"] >= TOGETHER["near"] * r["pay"] and r["good"] >= 60)
            if ok:
                r = look(j, names, players)
                ok = r["beats"] >= (beats or TOGETHER["beats"])
            rows.append(dict(team=names, helper=bool(helper), star=bool(star), passed=ok, whole=r, first=q[0], second=q[1], weakest=weak))
    rows.sort(key=lambda r: -r["whole"]["pay"])
    locked = []
    for r in rows:
        if r["passed"] and len(locked) < TOGETHER["most"] and all(len(set(r["team"]) ^ set(q["team"])) >= 2 for q in locked):
            locked.append(r)
    return rows, locked


def search(books, players, file, never=(), judge=judge):
    for k in [(p, n) for p in players for n in players[p]]:
        print(f"{k[0]:9s}{k[1]:4d}", " | ".join("pay %.2f, without costs %.2f, late %.2f" % (pay(b.line(k)), pay(b.line(k, times=0)), pay(b.line(k, late=True))) for b in books))
    rows, locked = judge(books, players, never)
    for r in rows[:3] + locked:
        print("PASS" if r["passed"] else "miss", json.dumps(r, default=lambda v: round(float(v), 2)))
    print("teams", len(rows), "locked", [r["team"] for r in locked])
    single = {f"{p} {n}": [dict(pay=pay(b.line((p, n))), free=pay(b.line((p, n), times=0)), double=pay(b.line((p, n), times=2)), years=years(b.days, b.line((p, n)))) for b in books] for p in players for n in players[p]}
    file.write_text(json.dumps(dict(players=single, teams=rows, locked=locked), indent=1, default=float) + "\n")


def luck(books, players, seeds, never=(), judge=judge):
    """The same search with players whose skill is taken out, without costs, so that luck gets a fair chance."""
    hits = 0
    for seed in range(*seeds):
        rng = np.random.default_rng(1000 + seed)
        fakes = [Fake(b, {(p, n): b.fake(rng, (p, players[p][0])) for p in players for n in players[p][:1]}, players) for b in books]
        hits += bool(judge(fakes, players, never)[1])
    print("luck seeds", seeds, "searches that locked something:", hits, "of", seeds[1] - seeds[0])


class Fake:
    def __init__(self, b, main, players):
        self.days, self.x, self.L, self.b = b.days, b.x, {k[0]: v for k, v in main.items()}, b

    def line(self, k, **_):
        return self.L[k[0]]                                            # neighbours, late and double costs all get the fake's own result: lenient on purpose

    def fake(self, rng, k):
        return self.b.fake(rng, k)


def check(b, players, found, checked, bot_file):
    if checked.exists():
        raise SystemExit("The kept-aside years were already opened. No second look.")
    locked = json.loads(found.read_text())["locked"]
    if not locked:
        raise SystemExit("Nothing is locked, so the kept-aside years stay closed.")
    z = np.load(bot_file)
    bot = pd.Series(z["v"], z["d"]).groupby(level=0).last()
    bot.index = pd.to_datetime(bot.index, unit="D")
    use = b.days >= "2018-07-01"
    bot = bot.reindex(b.days).ffill().pct_change().fillna(0).to_numpy()[use]
    out = []
    for q in locked:
        r, x = look(b, q["team"], players), team(b, [(p, players[p][0]) for p in q["team"]])[use]
        r.update(with_bot=float(np.corrcoef(x, bot)[0, 1]), bot_pay=pay(bot), both_pay=pay(x / x.std() + bot / bot.std()), bot_growth=fit(bot)[0])
        c = {}
        if q["helper"]:
            c.update(pay=r["pay"] >= CHECK["pay"], double=r["double"] >= CHECK["double"], own_way=max(abs(r["like"]), abs(r["with_bot"])) <= CHECK["like"], helps_the_bot=r["both_pay"] > r["bot_pay"])
        if q["star"]:
            c.update(growth=r["growth"] >= 1.1 * r["hold"], ahead_double=r["growth_double"] > r["hold"])
        c.update(late=r["late"] >= CHECK["late"], years=r["good"] >= 60, beats=r["beats"] >= 90)
        r.update(team=q["team"], checks={k: bool(v) for k, v in c.items()}, passed=bool(all(c.values())), counts=bool(r["growth"] >= 1.1 * r["bot_growth"] and abs(r["with_bot"]) <= .6))
        print("PASS" if r["passed"] else "miss", r)
        out.append(r)
    checked.write_text(json.dumps(dict(opened=str(pd.Timestamp.now().date()), rows=out), indent=1, default=float) + "\n")
