"""Search round 35: mispriced odds on a prediction market. Plan: results/plans/2026-12-26_Search_Round35_plan.md

Plain English: on a race track people pay too much for long shots, because a small bet with a huge prize is fun. The same may happen on Kalshi, where a contract pays $1 if
something happens. We take the other side: many small bets on what is likely, priced a little too low. Weather, share indices, currencies, oil, rates and polls; no sport, no coins.

Usage:  pip install duckdb; python -I backtests/odds_data.py --out /tmp/kalshi
        python backtests/odds_round35.py --odds /tmp/kalshi --index /tmp/pref/new_close.pkl --bot /tmp/s1/bot_1.npz --test | --search | --check
"""
import argparse
import itertools
import json
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

RESULTS = Path(__file__).resolve().parents[1] / "results"
FOUND, CHECKED = RESULTS / "2026-12-26_Search_Round35_practice.json", RESULTS / "2026-12-26_Search_Round35_check.json"
SEARCH, CHECK = ("2021-07-01", "2023-12-31"), ("2024-01-01", "2025-12-31")
# the kinds of questions that existed in the search years; coins and sport stay out
KINDS = r"^(KX)?(HIGH|RAIN|SNOW|INX|NASDAQ100|EURUSD|USDJPY|GBP|EURO|WTI|OIL|NGAS|GOLD|TNOTE|GAS|AAAGAS|DIESEL|FRM|538APPROVE|APRPOTUS|TSA|JOBLESS|CPI|GDP|FLIGHT|CASE|HUR|MTA|TOPSONG)"
MOMENTS = dict(today="day + interval 15 hour", later="day + interval 17 hour", eve="day - interval 4 hour")      # UTC; 15:00 is late morning in New York, eve is the afternoon before
PLAYERS = dict(unlikely=("sell the long shot: bet against what costs 15 cents or less", (15, 10, 20)), likely=("bet on what costs 85 cents or more", (85, 90, 80)),
               toss=("bet against the middle: people like to buy yes", (30, 40, 20)), follow=("the price moved 10 cents or more since yesterday, bet on more of it", (10, 5, 20)))
EACH, EVENT, SLIP = .01, .03, 1                                        # money per bet, per question group; cents worse than the price someone else really paid
BAR = dict(pay=1.0, double=.7, near=.8, late=.5, alike=.3, years=60, lead=.2)
CHECK_BAR = dict(pay=.7, double=.5, late=.35, alike=.3, years=60)


def table(folder, span, moment, hide=None):
    """One row per contract and day: what was known at the decision, and the first price someone paid for either side in the two hours after it (and in the two hours after that)."""
    c = duckdb.connect()
    t = MOMENTS[moment]
    cut = f"and moment < '{hide}'" if hide else ""
    q = f"""with m as (select ticker, event, day, series, result = 'yes' as won, {t} as t0 from '{folder}/markets.parquet' where day between '{span[0]}' and '{span[1]}' and regexp_matches(series, '{KINDS}')),
      x as (select m.ticker, moment, yes, n, bought_yes, t0 from '{folder}/trades.parquet' t join m using (ticker) where moment between t0 - interval 48 hour and t0 + interval 4 hour {cut})
      select ticker, any_value(event) as event, any_value(day) as day, any_value(series) as series, any_value(won) as won,
        arg_max(yes, moment) filter (moment <= t0 and moment > t0 - interval 24 hour) as price, arg_max(yes, moment) filter (moment <= t0 - interval 24 hour) as before,
        sum(n) filter (moment <= t0 and moment > t0 - interval 24 hour) as traded,
        arg_min(yes, moment) filter (bought_yes and moment > t0 and moment <= t0 + interval 2 hour) as yes1, arg_min(100 - yes, moment) filter (not bought_yes and moment > t0 and moment <= t0 + interval 2 hour) as no1,
        arg_min(yes, moment) filter (bought_yes and moment > t0 + interval 2 hour) as yes2, arg_min(100 - yes, moment) filter (not bought_yes and moment > t0 + interval 2 hour) as no2
      from x join m using (ticker, t0) group by ticker"""
    d = c.execute(q).df()
    return d[(d.traded >= 100) & d.price.notna()].sort_values(["day", "ticker"]).reset_index(drop=True)


def bets(d, player, n):
    """+1 to buy yes, -1 to buy no, 0 for nothing. Uses only prices from before the decision."""
    p, move = d.price, d.price - d.before
    if player == "unlikely":
        return -((p <= n) & (p >= 2)).astype(int)
    if player == "likely":
        return ((p >= n) & (p <= 98)).astype(int)
    if player == "toss":
        return -((p >= n) & (p <= 100 - n)).astype(int)
    if player == "all":
        return -((p >= 2) & (p <= 98)).astype(int)
    return np.sign(move).where((move.abs() >= n) & p.between(5, 95), 0).fillna(0).astype(int)


