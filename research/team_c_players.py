"""What each player adds to team C: the team with and without it on July 2020 to 2025, at the same 20% worst drop.

Plain English: takes players out one at a time and looks at the growth that is left. A description of years already seen, not a test:
nothing is picked here, and 2026 is not read. Same prices, costs and yardstick as rank_teams.py, and checked against its numbers.

Usage:  python research/team_c_players.py --out /tmp/replay      (prices from: paper_race_run.py --out /tmp/replay --until 2025-12 --fetch)
"""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

import paper_race_run as P                                            # also puts backtests/ on the path
import team_round13 as R
import team_round5 as V
import two_stretch as T

ROOT = Path(__file__).resolve().parents[1]
ap = argparse.ArgumentParser()
ap.add_argument("--out", type=Path, required=True)
a = ap.parse_args()
C = P.LOCK["runners"]["team C"]
WITHOUT = {"all five": [], "without index dips": ["dips"], "without Bitcoin and ETH fees": ["carry"], "without other coins' fees": ["altfees"],
           "without both fees": ["carry", "altfees"], "Bitcoin and ETH bots only": ["carry", "altfees", "dips"]}


R.helper = lambda a, stop, times=1: pd.Series(dtype=float)          # team C has no helper, so its prices for hundreds of coins aren't needed


# Index dips earned less per trade on the years it had never been tested on (2000 to June 2018) than from July 2018 to 2025, where it was found.
# The same daily results, with the gain lowered to that share:
DIPS = json.loads((ROOT / "results/2026-12-26_IndexDips_v2.json").read_text())
FOUND = DIPS["report_5m_2016_2025"]["A as raced"]["from_july_2018"]["avg_r"]
SHARE = {"with index dips that earn nothing": 0.0, "with index dips as on 2000 to 2018": DIPS["A as raced"]["stats"]["avg_r"] / FOUND, "with index dips as on 2000 to 2018, nothing over weekends": DIPS["B as the bot trades"]["stats"]["avg_r"] / FOUND}
pool4 = V.U_POOL


def weaker(share):
    def pool(*args):
        days, r, on, ent = pool4(*args)
        d = pd.to_datetime(r.index, unit="D")
        x = r["dips"].copy()
        busy = (d >= "2020-07-01") & (d < "2026-01-01") & (x != 0)
        x[busy] -= (1 - share) * x[busy].mean()
        return days, r.assign(dips=x), on, ent
    return pool


def growth(times, dips=None):
    V.U_POOL = weaker(dips) if dips is not None else pool4
    b = P.book(a.out, "2020-07-01", "2025-12", times)
    P.LOCK["runners"] = {n: {**C, "members": [m for m in C["members"] if m not in w]} for n, w in WITHOUT.items()}
    x = P.results(b)
    late = x.index >= "2023-01-01"
    return {n: dict(growth=T.fit(x[n].to_numpy())[0], from_2023=T.fit(x[n].to_numpy()[late])[0]) for n in x}


one, two = growth(1), growth(2)
WITHOUT_FEES = "without both fees"
rows = {n: {k: round(float(v), 1) for k, v in dict(one[n], double_costs=two[n]["growth"]).items()} for n in WITHOUT}
known = json.loads((ROOT / "results/2026-12-26_Team_ranking.json").read_text())["rows"]
for n, k in (("all five", "team C"), ("without both fees", "team C without fees")):
    assert abs(rows[n]["growth"] - known[k]["growth"]) < 0.1, f"{n}: {rows[n]['growth']} but the ranking says {known[k]['growth']}"
for n, share in SHARE.items():                                       # Bitcoin + ETH + the weaker index dips, without fees
    rows["Bitcoin and ETH bots, " + n] = {k: round(float(v), 1) for k, v in growth(1, share)[WITHOUT_FEES].items()}
    rows["all five, " + n] = {k: round(float(v), 1) for k, v in growth(1, share)["all five"].items()}
for n, r in rows.items():
    print(f"{n:85s}", r)
(ROOT / "results/2026-12-26_TeamC_players.json").write_text(json.dumps(rows, indent=1) + "\n")
