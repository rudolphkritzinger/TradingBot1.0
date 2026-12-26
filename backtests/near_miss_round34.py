"""Search round 34: one team of the near misses of rounds 14 to 33. Plan: results/plans/2026-12-26_Search_Round34_plan.md

Plain English: several rounds ended with something that earned a little, but too little alone. If they earn at different times, together they are steadier. A rule written in
advance says which ones join, with exactly the settings they had, so nothing is picked or tuned here.

Usage:  python backtests/near_miss_round34.py --futures <pysystemtrade>/data/futures --shells /tmp/spac --preferred /tmp/pref --bot /tmp/s1/bot_1.npz --search | --check
"""
import argparse
import json
import pickle
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd

HERE, RESULTS = Path(__file__).resolve().parent, Path(__file__).resolve().parents[1] / "results"
FOUND, CHECKED = RESULTS / "2026-12-26_Search_Round34_practice.json", RESULTS / "2026-12-26_Search_Round34_check.json"
MEMBERS = dict(rebalance=("rebalance_round30", True, ("monthend2", "after2", "hedge2"), 1), shells=("shell_round32", False, ("ticket",), 2), preferred=("preferred_round33", False, ("cheap", "january"), 2))
SEARCH, CHECK = ("2012-01-01", "2020-12-31"), ("2021-01-01", "2025-12-31")
BAR = dict(pay=1.0, double=.7, late=.5, years=60, alike=.3)
CHECK_BAR = dict(pay=.7, double=.5, late=.35, years=60, alike=.3)


def member(name, folder, new):
    """One member's daily results, each round's program in its own process because they change each other's settings: as it was, at double costs, and one more day late."""
    module, refined, team, wait = MEMBERS[name]
    code = f"""
import sys; sys.path.insert(0, {str(HERE)!r}); sys.argv = ['x', '--futures', {str(folder)!r}] + (['--refined'] if {refined} else [])
import pickle; from pathlib import Path; import {module} as R
spans = [R.G.NEW] if {new} else [getattr(R, 'SECOND', None), R.G.OLD]
out = {{'normal': [], 'double': [], 'late': []}}
for span in filter(None, spans):
    M = R.G.Markets(Path({str(folder)!r}), span)
    for k, (times, wait) in dict(normal=(1, {wait}), double=(2, {wait}), late=(1, {wait + 1})).items():
        out[k].append(R.G.team({{p: M.line(p, R.G.PLAYERS[p][2][0], times, wait)[0] for p in {team}}}, list({team})))
import pandas as pd
pickle.dump({{k: pd.concat(v) for k, v in out.items()}}, open(sys.stdin.read().strip(), 'wb'))
"""
    with tempfile.TemporaryDirectory() as d:
        f = Path(d) / "x.pkl"
        subprocess.run([sys.executable, "-W", "ignore", "-c", code], input=str(f), text=True, check=True)
        return pickle.loads(f.read_bytes())


def together(parts, span):
    """Equal risk: each month every member that is live gets money by the calmness of its past year. No money moves on days when fewer than two are live."""
    R = pd.concat(parts, axis=1).sort_index()
    live = pd.DataFrame({c: (R.index >= R[c].first_valid_index()) & (R.index <= R[c].last_valid_index()) for c in R}, R.index)
    v = (1 / R.rolling(252, min_periods=60).std().shift(1)).replace(np.inf, np.nan)
    v = v.where(pd.Series(R.index.month, R.index).diff() != 0).ffill().where(live).fillna(0)
    v = v.where((v > 0).sum(axis=1) >= 2, 0)
    x = (R.fillna(0) * v.div(v.sum(axis=1).replace(0, 1), axis=0)).sum(axis=1)[span[0]:span[1]]
    return x[x.ne(0).cummax()], R


def pay(x):
    return float(x.mean() / x.std() * 252 ** .5)


def look(parts, span, sp, bar):
    x, R = together({k: v["normal"] for k, v in parts.items()}, span)
    r = dict(first_day=str(x.index[0].date()), pay=pay(x), double=pay(together({k: v["double"] for k, v in parts.items()}, span)[0]), late=pay(together({k: v["late"] for k, v in parts.items()}, span)[0]),
             with_sp=float(x.corr(sp.reindex(x.index).fillna(0))), years={int(y): round(100 * float(g.sum()), 1) for y, g in x.groupby(x.index.year)},
             members={k: pay(v["normal"][x.index[0]:span[1]].dropna()) for k, v in parts.items()}, alike=R[x.index[0]:span[1]].resample("W").sum(min_count=1).corr().round(2).replace(np.nan, None).to_dict())
    r["good_years"] = 100 * float(np.mean([v > 0 for v in r["years"].values()]))
    r["checks"] = dict(pay=r["pay"] >= bar["pay"], double=r["double"] >= bar["double"], late=r["late"] >= bar["late"], years=r["good_years"] >= bar["years"], own_way=r["with_sp"] <= bar["alike"])
    return r, x


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    for k in ("futures", "shells", "preferred", "bot"):
        ap.add_argument(f"--{k}", required=True, type=Path)
    ap.add_argument("--search", action="store_true")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    folder = dict(rebalance=a.futures, shells=a.shells, preferred=a.preferred)
    parts = {k: member(k, folder[k], False) for k in MEMBERS}
    old = pd.read_pickle(a.preferred / "old_close.pkl")[["SPY"]].pct_change()
    new = pd.read_pickle(a.preferred / "new_close.pkl")[["SPY"]].pct_change()
    sp = pd.concat([old[:"2015"], new["2016":]]).SPY
    if a.search:
        r, x = look(parts, SEARCH, sp, BAR)
        rng, lucky = np.random.default_rng(34), 0
        for _ in range(400):                                          # members that earn nothing, in shuffled blocks of 21 days
            fake = {}
            for k, v in parts.items():
                z = (v["normal"] - v["normal"].mean()).to_numpy()
                b = rng.integers(0, max(len(z) - 21, 1), len(z) // 21 + 1)
                fake[k] = pd.Series(np.concatenate([z[i:i + 21] for i in b])[:len(z)], v["normal"].index)
            lucky += pay(together(fake, SEARCH)[0]) >= BAR["pay"]
        r.update(locked=bool(all(r["checks"].values())), lucky_in_400=int(lucky))
        FOUND.write_text(json.dumps(r, indent=1, default=float))
        print(json.dumps(r, indent=1, default=float))
    if a.check:
        if not json.loads(FOUND.read_text())["locked"] or CHECKED.exists():
            sys.exit("Not locked, or already opened once.")
        late = {k: member(k, folder[k], True) for k in MEMBERS}
        joined = {k: {m: pd.concat([parts[k][m], late[k][m]]) for m in late[k]} for k in MEMBERS}
        r, x = look(joined, CHECK, sp, CHECK_BAR)
        z = np.load(a.bot)
        b = pd.Series(z["v"], z["d"]).groupby(level=0).last()
        b.index = pd.to_datetime(b.index, unit="D")
        bot = b.reindex(x.index).ffill().pct_change().fillna(0)
        r.update(with_bot=float(x.corr(bot)), bot_pay=pay(bot), both_pay=pay(bot / bot.std() + x / x.std()))
        r["checks"].update(own_way=max(r["with_sp"], r["with_bot"]) <= CHECK_BAR["alike"], helps_the_bot=r["both_pay"] > r["bot_pay"])
        r["passed"] = all(r["checks"].values())
        CHECKED.write_text(json.dumps(r, indent=1, default=float))
        print(json.dumps(r, indent=1, default=float))
