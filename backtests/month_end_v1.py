"""Month end, US stocks and bonds (pattern ideas 1 and 2). Plan: results/plans/2026-12-24_MonthEnd_v1_plan.md

Plain English: near month end, big funds sell whichever of stocks and bonds did better. We buy the other one for the last
few days, or simply hold bonds. One stock rule and one bond rule are picked on 1998-2015, then checked once on 2016-2025.

Run:  python backtests/month_end_v1.py --data <folder>
The folder holds, from github.com/robcarver17/pysystemtrade (data/futures):
  adjusted_prices_csv-SP500.csv, adjusted_prices_csv-US20.csv, multiple_prices_csv-SP500.csv, multiple_prices_csv-US20.csv
and Alpaca daily bars (adjustment=all, 2016-01-01 to 2025-12-31), the "bars" list saved as SPY.json and TLT.json.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from pattern_lib import RESULTS, beats, line, pf, summary
from results_format import make_variation, write_results

COST = 0.0002          # of price, per side, per leg
RUNS = 2000
VERSIONS = {           # id: (label, rule, trading days held, smallest gap)
    "A1": ("Laggard, last 5 days", "lag", 5, 0.0),
    "A2": ("Laggard, last 3 days", "lag", 3, 0.0),
    "A3": ("Laggard against leader, last 5 days", "pair", 5, 0.0),
    "A4": ("Laggard, last 5 days, gap 2 points or more", "lag", 5, 0.02),
    "B1": ("Bonds, last 5 days", "bond", 5, 0.0),
    "B2": ("Bonds, last 3 days", "bond", 3, 0.0),
}
NEIGHBOURS = {"A1": ["A2", "A3", "A4"], "A2": ["A1"], "A3": ["A1"], "A4": ["A1"], "B1": ["B2"], "B2": ["B1"]}


def load_futures(folder):
    """Daily returns from the 23:00 closes: change of the joined series over the price of the contract held."""
    out = {}
    for name, sym in (("stocks", "SP500"), ("bonds", "US20")):
        px = {}
        for kind, col in (("adjusted_prices_csv", "price"), ("multiple_prices_csv", "PRICE")):
            d = pd.read_csv(folder / f"{kind}-{sym}.csv", parse_dates=["DATETIME"])
            d = d[(d.DATETIME.dt.hour == 23) & (d.DATETIME.dt.dayofweek < 5)].dropna(subset=[col])
            px[col] = d.set_index(d.DATETIME.dt.normalize())[col].groupby(level=0).last()
        out[name] = pd.DataFrame(dict(adj=px["price"], raw=px["PRICE"])).dropna()
    days = out["stocks"].index.intersection(out["bonds"].index)
    days = days[(days >= "1997-10-01") & (days < "2016-01-01")]
    ret = {k: (v.adj.loc[days].diff() / v.raw.loc[days].shift()).to_numpy() for k, v in out.items()}
    return days, ret, None


def load_funds(folder):
    raw = {}
    for name, sym in (("stocks", "SPY"), ("bonds", "TLT")):
        d = pd.DataFrame(json.loads((folder / f"{sym}.json").read_text()))
        raw[name] = d.set_index(pd.to_datetime(d.t.str[:10]))[["o", "h", "l", "c"]]
    days = raw["stocks"].index.intersection(raw["bonds"].index)
    ohlc = {k: v.loc[days].to_numpy() for k, v in raw.items()}
    ret = {k: np.r_[np.nan, v[1:, 3] / v[:-1, 3] - 1] for k, v in ohlc.items()}
    return days, ret, ohlc


def leg(ret, ohlc, i, j, side=1):
    """Hold one market from the close of day i to the close of day j. Returns (return, stop distance, reason)."""
    stop = 4 * np.abs(ret[i - 19:i + 1]).mean()
    if ohlc is None:
        path = side * (np.cumprod(1 + ret[i + 1:j + 1]) - 1)
        hit = np.flatnonzero(path <= -stop)
        return (path[hit[0]], stop, "stop") if len(hit) else (path[-1], stop, "time")
    e = ohlc[i, 3]
    level = e * (1 - side * stop)
    for k in range(i + 1, j + 1):
        o, h, l, _ = ohlc[k]
        if (l <= level) if side > 0 else (h >= level):
            px = min(o, level) if side > 0 else max(o, level)
            return side * (px / e - 1), stop, "stop"
    return side * (ohlc[j, 3] / e - 1), stop, "time"


def pair(ret, lag, lead, i, j):
    """Laggard bought, leader sold, equal money. The stop is on the difference and is checked at the close."""
    d = ret[lag] - ret[lead]
    stop = 4 * np.abs(d[i - 19:i + 1]).mean()
    path = np.cumprod(1 + ret[lag][i + 1:j + 1]) - np.cumprod(1 + ret[lead][i + 1:j + 1])
    hit = np.flatnonzero(path <= -stop)
    return (path[hit[0]], stop, "stop") if len(hit) else (path[-1], stop, "time")


class Market:
    def __init__(self, days, ret, ohlc, first_year):
        self.days, self.ret, self.ohlc = days, ret, ohlc
        ends = np.flatnonzero(np.r_[days.month[1:] != days.month[:-1], True])
        self.months = [(a, b) for a, b in zip(ends[:-1], ends[1:]) if days[b].year >= first_year and a >= 20]

    def gap(self, a, i):
        """Stocks minus bonds since the last month end (day a), up to the close of day i."""
        g = {k: np.prod(1 + self.ret[k][a + 1:i + 1]) - 1 for k in self.ret}
        return g["stocks"] - g["bonds"]

    def trade(self, rule, a, i, hold, flip=False, cost=COST):
        """One trade from the close of day i. Returns (R, side code, reason). Side: +1 stocks bought, -1 bonds bought."""
        lag = "bonds" if self.gap(a, i) > 0 else "stocks"
        if rule == "bond":
            lag = "bonds"
        if flip:
            lag = "stocks" if lag == "bonds" else "bonds"
        if rule == "pair":
            r, stop, why = pair(self.ret, lag, "stocks" if lag == "bonds" else "bonds", i, i + hold)
            c = 4 * cost
        else:
            r, stop, why = leg(self.ret[lag], None if self.ohlc is None else self.ohlc[lag], i, i + hold)
            c = 2 * cost
        return (r - c) / stop, 1 if lag == "stocks" else -1, why

    def run(self, vid, rng):
        _, rule, hold, smallest = VERSIONS[vid]
        real, dbl, trades, other, flips = [], [], [], [], []
        for a, b in self.months:
            i = b - hold
            if abs(self.gap(a, i)) < smallest:
                continue
            r, side, why = self.trade(rule, a, i, hold)
            real.append(r)
            dbl.append(self.trade(rule, a, i, hold, cost=2 * COST)[0])
            trades.append([str(self.days[i].date()), side, 960, r, why])
            flips.append(self.trade(rule, a, i, hold, flip=True)[0])
            # the same trade on other days: it must start after last month end and be over before the real one starts
            other.append([self.trade(rule, a, k, hold)[0] for k in range(a + 1, i - hold + 1)])
        real, flips = np.array(real), np.array(flips)
        cmp = {"other days": beats(real.mean(), np.mean([rng.choice(o, RUNS) for o in other], axis=0))}
        if rule != "bond":
            coin = rng.random((RUNS, len(real))) < 0.5
            cmp["coin flip"] = beats(real.mean(), np.where(coin, real, flips).mean(axis=1))
        s = summary([t[0] for t in trades], real, dbl, cmp)
        s["pf_other_days"] = round(pf(np.concatenate(other)), 3)
        return s, trades


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True, type=Path)
    ap.add_argument("--check", action="store_true", help="also run the picked versions once on 2016-2025")
    a = ap.parse_args()
    old = Market(*load_futures(a.data), first_year=1998)
    print(f"1998-2015: {len(old.months)} months")
    res = {v: old.run(v, np.random.default_rng(1)) for v in VERSIONS}
    mid = {v: float(np.median([res[x][0]["stats"]["pf"] for x in [v] + NEIGHBOURS[v]])) for v in VERSIONS}
    for v in VERSIONS:
        print(line(f"{v} {VERSIONS[v][0]}"[:28], res[v][0]), f" middle PF {mid[v]:.2f}")
    picks = [max((v for v in VERSIONS if v[0] == f), key=lambda v: (mid[v], res[v][0]["stats"]["pf"])) for f in "AB"]
    print("picked:", picks)
    if not a.check:
        return
    new = Market(*load_funds(a.data), first_year=2016)
    print(f"2016-2025: {len(new.months)} months, first {new.days[new.months[0][1]].date()}")
    check = {v: new.run(v, np.random.default_rng(2)) for v in picks}
    for v in picks:
        print(line(f"CHECK {v}", check[v][0]), check[v][0]["years"])
    variations = []
    for v in VERSIONS:
        s, tr = res[v]
        nb = [res[x][0]["stats"]["pf"] > 1 for x in NEIGHBOURS[v]]
        checks = dict(pf_1=s["stats"]["pf"] > 1, random_80=min(s["beats"].values()) >= 80, neighbours=np.mean(nb) >= .5)
        hard = min(s["beats"], key=s["beats"].get)
        variations.append(make_variation(v, VERSIONS[v][0], dict(rule=VERSIONS[v][1], days=VERSIONS[v][2], gap=VERSIONS[v][3]), tr,
                          checks, False, dict(kind=hard, runs=RUNS, pf_median=s["pf_other_days"], beats_pct=s["beats"][hard]),
                          dict(pf_cost_2x=s["pf_cost_2x"], middle_pf=round(mid[v], 3), score=s["score"], beats=s["beats"])))
    best = max(picks, key=lambda v: check[v][0]["score"])
    write_results(dict(
        test_id="2026-12-24_US500BOND_MONTHEND_v1", run_date="2026-12-24", kind="backtest", market="US500 and US bonds", symbol="SPY, TLT",
        strategy="Month end, stocks and bonds", strategy_id="MONTHEND", version="v1", period="in_sample",
        data=dict(file="pysystemtrade SP500 and US20", **{"from": "1998-01-01", "to": "2015-12-31"}),
        costs=dict(pct_per_side=0.02, swap="none"), script="backtests/month_end_v1.py",
        pass_bar=dict(text=["Score 0 to 100 on 2016-2025. 60 or more: dig deeper"],
                      checks=dict(pf_1="PF > 1.0", random_80="Beats 80% of random", neighbours="Half of neighbours profitable")),
        fixed_settings=dict(stop="4 average daily moves"), grid=dict(rule=["laggard", "pair", "bonds"], days=[5, 3]),
        verdict="fail", summary=f"Picked {', '.join(picks)}. On 2016-2025: " + "; ".join(
            f"{v} PF {check[v][0]['stats']['pf']:.2f}, score {check[v][0]['score']}" for v in picks) + ".",
        next=f"Best score {check[best][0]['score']}: {check[best][0]['verdict']}. 2026 not used.", variations=variations))
    (RESULTS / "2026-12-24_MonthEnd_v1_check.json").write_text(json.dumps(
        {v: dict(check[v][0], trades=[t[:3] + [round(t[3], 4), t[4]] for t in check[v][1]]) for v in picks}, indent=1))


if __name__ == "__main__":
    main()
