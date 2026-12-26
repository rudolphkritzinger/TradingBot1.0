"""All runners of the paper race side by side on July 2020 to 2025, at the same worst drop, plus team C without its fees (the version for the demo account).

Plain English: a ranking of what already exists, not a test. Every year here was seen before, and most teams were chosen on it. 2026 is not read.
Everything is counted above cash: money that sits in the fund or idle gets no interest here, so that teams and fund mixes are compared alike.

Usage:  python research/rank_teams.py --out /tmp/replay        (prices from: paper_race_run.py --out /tmp/replay --until 2025-12 --fetch)
"""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

import paper_race_run as P                                            # also puts backtests/ on the path
import team_round3 as T3
import team_round4 as U
import two_stretch as T

ROOT = Path(__file__).resolve().parents[1]
START, UNTIL, SPLIT, RUNS, BLOCK = "2020-07-01", "2025-12", "2023-01-01", 1000, 60
DEMO = "team C without fees"
ap = argparse.ArgumentParser()
ap.add_argument("--out", type=Path, required=True)
a = ap.parse_args()


def table(times):
    b = P.book(a.out, START, UNTIL, times)
    c = P.LOCK["runners"]["team C"]
    P.LOCK["runners"][DEMO] = {**c, "members": [m for m in c["members"] if m not in ("carry", "altfees")]}
    x = P.results(b)
    del P.LOCK["runners"][DEMO]
    days = (x.index - pd.Timestamp("1970-01-01")).days
    cash = T3.close(T3.load(a.out / "sealed", "BIL"), range(days[0], days[-1] + 1)).pct_change().fillna(0).to_numpy()
    fund = b.fund.reindex(x.index).fillna(0).to_numpy()
    if times > 1:                                                     # the fund mixes use the bot at normal costs in the race program, so put the dearer one in
        z = np.load(a.out / "bot_2.npz")
        dear = pd.Series(z["v"], pd.to_datetime(z["d"], unit="D")).groupby(level=0).last().pct_change().reindex(x.index).fillna(0)
        for n, r in P.LOCK["runners"].items():
            if "bot_size" in r:
                x[n] = fund + r["bot_size"] * dear
    for n, r in P.LOCK["runners"].items():
        if "bot_size" in r or "sizes" in r:
            x[n] -= cash
    x["Bitcoin bot alone"] = b.bot.reindex(x.index).fillna(0) if times == 1 else dear
    x["hold the Nasdaq fund"] = fund - cash
    x["hold Bitcoin"] = b.arr[3][b.rows, b.cols.index("BTC")][:len(x)]
    return x


def plain(y):
    v = np.r_[1, np.cumprod(1 + y)]
    return 100 * (v[-1] ** (365.25 / len(y)) - 1), 100 * float((1 - v / np.maximum.accumulate(v)).max())


x, dear = table(1), table(2)
late = x.index >= SPLIT
rows = {}
for n in x:
    y = x[n].to_numpy()
    g, d = plain(y)
    rows[n] = dict(growth=T.fit(y)[0], first=T.fit(y[~late])[0], second=T.fit(y[late])[0], double=T.fit(dear[n].to_numpy())[0], pay=T.pay(y), plain=g, drop=d, with_bot=float(np.corrcoef(y, x["Bitcoin bot alone"])[0, 1]),
                   years={int(k): round(100 * float((1 + v).prod() - 1), 1) for k, v in x[n].groupby(x.index.year)})
names = [n for n in x if n not in ("Bitcoin bot alone", "hold the Nasdaq fund", "hold Bitcoin")]
rng, top, ahead = np.random.default_rng(1), dict.fromkeys(names, 0), dict.fromkeys(names, 0)
z = x.to_numpy()
for _ in range(RUNS):                                                 # the same reshuffled days for everybody
    i = (rng.integers(0, len(z), (len(z) // BLOCK + 1, 1)) + np.arange(BLOCK)).ravel()[:len(z)] % len(z)
    s = {n: T.fit(z[i, x.columns.get_loc(n)])[0] for n in names + ["Bitcoin bot alone"]}
    top[max(names, key=s.get)] += 100 / RUNS
    for n in names:
        ahead[n] += 100 / RUNS * (s[n] > s["Bitcoin bot alone"])
for n in names:
    rows[n].update(best_pct=top[n], ahead_of_bot_pct=ahead[n])
order = sorted(rows, key=lambda n: -rows[n]["growth"])
print(x.index[0].date(), x.index[-1].date())
for n in order:
    r = rows[n]
    print("%-22s %5.1f | %5.1f %5.1f | double %5.1f | pay %.2f | plain %5.1f drop %4.1f | with bot %.2f | best %4.0f ahead %4.0f |" % (n, r["growth"], r["first"], r["second"], r["double"], r["pay"], r["plain"], r["drop"], r["with_bot"], r.get("best_pct", 0), r.get("ahead_of_bot_pct", 0)), r["years"])
print(x[names].corr().round(2).to_string())
(ROOT / "results" / "2026-12-26_Team_ranking.json").write_text(json.dumps(dict(days=[str(x.index[0].date()), str(x.index[-1].date())], rows={n: rows[n] for n in order}), indent=1, default=float) + "\n")
