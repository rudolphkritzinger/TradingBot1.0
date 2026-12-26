"""Search round 43: lend dollars to people who buy coins with borrowed money. Plan: results/plans/2026-12-26_Search_Round43_plan.md

Plain English: traders on the Bitfinex exchange borrow dollars from other customers and pay interest by the day. We are the lender.

Usage:  python backtests/lending_round43.py --rates /tmp/lend --bill /tmp/cef/new_close.pkl --fetch | --test | --search | --check
"""
import argparse
import json
import subprocess
import time
from pathlib import Path

import numpy as np
import pandas as pd

RESULTS = Path(__file__).resolve().parents[1] / "results"
FOUND, CHECKED = RESULTS / "2026-12-26_Search_Round43_practice.json", RESULTS / "2026-12-26_Search_Round43_check.json"
FIRST, SECOND, NEW = ("2016-08-01", "2019-12-31"), ("2020-01-01", "2022-12-31"), ("2023-01-01", "2025-12-31")
FEE, IDLE, RISK = .15, .10, .05                                        # the exchange's share of the interest; money waiting between loans; a year's charge for the exchange failing
HACK = ("2016-08-02", .36067)                                          # every customer lost this share of the account
PLAYERS = {"short": (0,), "long": (0,), "picky": (10, 7, 15)}          # picky: only while loans pay more than this many % a year
URL = "https://api-pub.bitfinex.com/v2/candles/trade:1D:fUSD:%s/hist?limit=10000&sort=1&start=1469923200000&end=1767225599000"      # ends on 31 December 2025


def fetch(folder):
    folder.mkdir(parents=True, exist_ok=True)
    for n in (2, 30):
        r = json.loads(subprocess.run(["curl", "-s", "-m", "60", URL % f"p{n}"], capture_output=True, text=True, check=True).stdout)
        (folder / f"usd{n}.json").write_text(json.dumps(r))
        print(n, "days:", len(r), "records")
        time.sleep(3)


def load(folder, bill, end):
    """Daily interest per dollar: the lower of a day's first and last loan, so that we never assume the best price."""
    days = pd.date_range("2016-07-31", end)
    out = {}
    for n in (2, 30):
        d = pd.DataFrame(json.loads((folder / f"usd{n}.json").read_text()), columns=["t", "open", "close", "high", "low", "volume"])
        d.index = pd.to_datetime(d.t, unit="ms")
        out[n] = d[["open", "close"]].min(axis=1).reindex(days).ffill(limit=3).fillna(0)
    b = pd.read_pickle(bill).BIL.pct_change(fill_method=None)
    b = b.groupby(b.index).last().reindex(days)
    return pd.DataFrame(out), b.fillna(0)


def earn(R, cash, player, n, span, risk=RISK, idle=IDLE, hack=False):
    """Each day's result above cash, per dollar set aside. The rate agreed today is earned from tomorrow."""
    short, long = R[2].shift(1), R[30].rolling(30, min_periods=1).mean().shift(1)      # long: one thirtieth is lent again every day
    net = (long if player == "long" else short) * (1 - FEE) * (1 - idle) - risk / 365
    if player == "picky":
        net = net.where(R[2].shift(1) * 365 * 100 > n, cash)
    x = (net - cash).loc[span[0]:span[1]].fillna(0)
    if hack and span == FIRST:
        x[HACK[0]] -= HACK[1]
    return x


def look(R, cash, p, n, span):
    f = lambda **k: float(100 * 365 * earn(R, cash, p, n, span, **k).mean())  # noqa: E731
    x = earn(R, cash, p, n, span)
    wealth = (1 + x).cumprod()
    r = dict(above_cash=f(), harsher=f(risk=.10, idle=.20), plain=f(risk=0), cash=float(100 * 365 * cash.loc[span[0]:span[1]].mean()), years={int(y): float(100 * (np.prod(1 + g) - 1)) for y, g in x.groupby(x.index.year)},
             drop=float(100 * (1 - wealth / wealth.cummax()).max()), lent=float(100 * (R[2].shift(1).loc[span[0]:span[1]] * 36500 > n).mean()) if p == "picky" else 100.)
    if span == FIRST:
        h = earn(R, cash, p, n, span, risk=0, hack=True)
        r["with_hack"] = float(100 * (np.prod(1 + h) - 1))
    return r


def bar(r, least):
    y = [v for v in r["years"].values()]
    return dict(earns=r["above_cash"] >= least, harsher=r["harsher"] > 0, years=np.mean([v > 0 for v in y]) >= .6)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rates", type=Path, required=True)
    ap.add_argument("--bill", type=Path, required=True)
    for k in ("fetch", "test", "search", "check"):
        ap.add_argument(f"--{k}", action="store_true")
    a = ap.parse_args()
    if a.fetch:
        fetch(a.rates)
    if a.test:                                                         # shows no results
        R, c = load(a.rates, a.bill, SECOND[1])
        S, d = load(a.rates, a.bill, "2019-05-05")
        for p, ns in PLAYERS.items():
            for n in ns:
                x, y = earn(R, c, p, n, FIRST), earn(S, d, p, n, FIRST)
                print(p, n, "hiding the future changes the past by at most %.1e" % float((x[:"2019-05-05"] - y[:"2019-05-05"]).abs().max()))
        print("days without any loan:", (R == 0).sum().to_dict())
    if a.search:
        R, c = load(a.rates, a.bill, SECOND[1])
        rows, locked = [], []
        for p, ns in PLAYERS.items():
            for n in ns:
                q = [look(R, c, p, n, s) for s in (FIRST, SECOND)]
                ok = [bar(r, 3) for r in q]
                rows.append(dict(player=p, setting=n, first=q[0], second=q[1], checks=ok, passed=bool(all(v for k in ok for v in k.values()) and q[0]["with_hack"] > 0)))
                print(p, n, "PASS" if rows[-1]["passed"] else "miss", json.dumps(q, default=lambda v: round(float(v), 2)))
            main_row = [r for r in rows if r["player"] == p][0]
            if main_row["passed"]:
                locked.append(dict(player=p, setting=ns[0]))
        FOUND.write_text(json.dumps(dict(rows=rows, locked=locked), indent=1, default=float) + "\n")
        print("LOCKED", locked)
    if a.check:
        if CHECKED.exists():
            raise SystemExit("The kept-aside years were already opened. No second look.")
        locked = json.loads(FOUND.read_text())["locked"]
        if not locked:
            raise SystemExit("Nothing is locked, so the kept-aside years stay closed.")
        R, c = load(a.rates, a.bill, NEW[1])
        out = []
        for q in locked:
            r = look(R, c, q["player"], q["setting"], NEW)
            r["checks"] = {k: bool(v) for k, v in bar(r, 2).items()}
            r["passed"] = all(r["checks"].values())
            out.append(dict(**q, **r))
            print("PASS" if r["passed"] else "miss", out[-1])
        CHECKED.write_text(json.dumps(dict(opened="2026-12-26", rows=out), indent=1, default=float) + "\n")


if __name__ == "__main__":
    main()
