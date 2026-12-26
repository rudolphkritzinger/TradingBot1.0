"""The Bitcoin and ETH fee player by itself, with an emergency exit. Plan and pass bar: results/plans/2026-12-26_Fee_player_plan.md

Plain English: own the coin, sell a never-ending contract on the same number of coins, collect the fee while it is worth it, and close
both sides when the fee turns negative or the pair has lost 2%.

Usage:  python backtests/fee_player_v1.py --out /tmp/g26 --fetch      hourly contract prices (coin prices and fees: paper_race_run.py --fetch)
        python backtests/fee_player_v1.py --out /tmp/g26              the full backtest, lines 1 to 5
        python backtests/fee_player_v1.py --out /tmp/g26 --exam       line 6, once: Deribit, June to December 2019
"""
import argparse
import concurrent.futures as cf
import json
from pathlib import Path

import numpy as np
import pandas as pd
import requests

import coin_data as CD
import search_data2 as D2

ROOT = Path(__file__).resolve().parents[1]
FILE, EXAM = ROOT / "results/2026-12-26_Fee_player_v1.json", ROOT / "results/2026-12-26_Fee_player_v1_exam.json"
COINS, SHARE, COST, PANIC, STOP, PAUSE = ("BTC", "ETH"), .30, .0020, .01, .02, 7
OPEN_ABOVE, CLOSE_BELOW, DAYS = .05, 0.0, 7
START, SPLIT, END = "2020-01-01", "2023-07-01", "2026-11-24"          # END is the first moment not used
HOUR = pd.Timedelta(hours=1)


def fetch(out):
    CD.LAST = "2026-11"
    with cf.ThreadPoolExecutor(24) as pool:
        for c in COINS:
            base = f"data/futures/um/monthly/klines/{c}USDT/1h/"
            ms = D2.listed(base, r"1h-(\d{4}-\d\d)\.zip</Key>")
            rows = []
            for d in pool.map(lambda m: pd.read_csv(D2.read(f"{CD.BASE}/{base}{c}USDT-1h-{m}.zip"), header=None, usecols=[0, 4], dtype=str), ms):
                rows.append(d[d[0].str.isdigit()].astype(float))
            a = pd.concat(rows).to_numpy()
            np.savez(out / f"perp_1h_{c}.npz", t=np.where(a[:, 0] > 1e14, a[:, 0] / 1e6, a[:, 0] / 1e3).astype(np.int64), c=a[:, 1])
            print(c, len(a), flush=True)


def binance(out, coin):
    """Hourly table: price of the coin and of the contract at each moment, and the fee paid at that moment."""
    z = np.load(out / "coins" / f"{coin}.npz")
    spot = pd.Series(z["c"], pd.to_datetime((z["t"] + 1) * 60, unit="s"))                     # a minute's close is known at its end
    grid = pd.date_range(START, END, freq="h", inclusive="left")
    z = np.load(out / f"perp_1h_{coin}.npz")
    perp = pd.Series(z["c"], pd.to_datetime(z["t"], unit="s") + HOUR)
    z = np.load(out / "sealed" / "extra" / f"FUND_{coin}.npz")
    fee = pd.Series(z["v"], pd.to_datetime(z["t"], unit="s").round("h")).groupby(level=0).sum()
    x = pd.DataFrame(dict(spot=spot.reindex(grid, method="ffill", tolerance="3h"), perp=perp.reindex(grid, method="ffill", tolerance="3h")))
    holes = x.isna().any(axis=1)
    return x.ffill().assign(fee=fee.reindex(grid).fillna(0)), int(holes.sum())


