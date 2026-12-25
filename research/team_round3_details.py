"""Extra looks at the locked round 3 team. Information only: nothing here was used to pick it.

Plain English: rebuilds the team with separate plain sums, leaves out one member at a time, and shows what happens when the size is fixed beforehand.
Usage: python research/team_round3_details.py --data /tmp/s1 --coins /tmp/coins --exness /mnt/project-files
"""
import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backtests"))
import team_round3 as T  # noqa: E402

ap = argparse.ArgumentParser()
for name in ("data", "coins", "exness"):
    ap.add_argument(f"--{name}", type=Path, required=True)
a = ap.parse_args()
F, MEM, KEY = a.data / "sealed", list(T.TEAMS["all five"]), ("team", "all five", "equal risk")
d, L, _ = T.lines(a, F, T.END)
d, R, on, _ = T.parts(a, F, T.END)
K = {"2018-07 to 2022": np.asarray((d >= T.day(T.START)) & (d < T.day(T.CUT))), "2023 to 2025": np.asarray(d >= T.day(T.CUT)), "all": np.asarray(d >= T.day(T.START))}
OLD, NEW, ALL = K


def fixed(line, k, scale):
    dd, v = T.walk(scale, line.w[k], line.r[k], line.cost, line.cap, T.CAP_REST, line.carry, line.isbot)
    return f"growth {100 * (v[-1] ** (365.25 / len(v)) - 1):.1f}% a year, worst drop {100 * dd:.1f}%, total {100 * (v[-1] - 1):.0f}%"


def used(scale, k):
    """Sizes really used, after the limits."""
    w = pd.DataFrame(L[KEY].w[k] * scale, columns=MEM)
    w["carry"] = w.carry.clip(upper=T.CAP_CARRY)
    rest = ["nasdaq", "bonds", "gold"]
    total = w[rest].sum(axis=1)
    w[rest] = w[rest].mul((T.CAP_REST / total.where(total > 0, 1)).clip(upper=1), axis=0)
    return w


print("Separate sums:")
for n in (OLD, NEW):
    s = L[KEY].cut(K[n]).result()
    w = used(s["scale"], K[n])
    r = (w * R[MEM][K[n]].to_numpy()).sum(axis=1) - w.diff().abs().fillna(w.abs()).mul([T.COST.get(m, 0) for m in MEM]).sum(axis=1)
    v = (1 + r).cumprod()
    print(f"  {n}: {100 * (v.iloc[-1] ** (365.25 / len(v)) - 1):.2f}% against {s['growth_pct']:.2f}% in the engine")
print("Size fixed on 2018-07 to 2022, then used on 2023 to 2025:")
for n in (KEY, "bot"):
    print(" ", n, fixed(L[n], K[NEW], L[n].cut(K[OLD]).result()["scale"]))
print("Whole period, 20% drop:")
for n in (KEY, "bot", "hold Bitcoin", "hold Nasdaq"):
    print(" ", n, fixed(L[n], K[ALL], L[n].cut(K[ALL]).result()["scale"]))
print("Simply holding, nothing scaled:")
for n in ("BTC", "QQQ"):
    c = T.close(T.load(F, n), d)
    for s in (T.START, T.CUT):
        q = c[d >= T.day(s) - 1]
        print(f"  {n} from {s}: total {100 * (q.iloc[-1] / q.iloc[0] - 1):.0f}%, worst drop {100 * (1 - q / q.cummax()).max():.1f}%")
print("Growth at a 20% drop with one member left out:")
for x in MEM:
    m = [q for q in MEM if q != x]
    line = T.Line(T.sizes(R, on, m, "equal risk") * on[m], R[m], [T.COST.get(q, 0) for q in m], [q == "carry" for q in m], [q == "bot" for q in m])
    print(f"  without {x}:", {n: round(float(line.cut(K[n]).result()["growth_pct"]), 1) for n in (OLD, NEW)})
print("2023 to 2025, risk per bot trade and worst day:")
for label, k in (("size fixed beforehand", OLD), ("size for a 20% drop", NEW)):
    w = used(L[KEY].cut(K[k]).result()["scale"], K[NEW])
    r = (w * R[MEM][K[NEW]].to_numpy()).sum(axis=1)
    print(f"  {label}: bot risk {.25 * w.bot.mean():.2f}% on average, {.25 * w.bot.max():.2f}% at most, worst day {100 * r.min():.1f}%, days below -4%: {(r < -.04).sum()}")
print("How often a single year passes the proposed 2026 bar (every 360-day window from 2018-07 to 2025, 30 days apart):")
one = {n: L[n] for n in (KEY, "bot", "hold Bitcoin", "hold Nasdaq")}
start, hits = int(np.flatnonzero(K[ALL])[0]), []
for i in range(start, len(d) - 360, 30):
    g = {n: x.cut(slice(i, i + 360)).result()["growth_pct"] for n, x in one.items()}
    hits.append((g[KEY] > 0, g[KEY] >= 1.1 * g["bot"], g[KEY] > max(g["hold Bitcoin"], g["hold Nasdaq"])))
hits = np.array(hits)
print(f"  {len(hits)} windows: profit {100 * hits[:, 0].mean():.0f}%, beats the bot {100 * hits[:, 1].mean():.0f}%, beats holding {100 * hits[:, 2].mean():.0f}%, all three {100 * hits.all(axis=1).mean():.0f}%")
