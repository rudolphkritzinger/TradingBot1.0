"""Search round 55: a volume knob for the teams. Plan: results/plans/2026-12-26_Search_Round55_plan.md

Plain English: every player of a team stays on. Once a month a player that has been wilder than usual gets a bit less money, and one that has done well lately a bit more. Never less than
half and never more than one and a half times its normal share.

Usage:  python backtests/knob_round55.py --out /tmp/replay --test | --run       (prices: research/paper_race_run.py --out /tmp/replay --until 2025-12 --fetch)
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "research"))
import paper_race_run as P  # noqa: E402
import team_round4 as U  # noqa: E402

OUT = ROOT / "results" / "2026-12-26_Search_Round55.json"
TEAMS = {n: tuple(P.LOCK["runners"][n]["members"]) for n in ("first team + helper", "team A", "team B + helper", "team C", "no coin bot")}
TEAMS["team C without fees"] = ("bot", "eth", "dips")
SPANS = dict(old=("2020-07-01", "2022-12-31"), new=("2023-01-01", "2025-12-24"))
WILD, LATELY = (60, 30, 120), (180, 90, 365)                          # look back in days, main setting first
LOW, HIGH, RUNS, BLOCK = .5, 1.5, 300, 60
RESIZE = dict(coinhold=.0010, altfees=.0020, helper=.0015)            # round 4 charges these players for their own trading only; here every change of size costs money, in both versions


def knob(b, kind, back):
    """The multiplier of every player on every day: set on the first of a month from results up to the day before, 1 while there is too little history."""
    r, on = pd.DataFrame(b.arr[3], columns=b.cols), pd.DataFrame(b.arr[2], columns=b.cols)
    x = r * on
    first = np.asarray(pd.to_datetime(b.days, unit="D").day == 1)
    if kind == "wild":
        m = x.rolling(365, min_periods=60).std() / x.rolling(back, min_periods=30).std().replace(0, np.nan)
    else:
        m = 1 + .25 * (x.rolling(back, min_periods=60).mean() / x.rolling(back, min_periods=60).std().replace(0, np.nan) * 365 ** .5).clip(-2, 2)
    m = m.shift(1).clip(LOW, HIGH).fillna(1)
    return m.where(np.repeat(first[:, None], m.shape[1], 1)).ffill().fillna(1).to_numpy()


def both(b, w, g):
    return np.clip(knob(b, "wild", w) * knob(b, "lately", g), LOW, HIGH)


def growth(b, team, m, rows, order=None):
    """Growth a year at a 20% worst drop, with every share multiplied by m."""
    arr = (b.arr[0] * m,) + b.arr[1:]
    out = np.empty(len(rows))
    return U.fit(b.idx(team), *arr, rows if order is None else rows[order], out)[0]


def equal_money(b, team):
    """No sizing at all: each player keeps the share it had on the first day of the stretch."""
    iv = b.arr[0].copy()
    for j in b.idx(team):
        k = b.rows[0] + np.argmax(iv[b.rows[0]:, j] > 0)
        iv[:, j] = np.where(iv[:, j] > 0, iv[k, j], 0)
    return np.divide(iv, b.arr[0], out=np.zeros_like(iv), where=b.arr[0] > 0)


def book(out, times, span):
    b = P.book(out, span[0], "2025-12", times)
    cost = b.arr[4].copy()
    for n, c in RESIZE.items():
        cost[b.cols.index(n)] = c * times
    b.arr = b.arr[:4] + (cost,) + b.arr[5:]
    b.rows = b.rows[:np.searchsorted(b.dates, pd.Timestamp(span[1]), "right")]
    return b


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--test", action="store_true")
    ap.add_argument("--run", action="store_true")
    a = ap.parse_args()
    if a.test:
        b = book(a.out, 1, SPANS["old"])
        m = both(b, WILD[0], LATELY[0])
        cut = b.rows[400]
        keep = b.arr
        b.arr = keep[:3] + (np.where(np.arange(len(keep[3]))[:, None] < cut, keep[3], 0),) + keep[4:]
        assert np.allclose(both(b, WILD[0], LATELY[0])[:cut + 1], m[:cut + 1])     # wiping the future changes nothing
        ix = [b.cols.index(c) for c in ("bot", "eth", "carry", "dips", "helper", "nasdaq")]
        print("future hidden: same; usual size of the knob:", {b.cols[j]: [round(float(q), 2) for q in np.percentile(m[b.rows][:, j], [10, 50, 90])] for j in ix})
        return
    if not a.run:
        return
    V = {"less when wild": [lambda b, w=w: knob(b, "wild", w) for w in WILD], "more when doing well": [lambda b, g=g: knob(b, "lately", g) for g in LATELY],
         "both": [lambda b, w=w, g=g: both(b, w, g) for w, g in zip(WILD, LATELY)]}
    res = {}
    for s, span in SPANS.items():
        B, D = book(a.out, 1, span), book(a.out, 2, span)
        n = len(B.rows)
        rng = np.random.default_rng(1)
        shuffles = [(rng.integers(0, n, (n // BLOCK + 1, 1)) + np.arange(BLOCK)).ravel()[:n] % n for _ in range(RUNS)]
        one = np.ones_like(B.arr[0])
        base = {t: dict(now=growth(B, q, one, B.rows), double=growth(D, q, one, D.rows), equal=growth(B, q, equal_money(B, q), B.rows), shuffled=[growth(B, q, one, B.rows, o) for o in shuffles]) for t, q in TEAMS.items()}
        for v, f in V.items():
            M, late = [g(B) for g in f], None
            MD = f[0](D)
            first, last = B.rows[0], B.rows[-1]
            fake = []
            for _ in range(100):                                       # the same knob turned at the wrong time: every player's settings moved by its own random stretch
                z = M[0].copy()
                for j in range(z.shape[1]):
                    z[first:last + 1, j] = np.roll(M[0][first:last + 1, j], rng.integers(60, n - 60))
                fake.append(z)
            for t, q in TEAMS.items():
                g = growth(B, q, M[0], B.rows)
                res.setdefault(v, {}).setdefault(t, {})[s] = dict(
                    growth=g, now=base[t]["now"], equal=base[t]["equal"], times=g / base[t]["now"], near=[growth(B, q, m, B.rows) / base[t]["now"] for m in M[1:]], double=growth(D, q, MD, D.rows) / base[t]["double"],
                    ahead=100 * float(np.mean([growth(B, q, M[0], B.rows, o) > e for o, e in zip(shuffles, base[t]["shuffled"])])), beats=100 * float(np.mean([growth(B, q, z, B.rows) < g for z in fake])))
    summary = {}
    for v, teams in res.items():
        print("==", v)
        ok = {}
        for s in SPANS:
            r = [teams[t][s] for t in TEAMS]
            mid = lambda k: float(np.median([x[k] for x in r]))  # noqa: B023,E731
            near = [float(np.median([x["near"][i] for x in r])) for i in (0, 1)]
            c = dict(times=mid("times"), better=sum(x["times"] > 1 for x in r), near=near, double=mid("double"), ahead=mid("ahead"), beats=mid("beats"))
            c["good"] = bool(c["times"] >= 1.1 and c["better"] >= 5 and min(near) > 1 and c["double"] > 1 and c["ahead"] >= 80 and c["beats"] >= 95)
            ok[s] = c
            for t in TEAMS:
                x = teams[t][s]
                print("  %s %-20s now %.1f equal %.1f knob %.1f (x%.2f) near %.2f %.2f double %.2f ahead %.0f beats %.0f" % (s, t, x["now"], x["equal"], x["growth"], x["times"], *x["near"], x["double"], x["ahead"], x["beats"]))
            print("  ", s, c)
        summary[v] = dict(ok, passed=ok["old"]["good"] and ok["new"]["good"])
        print("PASS" if summary[v]["passed"] else "miss", v)
    OUT.write_text(json.dumps(dict(summary=summary, teams=res), indent=1, default=float) + "\n")


if __name__ == "__main__":
    main()
