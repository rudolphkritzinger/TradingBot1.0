"""Search round 36: be the shop, not the customer, on a prediction market. Plan: results/plans/2026-12-26_Search_Round36_plan.md

Plain English: in round 35 people who bought in a hurry on Kalshi paid about a cent too much. Someone gets that cent: whoever waits with a standing order. Here we wait. The danger is
that a waiting order gets hit mostly when it is wrong, so an order only counts as filled when a later trade went right through our price, never when it only touched it.
Data and scoring come from round 35.

Usage:  python backtests/shop_round36.py --odds /tmp/kalshi --index /tmp/pref/new_close.pkl --bot /tmp/s1/bot_1.npz --test | --search | --check
"""
import argparse
import itertools
import json
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

import odds_round35 as O

FOUND, CHECKED = O.RESULTS / "2026-12-26_Search_Round36_practice.json", O.RESULTS / "2026-12-26_Search_Round36_check.json"
HOURS = (-6, -4, 13, 15, 17, 19)                                       # UTC, counted from midnight of the contract's day; each order waits one hour
PLAYERS = dict(sure=("waits to buy the likely side, 50 cents or more", (50, 70, 85)), prize=("waits to buy long shots, 15 cents or less", (15, 10, 20)),
               crowd=("waits to buy what just fell 5 cents or more within the hour", (5, 3, 10)))
EDGE, EACH, MOST = 1, .005, (6, 200)                                   # cents below the last price; money per fill; most fills per question and per day
FEE, THROUGH = .0175, 1                                                # Kalshi's fee for standing orders (free in the search years); cents a later trade must go beyond our price
BAR, CHECK_BAR = dict(O.BAR), dict(O.CHECK_BAR)


def table(folder, span, hide=None):
    """One row per contract and moment: what was known then, and the worst price at which someone sold each side in the hour after."""
    c = duckdb.connect()
    cut = f"and moment < '{hide}'" if hide else ""
    return c.execute(f"""with m as (select ticker, event, day, result = 'yes' as won, day + to_hours(h) as t0 from '{folder}/markets.parquet', (select unnest({list(HOURS)})::int as h)
        where day between '{span[0]}' and '{span[1]}' and regexp_matches(series, '{O.KINDS}'))
      select ticker, t0, any_value(event) as event, any_value(day) as day, any_value(won) as won, arg_max(yes, moment) filter (moment <= t0) as price, arg_max(yes, moment) filter (moment <= t0 - interval 1 hour) as before,
        coalesce(sum(n) filter (moment <= t0), 0) as traded, min(yes) filter (moment > t0 and not bought_yes) as yes_sold, min(100 - yes) filter (moment > t0 and bought_yes) as no_sold
      from m join '{folder}/trades.parquet' t using (ticker) where moment > t0 - interval 24 hour and moment <= t0 + interval 1 hour {cut} group by ticker, t0
      having traded >= 100 and price is not null order by t0, ticker""").df()


def orders(d, player, n):
    """Two yes/no lists: wait to buy yes, wait to buy no. Only prices from before the moment."""
    p, move = d.price, d.price - d.before
    if player == "sure":
        return p.between(n, 97), (100 - p).between(n, 97)
    if player == "prize":
        return p.between(3, n), (100 - p).between(3, n)
    if player == "crowd":
        ok = p.between(5, 95)
        return ok & (move <= -n), ok & (move >= n)
    return p.between(3, 97), p.between(3, 97)