def line(d, span, player, n, times=1, late=False):
    """Daily result as a share of the money. A bet needs someone who really paid for that side; we pay `SLIP` cents more and the exchange's fee."""
    s = bets(d, player, n).to_numpy()
    k = "2" if late else "1"
    paid = np.where(s > 0, d[f"yes{k}"], d[f"no{k}"]) + SLIP * times
    ok = (s != 0) & np.isfinite(paid) & (paid <= 99)
    e = d[ok].assign(paid=paid[ok] / 100, s=s[ok])
    fee = np.ceil(7 * e.paid * (1 - e.paid)) / 100 * times             # rounded up to a whole cent a contract, on the safe side
    win = np.where(e.s > 0, e.won, ~e.won.astype(bool)).astype(float)
    made = (win - e.paid - fee) / (e.paid + fee)
    w = np.minimum(EACH, EVENT / e.groupby("event").ticker.transform("size"))
    w = w / np.maximum(w.groupby(e.day).transform("sum"), 1)          # never more than all the money on one day
    days = pd.date_range(*span)
    x = (w * made).groupby(pd.to_datetime(e.day)).sum().reindex(days).fillna(0)
    return x, dict(bets=int(len(e)), days=float((x != 0).mean()), money=float(w.groupby(e.day).sum().mean()), cost=100 * float((w * (SLIP * times / 100 + fee) / (e.paid + fee)).sum() / len(days) * 365), hit=float(win.mean()), price=float(e.paid.mean()))


def pay(x):
    return float(x.mean() / x.std() * 365 ** .5) if x.std() > 0 else 0.0


def team(lines):
    """Equal risk, set monthly from the past year."""
    R = pd.concat(lines, axis=1)
    if R.shape[1] == 1:
        return R.iloc[:, 0]
    v = (1 / R.rolling(365, min_periods=60).std().shift(1)).replace(np.inf, np.nan).where(pd.Series(R.index.day == 1, R.index)).ffill().fillna(0)
    return (R.to_numpy() * v.div(v.sum(axis=1).replace(0, 1), axis=0)).sum(axis=1)


def years(x):
    return {int(y): round(100 * float(g.sum()), 1) for y, g in x.groupby(x.index.year)}


def alike(x, other):
    """By week, because the bets settle at another hour than the share market."""
    return float(x.resample("W").sum().corr(other.reindex(x.index).fillna(0).resample("W").sum()))


