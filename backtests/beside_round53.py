"""Search round 53: what else can stand beside a held Nasdaq fund and the Bitcoin bot? Plan: results/plans/2026-12-26_Search_Round53_plan.md

Usage:  python backtests/beside_round53.py --perps /tmp/perps --long /tmp/long --data /tmp/s1 --coins /tmp/coins --exness /mnt/project-files --test | --run
"""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

import team_round13 as R
import team_round3 as T3
import two_stretch as T

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "2026-12-26_Search_Round53.json"
BOT = json.loads((ROOT / "results" / "2026-12-26_Paper_race_lock_fund.json").read_text())["runners"]["Nasdaq fund + bot"]["bot_size"]
SIZE = dict(bot=BOT, eth=BOT, carry=.5, helper=.5)                    # bots: 0.43% risk a trade; fees and new coins: half the account
LOAN = .01 / 365                                                      # the coins for the fees are bought with borrowed money, on top of the cash rate
ADD = {"ETH bot": ("eth",), "funding fees": ("carry",), "new-coins helper": ("helper",), "all three": ("eth", "carry", "helper")}
SPANS = {k: R.SPANS[k][:3] for k in ("old", "new")}


def lines(a, which, times=1, fee_share=1.0):
    folder, start, end = SPANS[which]
    _, r, on, _ = R.pool(a, a.data / folder, end, times, fee_share)
    lo = T3.day(start)
    q = T3.close(T3.load(a.data / folder, "QQQ"), r.index).pct_change().fillna(0) - T3.close(T3.load(a.data / folder, "BIL"), r.index).pct_change().fillna(0)
    x = {k: (r[k] * on[k].fillna(0) if k == "carry" else r[k]) for k in ("bot", "eth", "carry", "helper")}
    x["carry"] = x["carry"] - LOAN * on["carry"].fillna(0) - on["carry"].fillna(0).diff().abs().fillna(0) * T3.COST["carry"] * times
    x["fund"] = q
    return pd.DataFrame(x).loc[lo:]


def mix(x, names, k=1.0):
    """The fund is never sold; k changes only the size of what is added."""
    return x.fund + sum(x[n] * SIZE[n] * (1 if n == "bot" else k) for n in names)


def ahead(y, b, seed=0):
    rng, n = np.random.default_rng(seed), len(y)
    i = [(rng.integers(0, n, n // 30 + 1)[:, None] + np.arange(30)).ravel()[:n] % n for _ in range(500)]
    return 100 * float(np.mean([T.fit(y[j])[0] > T.fit(b[j])[0] for j in i]))


def main():
    ap = argparse.ArgumentParser()
    for k in ("perps", "long", "data", "coins", "exness"):
        ap.add_argument(f"--{k}", type=Path, required=True)
    for k in ("test", "run"):
        ap.add_argument(f"--{k}", action="store_true")
    a = ap.parse_args()
    if a.test:
        x = lines(a, "old")
        print(len(x), "days; usual swing a year at these sizes, %:", {k: round(100 * float((x[k] * SIZE.get(k, 1)).std()) * 365 ** .5, 1) for k in x})
        return
    L = {w: dict(main=lines(a, w), double=lines(a, w, 2), half=lines(a, w, 1, .5)) for w in SPANS}
    out = {}
    for bot in (("bot",), ()):
        for name, add in ADD.items():
            row = {}
            for w in SPANS:
                f = lambda c, t, k=1.0: mix(L[w][c], t, k).to_numpy()  # noqa: B023,E731
                y, b = f("main", bot + add), f("main", bot)
                g = lambda v: T.fit(v)[0]  # noqa: E731
                v = np.cumprod(1 + y)
                u = np.cumprod(1 + b)
                plain = lambda z: (100 * float(z[-1] ** (365.25 / len(z)) - 1), 100 * float(np.max(1 - z / np.maximum.accumulate(z))))  # noqa: E731
                r = dict(growth=g(y), base=g(b), double=g(f("double", bot + add)), double_base=g(f("double", bot)), half_fees=g(f("half", bot + add)), near=[g(f("main", bot + add, k)) for k in (.5, 1.5)], ahead=ahead(y, b), pay=T.pay(y), base_pay=T.pay(b), plain=plain(v), base_plain=plain(u))
                r["good"] = bool(r["growth"] >= 1.1 * r["base"] and r["double"] > r["double_base"] and min(r["half_fees"], *r["near"]) > r["base"] and r["ahead"] >= 80)
                row[w] = r
            label = ("fund + bot + " if bot else "fund + ") + name
            row["passed"] = row["old"]["good"] and row["new"]["good"]
            out[label] = row
            print("PASS" if row["passed"] else "miss", label)
            for w, r in row.items():
                if w != "passed":
                    print("   %s: %.1f%% against %.1f%% at a 20%% drop (x%.2f) | double %.1f/%.1f half fees %.1f sizes %.1f %.1f | ahead %.0f%% | pay %.2f/%.2f | plain above cash %.1f (%.0f) against %.1f (%.0f)" % (w, r["growth"], r["base"], r["growth"] / r["base"], r["double"], r["double_base"], r["half_fees"], *r["near"], r["ahead"], r["pay"], r["base_pay"], *r["plain"], *r["base_plain"]))
    OUT.write_text(json.dumps(out, indent=1, default=float) + "\n")


if __name__ == "__main__":
    main()
