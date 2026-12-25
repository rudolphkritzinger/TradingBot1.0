"""Search round 13: the helper of round 12 joins the teams we have. Plan: results/plans/2026-12-25_Search_Round13_plan.md

Plain English: eight teams written down in advance, no search. Each is compared with the Bitcoin bot, with holding and with the same team without the helper, always at the
same worst drop, in two stretches of years. Neither stretch is unseen, so a pass only earns a place in the paper race on new prices.

Usage:  python backtests/team_round13.py --perps /tmp/perps --long /tmp/long --data /tmp/s1 --coins /tmp/coins --exness /mnt/project-files --test | --run
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

import coin_round12 as C
import team_round3 as T
import team_round4 as U
import team_round5 as V

OUT = Path(__file__).resolve().parents[1] / "results" / "2026-12-25_Search_Round13.json"
PLAN = "results/plans/2026-12-25_Search_Round13_plan.md"
HELP = tuple(json.loads(C.FOUND.read_text())["locked"][0]["team"])
V.NAMES["helper"] = "helper"
TEAMS = {"1 first team": V.TEAMS_BEFORE[0], "2 team A": V.TEAMS_BEFORE[1], "3 team B": V.TEAMS_BEFORE[2], "4 team C": V.TEAMS_BEFORE[3], "5 one of each, Bitcoin bot": ("bot", "altfees", "nasdaq", "bonds"),
         "6 one of each, ETH bot": ("eth", "carry", "nasdaq", "goldtrend"), "7 no bot": ("carry", "altfees", "nasdaq", "bonds"), "8 no bot, more players": ("carry", "altfees", "nasdaq", "bonds", "coinhold", "goldtrend")}
SPANS = dict(old=("practice", "2020-07-01", T.CUT, 80), new=("sealed", T.CUT, T.END, 90))
U.COST["helper"] = 0                                              # its costs are already in its daily results
V_POOL, LINES = V.pool, {}


def helper(a, end, times):
    """The locked team of round 12 as one player, per dollar of all positions together (half a dollar on each side)."""
    last = str((pd.Timestamp(end) - pd.Timedelta(days=1)).date())
    if last not in LINES:
        LINES[last] = C.Coins(a, ("2020-04-01", last))
    L = {p: LINES[last].line(p, C.PLAYERS[p][1][0], times)[0] for p in HELP}
    return pd.Series(C.team(L, HELP)(1.0), L[HELP[0]].index) / 2


def pool(a, folder, end, times=1, fee_share=1.0):
    days, R, on, ent = V_POOL(a, folder, end, times, fee_share)
    h = helper(a, end, times).reindex(days)
    _, R4, on4, ent4 = V.U_POOL(a, folder, end, times, fee_share)     # weekend gold is only in round 4's pool
    R, on, ent = R.assign(gold=R4.gold), on.assign(gold=on4.gold), {**ent, "gold": ent4["gold"]}
    R, on = R.assign(helper=h.fillna(0)), on.assign(helper=h.notna().astype(float))
    return days, R, on, {**ent, "helper": np.array([])}


V.pool = pool


def books(a, which):
    folder, start, end, _ = SPANS[which]
    keep, U.pool = U.pool, pool
    try:
        return {k: V.Book(a, a.data / folder, start, end, *x) for k, x in V.CASES.items()}
    finally:
        U.pool = keep


def judge(B, need):
    yard = {k: b.yardsticks() for k, b in B.items()}
    at = lambda k, n, d: float(np.interp(d, V.GRID, yard[k][n]))  # noqa: E731
    b = B["main"]
    five = b.growth([U.FIVE])[0][0]
    bot, eth = (b.curve((c,))[1] for c in ("BOT", "eth"))
    out = {}
    for name, t in TEAMS.items():
        full = t + ("helper",)
        r, x = b.curve(full)
        g = {k: B[k].growth([full])[0] for k in ("double", "half_fee")}
        d, p, lean = r["drop_pct"], b.reshuffled(full), [float(np.corrcoef(x, y)[0, 1]) for y in (bot, eth)]
        less = b.growth([t])[0]
        hold = max(at("main", "hold Bitcoin", d), at("main", "hold Nasdaq", d))
        ok = dict(beats_bot=r["growth_pct"] >= 1.1 * at("main", "bot", d), beats_holding=r["growth_pct"] > hold, double_costs=g["double"][0] > at("double", "bot", g["double"][1]), half_fees=g["half_fee"][0] > at("half_fee", "bot", g["half_fee"][1]),
                  reshuffled=p >= need, as_good_as_first=r["growth_pct"] >= .9 * five)
        if int(name[0]) <= 4:
            ok["helper_helps"] = r["growth_pct"] > less[0]
        else:
            ok["leans_little"] = max(lean) <= .60
        out[name] = dict(**r, bot=at("main", "bot", d), hold=hold, double=g["double"][0], half_fee=g["half_fee"][0], reshuffled=p, with_bot=lean[0], with_eth_bot=lean[1], without_helper=less[0], without_helper_drop=less[1], checks={k: bool(v) for k, v in ok.items()})
    return five, out


def fakes(B, n=200):
    """Gain from adding a helper that earns nothing, per team and stretch."""
    F, full = {}, [t + ("helper",) for t in TEAMS.values()]
    for w, X in B.items():
        b = X["main"]
        iv, have, on, r, cost, kind, caps = b.arr
        j = b.cols.index("helper")
        live = np.flatnonzero(on[:, j] > 0)
        base, x = b.growth(list(TEAMS.values()))[:, 0], r[live, j].copy()
        gain = []
        for s in range(n + 1):
            q = r.copy()
            if s:
                q[live, j] = np.roll(x - x.mean(), int(np.random.default_rng(s).integers(60, len(x) - 60)))
            v2 = b.arr
            b.arr = (iv, have, on, q, cost, kind, caps)
            gain.append(b.growth(full)[:, 0] - base)
            b.arr = v2
        F[w] = np.array(gain)
    worse = np.minimum(F["old"], F["new"])
    return {t: dict(real=float(worse[0, i]), fakes_as_good_pct=float(100 * (worse[1:, i] >= worse[0, i]).mean()), fakes_helping_both_pct=float(100 * (worse[1:, i] > 0).mean())) for i, t in enumerate(TEAMS)}


def main():
    ap = argparse.ArgumentParser()
    for k in ("perps", "long", "data", "coins", "exness"):
        ap.add_argument(f"--{k}", type=Path, required=True)
    for k in ("test", "run"):
        ap.add_argument(f"--{k}", action="store_true")
    a = ap.parse_args()
    if a.test:
        x, y = helper(a, T.CUT, 1), helper(a, "2022-01-01", 1)
        print("hiding 2022 changes the helper before it by at most", float((x.reindex(y.index) - y).abs().max()))
        z = C.Coins(a, C.OLD)
        L = {p: z.line(p, C.PLAYERS[p][1][0])[0] for p in HELP}
        print("same helper as in round 12:", float(np.abs(C.team(L, HELP)(1.0) / 2 - x.to_numpy()).max()))
        b = books(a, "old")["main"]
        j = b.cols.index("helper")
        print("members sized on every day:", {m: bool(b.arr[1][b.rows][:, b.cols.index(m)].all()) for m in sorted({m for t in TEAMS.values() for m in t} | {"helper"})}, "kind of helper", int(b.arr[5][j]))
    if a.run:
        B = {w: books(a, w) for w in SPANS}
        S = {w: judge(B[w], SPANS[w][3]) for w in SPANS}
        L = fakes(B)
        rows = {}
        for t, base in TEAMS.items():
            miss = [f"{w}: {k}" for w in SPANS for k, v in S[w][1][t]["checks"].items() if not v] + ([] if L[t]["fakes_as_good_pct"] < 10 else ["luck"])
            rows[t] = dict(team=list(base) + ["helper"], passed=not miss, misses=miss, luck=L[t], **{w: S[w][1][t] for w in SPANS})
            print("PASS" if not miss else "miss", t, miss, "| luck", {k: round(v, 1) for k, v in L[t].items()})
            for w in SPANS:
                print("   ", w, {k: (round(v, 2) if isinstance(v, float) else v) for k, v in S[w][1][t].items() if k != "checks"})
        print("first team without helper:", {w: round(float(S[w][0]), 1) for w in SPANS})
        OUT.write_text(json.dumps(dict(plan=PLAN, first_team={w: float(S[w][0]) for w in SPANS}, teams=rows), indent=1, default=float) + "\n")


if __name__ == "__main__":
    main()
