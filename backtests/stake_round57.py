"""Search round 57: collect the staking reward inside the funding-fee trade. Plan: results/plans/2026-12-26_Search_Round57_plan.md

Plain English: the fee player owns ETH and bets against its future, to collect the fee. Here it owns ETH that also earns a reward for helping to run the network. Same trade, second income.

Usage:  python backtests/stake_round57.py --out /tmp/replay --stake /tmp/stake --test | --run
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "research"))
import paper_race_run as P  # noqa: E402
import team_round3 as T3  # noqa: E402
import team_round4 as U  # noqa: E402
import two_stretch as T  # noqa: E402

FILE = ROOT / "results" / "2026-12-26_Search_Round57.json"
SPANS = dict(old=("2021-02-01", "2022-12-31"), new=("2023-01-01", "2025-12-24"))
SWITCH, REWARD, EXTRA = "2023-06-01", .035, .001                       # WBETH from this day; assumed reward a year before it; extra cost per side for the thinner market
TEAMS = {n: tuple(P.LOCK["runners"][n]["members"]) for n in ("first team + helper", "team A", "team C", "no coin bot")}


def bonus(stake, days, reward=REWARD, late=0):
    """What a dollar of staked ETH earns a day beyond a dollar of plain ETH. `late` moves the daily price by some hours."""
    def daily(s):
        z = np.load(stake / f"{s}.npz")
        c = pd.Series(z["c"], pd.to_datetime(z["t"] - late * 3600, unit="s"))
        return c.groupby(c.index.normalize()).last()
    old, new, cut = daily("BETHETH"), daily("WBETHETH"), pd.Timestamp(SWITCH)
    a = old.reindex(days).ffill().pct_change().fillna(0) + reward / 365
    b = new.reindex(days).ffill().pct_change().fillna(0)
    x = a.where(days < cut, b)
    x[cut] = 0
    return x


def pay_line(b, extra, share, times):
    """The fee player at half the account in BTC and half in ETH, with a share of the ETH staked. Costs: the usual ones once, and the thinner market in, at the switch, and out."""
    j = b.cols.index("carry")
    eth = pd.Series(np.load(b.eth)["c"], pd.to_datetime(np.load(b.eth)["t"], unit="s"))
    up = eth.groupby(eth.index.normalize()).last().reindex(b.dates).pct_change().fillna(0)
    e = .5 * share * extra.reindex(b.dates).fillna(0) * (1 + up)
    for d in (b.dates[0], pd.Timestamp(SWITCH), b.dates[-1]):
        if d in e.index:
            e[d] -= .5 * share * EXTRA * times
    return b.arr[3][b.rows, j], e.to_numpy()


def drop(x):
    v = np.r_[1, np.cumprod(1 + x)]
    return 100 * float((1 - v / np.maximum.accumulate(v)).max())


def year(x):
    return 100 * (float(np.prod(1 + x)) ** (365.25 / len(x)) - 1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--stake", type=Path, required=True)
    ap.add_argument("--test", action="store_true")
    ap.add_argument("--run", action="store_true")
    a = ap.parse_args()
    if a.test:
        days = pd.date_range("2021-02-01", "2025-12-31")
        for s in ("BETHETH", "WBETHETH"):
            z = np.load(a.stake / f"{s}.npz")
            t = pd.to_datetime(z["t"], unit="s")
            print(s, "hours missing:", int((t[-1] - t[0]) / pd.Timedelta(hours=1)) + 1 - len(t), "ETH traded a day, middle:", round(float(pd.Series(z["money"], t).resample("D").sum().median())))
        print("days with a bonus:", int(bonus(a.stake, days).notna().sum()), "of", len(days))
    if not a.run:
        return
    out = {}
    for s, (start, end) in SPANS.items():
        res = {}
        for times in (1, 2):
            b = P.book(a.out, start, "2025-12", times)
            b.rows = b.rows[:np.searchsorted(b.dates, pd.Timestamp(end), "right")]
            b.dates = b.dates[:len(b.rows)]
            b.eth = a.out / "sealed" / "ETH.npz"
            j = b.cols.index("carry")
            fee = T3.COST["carry"] * times
            for name, share, kw in (("all staked", 1, {}), ("half staked", .5, {}), ("no reward assumed", 1, dict(reward=0)), ("12 hours late", 1, dict(late=12))):
                base, e = pay_line(b, bonus(a.stake, b.dates, **kw), share, times)
                x, y = base.copy(), base + e
                x[0] -= fee
                y[0] -= fee
                r = dict(plain=year(x), staked=year(y), pay=T.pay(x), pay_staked=T.pay(y), drop=drop(x), drop_staked=drop(y), worst_day=100 * float(y.min()), worst_day_on=str(b.dates[y.argmin()].date()), years=T.years(b.dates, y), years_plain=T.years(b.dates, x))
                r["teams"] = {}
                R = b.arr[3].copy()
                R[b.rows, j] = base + e
                for t, q in TEAMS.items():
                    o = np.empty(len(b.rows))
                    r["teams"][t] = (U.fit(b.idx(q), *b.arr, b.rows, o)[0], U.fit(b.idx(q), *(b.arr[:3] + (R,) + b.arr[4:]), b.rows, o)[0])
                res[f"{name}, costs x{times}"] = r
        out[s] = res
        for k, r in res.items():
            print(s, k, "| income a year %.2f -> %.2f | gain for risk %.2f -> %.2f | drop %.1f -> %.1f | worst day %.2f on %s | teams" % (r["plain"], r["staked"], r["pay"], r["pay_staked"], r["drop"], r["drop_staked"], r["worst_day"], r["worst_day_on"]), {t: "%.1f -> %.1f" % v for t, v in r["teams"].items()})
    ok = {}
    for n in ("all staked", "half staked"):
        ok[n] = all(out[s][f"{n}, costs x{t}"]["staked"] >= 1.1 * out[s][f"{n}, costs x{t}"]["plain"] and out[s][f"{n}, costs x{t}"]["pay_staked"] >= out[s][f"{n}, costs x{t}"]["pay"] for s in SPANS for t in (1, 2))
        ok[n] = bool(ok[n] and all(v[1] >= v[0] for s in SPANS for v in out[s][f"{n}, costs x1"]["teams"].values()))
    print({k: "PASS" if v else "miss" for k, v in ok.items()})
    z = np.load(a.stake / "BETHETH.npz"), np.load(a.stake / "WBETHETH.npz")
    for n, q in zip(("BETH", "WBETH"), z):
        c = pd.Series(q["low"] / np.maximum.accumulate(q["c"]), pd.to_datetime(q["t"], unit="s"))
        w = c.nsmallest(5)
        print(n, "lowest hours against its earlier high:", {str(k): round(float(v), 3) for k, v in w.items()})
    FILE.write_text(json.dumps(dict(passed=ok, stretches=out), indent=1, default=float) + "\n")


if __name__ == "__main__":
    main()
