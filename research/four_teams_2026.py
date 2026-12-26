"""The one check of the four teams on 2026. Plan: results/plans/2026-12-26_Four_teams_2026_check_plan.md

Plain English: 2026 is a sealed exam. This opens it once for the four locked teams and for nothing else: the other two runners of the paper race are not worked out.
Prices, rules, costs and sizes are those of the paper race (research/paper_race_run.py). --rehearse does the same sums on 2020 to 2025, to show how often a good or a
worthless team would pass such a short exam.

Usage:  python research/four_teams_2026.py --out /tmp/replay --rehearse
        python research/four_teams_2026.py --out /tmp/r26/x --open-2026                          (once; refuses if the result file exists)
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

import paper_race_run as P

TEAMS = ("first team + helper", "team A", "team B + helper", "team C")
FILE = P.ROOT / "results" / "2026-12-26_Four_teams_2026.json"
LAST, DAYS, BLOCK = "2026-11", 327, 20                               # 1 January to 23 November: the last week of the files is held back, as in the race


def judge(B, rows, full=False):
    """The bar of the plan for each team on these days. B holds the normal book and the one with double costs."""
    import team_round4 as U
    import team_round5 as V
    out, line = {}, {}
    for k, b in B.items():
        b.rows, b.dates = rows, pd.to_datetime(b.days[rows], unit="D")
        line[k] = b.yardsticks()
    b = B[1]
    at = lambda k, n, d: float(np.interp(d, V.GRID, line[k][n]))  # noqa: E731
    for name in TEAMS:
        r = P.LOCK["runners"][name]
        t = tuple(r["members"])
        (g, d), (g2, d2) = b.growth([t])[0], B[2].growth([t])[0]
        v = np.empty(len(rows))
        U.run(r["size"], b.idx(t), *b.arr, rows, v)
        drop = 100 * float((1 - v / np.maximum.accumulate(np.r_[1, v])[1:]).max())
        ok = dict(makes_money=v[-1] > 1, beats_bot=g >= 1.1 * at(1, "bot", d) and g > 0, beats_bitcoin=g > at(1, "hold Bitcoin", d), beats_nasdaq=g > at(1, "hold Nasdaq", d), double_costs=g2 > at(2, "bot", d2))
        out[name] = dict(passed=all(ok.values()), checks={k: bool(x) for k, x in ok.items()}, growth_pct=g, drop_pct=d, bot=at(1, "bot", d), bitcoin=at(1, "hold Bitcoin", d), nasdaq=at(1, "hold Nasdaq", d), double=g2, bot_double=at(2, "bot", d2),
                         locked_size_total_pct=100 * (v[-1] - 1), locked_size_drop_pct=drop, dropped_too_far=drop > r["out_at_any_time_drop_pct"])
        if full:
            x, own = np.diff(np.log(np.r_[1, v])), {}
            iv, _, on, q, cost, *_ = b.arr
            for m in t:
                j = b.cols.index(m)
                own[m] = 100 * float((q[rows, j] * on[rows, j]).sum())
            y = pd.Series(v, b.dates)
            out[name].update(player_sum_pct=own, with_bot=float(np.corrcoef(x, b.curve(("BOT",))[1])[0, 1]), with_bitcoin=float(np.corrcoef(x, b.curve(("BTC",))[1])[0, 1]),
                             months={str(k): round(100 * float(z), 1) for k, z in (y.groupby(y.index.to_period("M")).last().pipe(lambda s: s / s.shift().fillna(1) - 1)).items()})
    if full:
        n = {c: q for c, q in zip(("BTC", "QQQ"), (b.arr[3][rows, b.cols.index(c)] for c in ("BTC", "QQQ")))}
        out["plain holding"] = {c: dict(total_pct=100 * float((1 + x).prod() - 1), drop_pct=100 * float((1 - (1 + x).cumprod() / np.maximum.accumulate(np.r_[1, (1 + x).cumprod()])[1:]).max())) for c, x in n.items()}
        s = np.empty(len(rows))
        for size, key in ((1.0, "bot at its own backtest size"),):
            dd = U.run(size, b.idx(("BOT",)), *b.arr, rows, s)
            out[key] = dict(total_pct=100 * (s[-1] - 1), drop_pct=100 * float(dd))
    return out


def rehearse(out, runs=300):
    B = {k: P.book(out, "2020-07-01", "2025-12", k) for k in (1, 2)}
    rows = B[1].rows.copy()
    dates = pd.to_datetime(B[1].days[rows], unit="D")
    for y in range(2021, 2026):
        r = judge(B, rows[(dates >= f"{y}-01-01") & (dates <= f"{y}-11-23")])
        print(y, {k: (v["passed"], [c for c, x in v["checks"].items() if not x], round(v["growth_pct"], 1), round(v["bot"], 1), round(v["bitcoin"], 1), round(v["nasdaq"], 1)) for k, v in r.items()}, flush=True)
    real = {k: b.arr for k, b in B.items()}

    def share(label):
        rng, hits = np.random.default_rng(7), []
        for _ in range(runs):
            d = (rng.integers(0, len(rows) - BLOCK, DAYS // BLOCK + 1)[:, None] + np.arange(BLOCK)).ravel()[:DAYS]
            r = judge(B, rows[d])
            hits.append([r[t]["passed"] for t in TEAMS] + [r[t]["dropped_too_far"] for t in TEAMS])
        h = np.array(hits)
        print(label, "| passes %", dict(zip(TEAMS, (100 * h[:, :4].mean(axis=0)).round(1))), "at least one", round(100 * h[:, :4].any(axis=1).mean(), 1), "all four", round(100 * h[:, :4].all(axis=1).mean(), 1), "| dropped too far %", (100 * h[:, 4:].mean(axis=0)).round(1), flush=True)

    share("teams as good as 2020-2025")
    for k, b in B.items():                                            # every player earns nothing on average; the bot and holding keep what they earned
        iv, have, on, r, cost, kind, caps = real[k]
        r = r.copy()
        for j, c in enumerate(b.cols):
            if c not in ("BOT", "BTC", "QQQ"):
                m = on[rows, j] > 0
                r[rows[m], j] -= r[rows[m], j].mean()
        b.arr = (iv, have, on, r, cost, kind, caps)
    share("teams that earn nothing")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--rehearse", action="store_true")
    ap.add_argument("--open-2026", action="store_true")
    a = ap.parse_args()
    if a.rehearse:
        rehearse(a.out)
    if a.open_2026:
        if FILE.exists():
            raise SystemExit(f"Already opened: {FILE.name}. There is no second look.")
        P.complete(a.out, LAST)
        B = {k: P.book(a.out, "2026-01-01", LAST, k) for k in (1, 2)}
        rows = B[1].rows[:-P.HOLD_BACK]
        assert len(rows) == DAYS, len(rows)
        r = judge(B, rows, full=True)
        FILE.write_text(json.dumps(dict(days=[str(B[1].dates[0].date()), str(B[1].dates[-1].date())], teams=r), indent=1, default=float))
        print(json.dumps(r, indent=1, default=float))


if __name__ == "__main__":
    main()
