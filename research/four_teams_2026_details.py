"""Extra looks after the one 2026 check of the four teams: explanations, not new tests. Only the players of those four teams are used.

Usage:  python research/four_teams_2026_details.py --out /tmp/r26/x
"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

import four_teams_2026 as F
import paper_race_run as P

ap = argparse.ArgumentParser()
ap.add_argument("--out", type=Path, required=True)
b = P.book(ap.parse_args().out, "2026-01-01", F.LAST)
b.rows = b.rows[:-P.HOLD_BACK]
b.dates = pd.to_datetime(b.days[b.rows], unit="D")
iv, have, on, r, cost, kind, caps = b.arr
C = P.LOCK["runners"]["team C"]
show = lambda t: "growth %.1f%% a year at a %.1f%% drop" % tuple(b.growth([t])[0])  # noqa: E731
print("two bots", show(("bot", "eth")), "| Bitcoin bot", show(("bot",)), "| ETH bot", show(("eth",)))
for m in C["members"]:
    print("team C without", m, show(tuple(x for x in C["members"] if x != m)))
print("share of 1,000 reshuffled 2026s in which the team beats the bot at the same drop:", {t: round(b.reshuffled(tuple(P.LOCK["runners"][t]["members"])), 1) for t in F.TEAMS})
# team C worked out again in a plain way with whole tables instead of the day-by-day engine
j = [b.cols.index(m) for m in C["members"]]
q = lambda a: pd.DataFrame(a[b.rows][:, j], b.dates, C["members"])  # noqa: E731
size = C["size"] * q(iv) * q(on) / len(j)
group = size.T.groupby([kind[i] for i in j]).sum().T
less = (pd.Series(caps) / group).clip(upper=1).fillna(1)
size = pd.DataFrame({m: size[m] * less[kind[i]] for m, i in zip(C["members"], j)})
x = (size * q(r)).sum(axis=1) - (size.diff().fillna(size).abs() * [cost[i] for i in j]).sum(axis=1)
v = (1 + x).cumprod().to_numpy()
print("team C again at its locked size: total %.1f%%, drop %.1f%%" % (100 * (v[-1] - 1), 100 * (1 - v / np.maximum.accumulate(np.r_[1, v])[1:]).max()), "| usual size per player", size.mean().round(2).to_dict(), "| days at the limit %", {int(k): round(100 * float((w < 1).mean())) for k, w in less.items()})
print("what each player brought, % of the account, not compounded", (100 * size * q(r)).sum().round(1).to_dict())
y = P.results(P.book(ap.parse_args().out, "2026-01-01", F.LAST))[["team C"]]["team C"]
s = y.sort_values()
print("best 5 days", s.tail(5).round(3).to_dict(), "| without them %.1f%%" % (100 * (np.prod(1 + s[:-5]) - 1)))