def deribit(coin):
    ask = lambda what, **k: requests.get(f"https://www.deribit.com/api/v2/public/{what}", params=k, timeout=60).json()["result"]  # noqa: E731
    ms = lambda t: int(t.timestamp() * 1000)  # noqa: E731
    f, p = [], []
    for a in pd.date_range("2019-05-01", "2019-12-31", freq="14D"):
        b = a + pd.Timedelta(days=14)
        f += ask("get_funding_rate_history", instrument_name=f"{coin}-PERPETUAL", start_timestamp=ms(a), end_timestamp=ms(b))
        c = ask("get_tradingview_chart_data", instrument_name=f"{coin}-PERPETUAL", start_timestamp=ms(a), end_timestamp=ms(b), resolution="60")
        p += list(zip(c["ticks"], c["close"]))
    f = pd.DataFrame(f).drop_duplicates("timestamp")
    f.index = pd.to_datetime(f.timestamp, unit="ms").dt.round("h")
    p = pd.Series(dict(p)).sort_index()
    p.index = pd.to_datetime(p.index, unit="ms") + HOUR
    grid = pd.date_range(max(f.index.min(), pd.Timestamp("2019-05-01")), "2020-01-01", freq="h", inclusive="left")
    x = pd.DataFrame(dict(spot=f.index_price.reindex(grid, method="ffill", tolerance="3h"), perp=p.reindex(grid, method="ffill", tolerance="3h")))
    holes = x.isna().any(axis=1)
    return x.ffill().bfill().assign(fee=f.interest_1h.reindex(grid).fillna(0)), int(holes.sum())


def walk(x, start, cost=COST, above=OPEN_ABOVE, days=DAYS, always=False):
    """One coin. Hourly result as a share of the money set aside for it, and the list of trades. The size is brought back to that money every midnight."""
    s, p, f = x.spot.to_numpy(), x.perp.to_numpy(), x.fee.to_numpy()
    mean = x.fee.rolling(24 * days).sum().to_numpy() / days * 365                              # a year; includes the fee paid at this moment
    midnight, go = x.index.hour == 0, x.index >= start
    r, held, trades, wait = np.zeros(len(x)), np.zeros(len(x), bool), [], -1
    own = False
    for i in range(1, len(x)):
        if own:
            gain = (s[i] - s[i - 1] - (p[i] - p[i - 1]) + f[i] * p[i]) / s[i - 1]
            if midnight[i]:                                                                  # back to the set share of the account, both sides
                gain -= cost * abs(s[i] / s0 - 1)
                s0 = s[i]
            r[i], total, held[i] = gain, total + gain, True
            stop = not always and total <= -STOP
            if stop or (midnight[i] and not always and mean[i] < CLOSE_BELOW) or i == len(x) - 1:
                r[i] -= cost + (PANIC if stop else 0)
                trades.append((x.index[at], x.index[i], total - cost - (PANIC if stop else 0), "emergency" if stop else "fee"))
                own, wait = False, i + 24 * PAUSE if stop else i
        elif go[i] and midnight[i] and i > wait and np.isfinite(mean[i]) and (always or mean[i] > above):
            own, at, s0, total = True, i, s[i], -cost
            r[i] -= cost
    return pd.Series(r, x.index), pd.Series(held, x.index), trades


def account(tables, start, **k):
    """Account with 30% in each coin's pair, sizes reset daily."""
    w = {c: walk(x, start, **k) for c, x in tables.items()}
    r = sum(SHARE * v[0] for v in w.values())[start:]
    return r, pd.concat([v[1] for v in w.values()], axis=1)[start:].mean(axis=1), [(c, *t) for c, v in w.items() for t in v[2]]


grow = lambda r: 100 * float((1 + r).prod() - 1)  # noqa: E731


def drop(r):
    v = (1 + r).cumprod()
    return 100 * float((1 - v / v.cummax().clip(lower=1)).max())


def yearly(r):
    """Per year on the money set aside (60% of the account)."""
    n = (r.index[-1] - r.index[0]).total_seconds() / 86400 / 365.25
    return 100 * (float((1 + r / (SHARE * len(COINS))).prod()) ** (1 / n) - 1)