def growth(x):
    lo, hi = 0.0, 20.0
    for _ in range(40):
        k = (lo + hi) / 2
        v = (1 + k * x).clip(lower=1e-9).cumprod()
        lo, hi = (k, hi) if (1 - v / v.cummax().clip(lower=1)).max() < .2 else (lo, k)
    return 100 * (float((1 + lo * x).clip(lower=1e-9).prod()) ** (365 / len(x)) - 1), lo


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    for k in ("odds", "index", "bot"):
        ap.add_argument(f"--{k}", required=True, type=Path)
    for k in ("test", "search", "check"):
        ap.add_argument(f"--{k}", action="store_true")
    a = ap.parse_args()
    if a.test:                                                         # hides the future and works out the costs; shows no results
        T, H = table(a.odds, SEARCH, "today"), table(a.odds, SEARCH, "today", "2023-03-10 15:00")
        both = T[T.day < "2023-03-10"].merge(H, on="ticker", suffixes=("", "_h"))
        print("contracts:", T.groupby(T.day.dt.year).size().to_dict(), "; decisions that change when the future is hidden:", sum(int((bets(both, p, PLAYERS[p][1][0]) != bets(both[["ticker", "price_h", "before_h"]].rename(columns=dict(price_h="price", before_h="before")), p, PLAYERS[p][1][0])).sum()) for p in PLAYERS), "of", len(both))
        for p in [*PLAYERS, "all"]:
            i = line(T, SEARCH, p, PLAYERS.get(p, (0, (0,)))[1][0])[1]
            print(p, "bets %d, on %.0f%% of days, money at work on those days %.0f%%, costs a year %.1f%%, middle price paid %.2f" % (i["bets"], 100 * i["days"], 100 * i["money"], i["cost"], i["price"]))
        print("contracts traded in the day before a decision, tenth/half/nine tenths:", T.traded.quantile([.1, .5, .9]).to_dict())
        raise SystemExit
    span, bar = (SEARCH, BAR) if a.search else (CHECK, CHECK_BAR)
    if a.check and (CHECKED.exists() or not json.loads(FOUND.read_text())["locked"]):
        raise SystemExit("Nothing locked, or already opened once.")
    T = {m: table(a.odds, span, m) for m in (["today"] if a.check else MOMENTS)}
    spx = pd.read_pickle(a.index).SPY.pct_change()
    L = {}
    for p, (_, settings) in PLAYERS.items():
        for n in settings if a.search else settings[:1]:
            L[p, n], L[p, n, "i"] = line(T["today"], span, p, n)
        L[p, "double"], L[p, "late"] = line(T["today"], span, p, settings[0], 2)[0], line(T["today"], span, p, settings[0], 1, True)[0]
        for m in ("later", "eve") if a.search else ():
            L[p, m] = line(T[m], span, p, settings[0])[0]
    everything = pay(line(T["today"], span, "all", 0)[0])

    def rate(t, bar):
        main = [L[p, PLAYERS[p][1][0]] for p in t]
        x = team(main)
        r = dict(team=list(t), pay=pay(x), double=pay(team([L[p, "double"] for p in t])), late=pay(team([L[p, "late"] for p in t])), with_sp=alike(x, spx), years=years(x), all=everything)
        r["growth"], r["size"] = growth(x)
        r["good_years"] = 100 * float(np.mean([v > 0 for v in r["years"].values()]))
        r["checks"] = dict(pay=r["pay"] >= bar["pay"], double=r["double"] >= bar["double"], late=r["late"] >= bar["late"], own_way=r["with_sp"] <= bar["alike"], years=r["good_years"] >= bar["years"])
        if "near" in bar:
            r["near"] = float(np.median([pay(team([L[q, PLAYERS[q][1][0]] if q != p else L[p, s] for q in t])) for p in t for s in (*PLAYERS[p][1][1:], "later", "eve")]))
            r["checks"].update(near=r["near"] >= bar["near"], beats_all=r["pay"] >= everything + bar["lead"])
        return r, x

    if a.search:
        for p in PLAYERS:
            for n in PLAYERS[p][1]:
                i = L[p, n, "i"]
                print(f"{p:9s}{n:3d} gain for the risk {pay(L[p, n]):5.2f}, bets {i['bets']}, won {100 * i['hit']:.1f}% at {100 * i['price']:.1f} cents, years {years(L[p, n])}")
            print("          later %.2f, the afternoon before %.2f, double costs %.2f, two hours late %.2f" % tuple(pay(L[p, k]) for k in ("later", "eve", "double", "late")))
        print("against everything: %.2f" % everything)
        rows = [rate(t, BAR)[0] for k in range(1, 5) for t in itertools.combinations([p for p in PLAYERS if L[p, "double"].mean() > 0], k)]
        rows.sort(key=lambda r: -r["near"])
        locked = []
        for r in rows:
            if all(r["checks"].values()) and len(locked) < 3 and all(len(set(r["team"]) ^ set(q["team"])) >= 2 for q in locked):
                locked.append(r)
        FOUND.write_text(json.dumps(dict(years=" to ".join(SEARCH), players={f"{k[0]} {k[1]}": dict(pay=pay(v), **(L.get((*k, "i")) or {})) for k, v in L.items() if len(k) == 2}, locked=locked, teams=rows), indent=1, default=float))
        for r in rows[:6]:
            print(json.dumps(r, default=float))
        print("locked:", [r["team"] for r in locked])
    else:
        z = np.load(a.bot)
        b = pd.Series(z["v"], z["d"]).groupby(level=0).last()
        b.index = pd.to_datetime(b.index, unit="D")
        out = []
        for q in json.loads(FOUND.read_text())["locked"]:
            r, x = rate(q["team"], CHECK_BAR)
            bot = b.reindex(x.index).ffill().pct_change().fillna(0)
            r.update(with_bot=alike(x, bot), bot_pay=pay(bot), both_pay=pay(bot / bot.std() + x / x.std()))
            r["checks"].update(own_way=max(r["with_sp"], r["with_bot"]) <= bar["alike"], helps_the_bot=r["both_pay"] > r["bot_pay"], beats_all=r["pay"] > everything)
            r["passed"] = all(r["checks"].values())
            out.append(r)
            print(json.dumps(r, default=float))
        CHECKED.write_text(json.dumps(dict(years=" to ".join(CHECK), opened="2026-12-26", rows=out), indent=1, default=float))