def line(d, span, player, n, edge=EDGE, through=THROUGH, fee=FEE, worse=0):
    parts = []
    for side, wait in zip(("yes", "no"), orders(d, player, n)):
        q = (d.price if side == "yes" else 100 - d.price) - edge
        hit = wait & (q >= 1) & (d[f"{side}_sold"] <= q - through)
        parts.append(d[hit].assign(paid=(q[hit] + worse) / 100, win=(d.won if side == "yes" else ~d.won.astype(bool))[hit].astype(float), wait=int(wait.sum())))
    e = pd.concat(parts).sort_values(["t0", "ticker"])
    e = e[(e.groupby("event").cumcount() < MOST[0])]
    e = e[(e.groupby("day").cumcount() < MOST[1])]
    cost = e.paid + fee * e.paid * (1 - e.paid)
    x = (EACH * (e.win - cost) / cost).groupby(pd.to_datetime(e.day)).sum().reindex(pd.date_range(*span)).fillna(0)
    return x, dict(orders=int(sum(p.wait.iloc[0] if len(p) else 0 for p in parts)), fills=int(len(e)), days=float((x != 0).mean()), won=float(e.win.mean()), price=float(e.paid.mean()))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    for k in ("odds", "index", "bot"):
        ap.add_argument(f"--{k}", required=True, type=Path)
    for k in ("test", "search", "check"):
        ap.add_argument(f"--{k}", action="store_true")
    a = ap.parse_args()
    if a.test:                                                         # hides the future and counts the fills; shows no results
        T, H = table(a.odds, O.SEARCH), table(a.odds, O.SEARCH, "2023-03-10 15:00")
        both = T[T.t0 <= "2023-03-10 15:00"].merge(H, on=["ticker", "t0"], suffixes=("", "_h"))
        w = both[["price_h", "before_h"]].rename(columns=dict(price_h="price", before_h="before"))
        print("orders that change when the future is hidden:", sum(int((x != y).sum()) for p in PLAYERS for x, y in zip(orders(both, p, PLAYERS[p][1][0]), orders(w, p, PLAYERS[p][1][0]))), "of", len(both))
        for p in [*PLAYERS, "all"]:
            i = line(T, O.SEARCH, p, PLAYERS.get(p, (0, (0,)))[1][0])[1]
            print(p, "orders %d, counted as filled %d, on %.0f%% of days, middle price %.2f" % (i["orders"], i["fills"], 100 * i["days"], i["price"]))
        raise SystemExit
    span, bar = (O.SEARCH, BAR) if a.search else (O.CHECK, CHECK_BAR)
    if a.check and (CHECKED.exists() or not json.loads(FOUND.read_text())["locked"]):
        raise SystemExit("Nothing locked, or already opened once.")
    T, spx, L, info = table(a.odds, span), pd.read_pickle(a.index).SPY.pct_change(), {}, {}
    HARD = dict(double=dict(fee=2 * FEE, worse=1), late=dict(through=2))
    for p, (_, settings) in PLAYERS.items():
        for n in settings if a.search else settings[:1]:
            L[p, n], info[f"{p} {n}"] = line(T, span, p, n)
        for k, v in HARD.items():
            L[p, k] = line(T, span, p, settings[0], **v)[0]
        for g in (0, 2) if a.search else ():
            L[p, f"edge{g}"] = line(T, span, p, settings[0], edge=g)[0]
    everything = O.pay(line(T, span, "all", 0)[0])

    def rate(t, bar):
        x = O.team([L[p, PLAYERS[p][1][0]] for p in t])
        r = dict(team=list(t), pay=O.pay(x), double=O.pay(O.team([L[p, "double"] for p in t])), late=O.pay(O.team([L[p, "late"] for p in t])), with_sp=O.alike(x, spx), years=O.years(x), all=everything)
        r["growth"], r["size"] = O.growth(x)
        r["good_years"] = 100 * float(np.mean([v > 0 for v in r["years"].values()]))
        r["checks"] = dict(pay=r["pay"] >= bar["pay"], double=r["double"] >= bar["double"], late=r["late"] >= bar["late"], own_way=r["with_sp"] <= bar["alike"], years=r["good_years"] >= bar["years"])
        if "near" in bar:
            r["near"] = float(np.median([O.pay(O.team([L[q, PLAYERS[q][1][0]] if q != p else L[p, s] for q in t])) for p in t for s in (*PLAYERS[p][1][1:], "edge0", "edge2")]))
            r["checks"].update(near=r["near"] >= bar["near"], beats_all=r["pay"] >= everything + bar["lead"])
        return r, x

    if a.search:
        for p in PLAYERS:
            for n in PLAYERS[p][1]:
                i = info[f"{p} {n}"]
                print(f"{p:6s}{n:3d} gain for the risk {O.pay(L[p, n]):5.2f}, fills {i['fills']} of {i['orders']}, won {100 * i['won']:.1f}% at {100 * i['price']:.1f} cents, years {O.years(L[p, n])}")
            print("       " + ", ".join(f"{k} {O.pay(L[p, k]):.2f}" for k in ("edge0", "edge2", "double", "late")))
        print("standing orders on everything: %.2f" % everything)
        rows = [rate(t, bar)[0] for k in range(1, 4) for t in itertools.combinations([p for p in PLAYERS if L[p, "double"].mean() > 0], k)]
        rows.sort(key=lambda r: -r["near"])
        locked = []
        for r in rows:
            if all(r["checks"].values()) and all(len(set(r["team"]) ^ set(q["team"])) >= 2 for q in locked):
                locked.append(r)
        FOUND.write_text(json.dumps(dict(years=" to ".join(span), everything=everything, players={f"{p} {k}": dict(pay=O.pay(v), **info.get(f"{p} {k}", {})) for (p, k), v in L.items()}, locked=locked, teams=rows), indent=1, default=float))
        for r in rows:
            print(json.dumps(r, default=float))
        print("locked:", [r["team"] for r in locked])
    else:
        z = np.load(a.bot)
        b = pd.Series(z["v"], z["d"]).groupby(level=0).last()
        b.index = pd.to_datetime(b.index, unit="D")
        out = []
        for q in json.loads(FOUND.read_text())["locked"]:
            r, x = rate(q["team"], bar)
            bot = b.reindex(x.index).ffill().pct_change().fillna(0)
            r.update(with_bot=O.alike(x, bot), bot_pay=O.pay(bot), both_pay=O.pay(bot / bot.std() + x / x.std()))
            r["checks"].update(own_way=max(r["with_sp"], r["with_bot"]) <= bar["alike"], helps_the_bot=r["both_pay"] > r["bot_pay"], beats_all=r["pay"] > everything)
            r["passed"] = all(r["checks"].values())
            out.append(r)
            print(json.dumps(r, default=float))
        CHECKED.write_text(json.dumps(dict(years=" to ".join(span), opened="2026-12-26", rows=out), indent=1, default=float))