def backtest(out):
    got = {c: binance(out, c) for c in COINS}
    tables = {c: v[0] for c, v in got.items()}
    assert all(v[1] < 100 for v in got.values()), {c: v[1] for c, v in got.items()}
    r, held, trades = account(tables, START)
    r2, *_ = account(tables, START, cost=2 * COST)
    a, *_ = account(tables, START, always=True)
    z = np.load(out / "sealed" / "BIL.npz")
    bil = pd.Series(z["c"], pd.to_datetime(z["t"], unit="s").normalize()).groupby(level=0).last()
    tb = lambda a, b: 100 * ((bil[:b].iloc[-1] / bil[:a].iloc[-1]) ** (365.25 / (pd.Timestamp(b) - pd.Timestamp(a)).days) - 1)  # noqa: E731
    parts = {"first half": (START, SPLIT), "second half": (SPLIT, END)}
    cut = lambda x, p: x[p[0]:pd.Timestamp(p[1]) - HOUR]  # noqa: E731
    near = {f"above {o:.0%}, {d} days": round(yearly(account(tables, START, cost=2 * COST, above=o, days=d)[0]), 2) for o in (.03, .05, .08) for d in (3, 7, 14)}
    near_ok = {}
    for o in (.03, .05, .08):
        for d in (3, 7, 14):
            q = account(tables, START, cost=2 * COST, above=o, days=d)[0]
            near_ok[f"above {o:.0%}, {d} days"] = bool(grow(q) > 0 and all(grow(cut(q, p)) > 0 for p in parts.values()))
    years = {str(y): round(grow(g / (SHARE * 2)), 2) for y, g in r.groupby(r.index.year)}
    half = {n: dict(pair=round(yearly(cut(r, p)), 2), double_costs=round(yearly(cut(r2, p)), 2), treasury_bills=round(tb(*p), 2), share_of_time_open=round(100 * float(cut(held, p).mean()), 1)) for n, p in parts.items()}
    bar = {"1 double costs": bool(grow(r2) > 0 and all(v["double_costs"] > 0 for v in half.values())), "2 beats treasury bills": all(v["pair"] > v["treasury_bills"] for v in half.values()),
           "3 worst drop": drop(r) <= 3, "4 good years": sum(v > 0 for v in years.values()) >= 5, "5 neighbours": sum(near_ok.values()) >= 7}
    day = r.resample("D").sum()
    res = dict(plan="results/plans/2026-12-26_Fee_player_plan.md", prices="Binance, hourly, 2020 to 23 November 2026", hours_filled={c: v[1] for c, v in got.items()}, bar=bar,
               a_year_on_the_money_used=dict(whole=round(yearly(r), 2), double_costs=round(yearly(r2), 2), treasury_bills=round(tb(START, END), 2)), halves=half, years=years,
               treasury_years={str(y): round(tb(f"{y}-01-01", f"{y + 1}-01-01" if y < 2026 else END), 2) for y in range(2020, 2027)},
               worst_drop_pct_of_account=round(drop(r), 2), time_open_pct=round(100 * float(held.mean()), 1), trades=len(trades), emergency_exits=[(c, str(o), str(e), round(100 * g, 2)) for c, o, e, g, w in trades if w == "emergency"],
               worst_days_pct_of_account={str(d.date()): round(100 * v, 2) for d, v in day.nsmallest(5).items()}, neighbours_double_costs=near, neighbours_ok=near_ok,
               always_holding=dict(a_year=round(yearly(a), 2), worst_drop_pct_of_account=round(drop(a), 2)))
    FILE.write_text(json.dumps(res, indent=1, default=float) + "\n")
    print(json.dumps(res, indent=1, default=float))


def exam():
    if EXAM.exists():
        raise SystemExit("Already opened. There is no second look.")
    got = {c: deribit(c) for c in COINS}
    tables = {c: v[0] for c, v in got.items()}
    assert all(v[1] < 100 for v in got.values()), {c: v[1] for c, v in got.items()}
    r, held, trades = account(tables, "2019-06-01")
    r2, *_ = account(tables, "2019-06-01", cost=2 * COST)
    res = dict(prices="Deribit, hourly, June to December 2019", first_hour={c: str(x.index[0]) for c, x in tables.items()}, hours_filled={c: v[1] for c, v in got.items()}, passed=bool(grow(r) > 0 and drop(r) <= 3),
               total_pct_on_the_money_used=round(grow(r / (2 * SHARE)), 2), double_costs=round(grow(r2 / (2 * SHARE)), 2), worst_drop_pct_of_account=round(drop(r), 2),
               time_open_pct=round(100 * float(held.mean()), 1), trades=[(c, str(o), str(e), round(100 * g, 2), w) for c, o, e, g, w in trades], fee_a_year_pct={c: round(100 * float(x.fee["2019-06-01":].mean()) * 24 * 365, 1) for c, x in tables.items()})
    EXAM.write_text(json.dumps(res, indent=1, default=float) + "\n")
    print(json.dumps(res, indent=1, default=float))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--fetch", action="store_true")
    ap.add_argument("--exam", action="store_true")
    a = ap.parse_args()
    fetch(a.out) if a.fetch else exam() if a.exam else backtest(a.out)
