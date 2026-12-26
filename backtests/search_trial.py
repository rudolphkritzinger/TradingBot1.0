"""Tries the search method out on made-up prices, where we know if an edge is hidden. Meaning: docs/search-scorecard.md

Plain English: like testing a metal detector in your own garden. We bury a coin, or nothing, and count how often the detector beeps. No real price is used.

Each trial is one whole round, judged by the lines of backtests/two_stretch.py for a helper: five unrelated ideas with three settings each, teams of up to four, two old
stretches, at most three locked, one check. In some trials one idea truly earns. "Found" = a locked team that holds the real idea passes its check. "Fooled" = a team passes
although no idea earns anything.
Simplified: the days are independent with fat tails, neighbouring settings move together at 0.9, one step late keeps 80% of the edge, doubling the costs takes 0.15 off the gain for the
risk, and "beats 90% of random copies" is worked out with a formula instead of 300 copies.

Usage:  python backtests/search_trial.py
"""
import argparse
import itertools
import json
from pathlib import Path

import numpy as np

import two_stretch as T

OUT = Path(__file__).resolve().parents[1] / "results" / "2026-12-26_Search_Trial.json"
YEAR, IDEAS, ALIKE, LATE, COST = 365, 5, .9, .8, .15
SHAPES = {"short: 2.5 + 2.5 years, check 3": (2.5, 2.5, 3.), "medium: 5 + 5 years, check 7": (5., 5., 7.), "long: 10 + 10 years, check 14": (10., 10., 14.)}
TEAMS = [t for m in range(1, 5) for t in itertools.combinations(range(IDEAS), m)]


def stretch(rng, years, true):
    """Means, covariances and yearly sums of 5 ideas x 3 settings on one stretch; `true` = real gain for the risk per idea."""
    n = int(years * YEAR)
    z = rng.standard_t(4, (n, IDEAS, 4)) / 2 ** .5
    s = ALIKE ** .5 * z[:, :, :1] + (1 - ALIKE) ** .5 * z[:, :, 1:]
    s = (s + np.asarray(true)[None, :, None] / YEAR ** .5).reshape(n, -1)
    cut = np.array_split(np.arange(n), max(1, round(years)))
    return s.mean(0), np.cov(s.T), np.array([s[c].sum(0) for c in cut]), years


def pay(st, w, true, late=False, cost=0.):
    """Gain for the risk of a team with weights w. Late and double costs only lower the average."""
    m, c, _, _ = st
    m = m - (1 - LATE) * np.repeat(true, 3) / YEAR ** .5 * late - cost / YEAR ** .5
    return float(w @ m / (w @ c @ w) ** .5 * YEAR ** .5)


def weights(team, change=None):
    w = np.zeros(IDEAS * 3)
    for p in team:
        w[3 * p + (change[1] if change and change[0] == p else 0)] = 1
    return w


def years_up(st, w):
    return 100 * float((st[2] @ w > 0).mean())


def trial(rng, shape, real, kept, bar=T.HELPER, beats=1.2816):
    """One round. `real` = gain for the risk of idea 0 on old prices, `kept` = share of it left in the check. Returns (locked anything, passed with the real idea, passed at all)."""
    true = np.r_[real, np.zeros(IDEAS - 1)]
    S = [stretch(rng, y, true) for y in shape[:2]]
    rows = []
    for t in TEAMS:
        w = weights(t)
        q = [pay(s, w, true) for s in S]
        if min(q) < max(bar["pay"], 0) or np.mean(q) < bar["average"] or any(v < beats / s[3] ** .5 for v, s in zip(q, S)):
            continue
        if np.mean([pay(s, w, true, cost=COST) for s in S]) < bar["double"] or min(pay(s, w, true, late=True) for s in S) < .5 or min(years_up(s, w) for s in S) < 60:
            continue
        if np.mean([np.median([pay(s, weights(t, (p, v)), true) for p in t for v in (1, 2)]) for s in S]) < bar["near"]:
            continue
        rows.append((min(q), t))
    locked = []
    for _, t in sorted(rows, reverse=True):
        if len(locked) < 3 and all(len(set(t) ^ set(o)) >= 2 for o in locked):
            locked.append(t)
    if not locked:
        return False, False, False
    now = true * kept
    c = stretch(rng, shape[2], now)
    good = []
    for t in locked:
        w = weights(t)
        q = pay(c, w, now)
        if q >= max(T.CHECK["pay"], beats / c[3] ** .5) and pay(c, w, now, cost=COST) >= T.CHECK["double"] and pay(c, w, now, late=True) >= T.CHECK["late"] and years_up(c, w) >= 60:
            good.append(t)
    return True, any(0 in t for t in good) and real > 0, bool(good)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", type=int, default=500)
    a = ap.parse_args()
    out = {}
    for name, shape in SHAPES.items():
        for real, kept in ((0, 1), (.5, 1), (.7, 1), (1., 1), (1.5, 1), (1., .4), (1.5, .4)):
            rng = np.random.default_rng(int(100 * real + 10 * kept))
            h = np.array([trial(rng, shape, real, kept) for _ in range(a.runs)])
            out[f"{name} | real {real} | kept {kept}"] = dict(locked_pct=100 * h[:, 0].mean(), found_pct=100 * h[:, 1].mean(), passed_pct=100 * h[:, 2].mean())
            print(f"{name:36s} real {real:.1f}  left in the check {100 * kept:.0f}%  locks {100 * h[:, 0].mean():5.1f}%  found {100 * h[:, 1].mean():5.1f}%  any pass {100 * h[:, 2].mean():5.1f}%", flush=True)
    OUT.write_text(json.dumps(dict(runs=a.runs, results=out), indent=1) + "\n")


if __name__ == "__main__":
    main()
