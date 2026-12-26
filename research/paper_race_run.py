"""The paper race: works out what the eight locked runners did on new prices. No order is ever placed, on any account.

Plain English: once a month, when the free price files of the past month are out, this downloads them, replays the locked rules and adds one line per runner per week to the
log. Rules, costs and sizes come from the lock file and the scripts of the search rounds; nothing is chosen here. Terms: docs/paper-race.md.

The players need about a year of earlier prices to warm up, and that year is 2026, which is sealed. So any month after December 2025 is refused unless --warm-up-2026 is given.
USE THAT SWITCH ONLY AFTER RUDOLPH HAS SAID YES. Even then nothing before 1 January 2027 is ever scored, printed or saved. The race loses nothing by waiting for the
answer: the rules are locked and the price files stay online, so the lines come out the same later.

Two differences from the backtest: the Bitcoin bot runs on Binance's minute prices, because Exness has no free price file (the ETH bot always did), and markets that no
runner trades get made-up stand-in prices, so that their 2026 prices stay unopened.

Usage:  python research/paper_race_run.py --out /tmp/race --until 2027-01 --warm-up-2026 --fetch --score
        python research/paper_race_run.py --out /tmp/replay --until 2025-12 --fetch                                  (a rehearsal on years already used)
        python research/paper_race_run.py --out /tmp/replay --until 2025-12 --rehearse-from 2023-01-01               (prints, never touches the log)
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backtests"))
LOCK = json.loads((ROOT / "results" / "2026-12-25_Paper_race_lock.json").read_text())
LOCK["runners"].update(json.loads((ROOT / "results" / "2026-12-26_Paper_race_lock_added.json").read_text())["runners"])      # teams A and C, entered before the race began
LOCK["runners"].update(json.loads((ROOT / "results" / "2026-12-26_Paper_race_lock_fund.json").read_text())["runners"])      # the Nasdaq fund with the bot beside it (round 51), same day
LOCK["runners"].update(json.loads((ROOT / "results" / "2026-12-26_Paper_race_lock_mix.json").read_text())["runners"])      # the same fund with four earners beside it (round 53), same day
LOG = ROOT / "results" / "paper-race-log.csv"
START, OPEN_UNTIL = LOCK["scored_from"], "2025-12"
# the coins of round 4's fee player, fixed
COINS = "ADA ALGO ATOM BAND BCH BNB BTC ETC ETH ICX IOTA LINK LTC NEO OMG ONT QTUM TRX VET WAVES XLM XMR XRP XTZ ZEC ZIL".split()
FUNDS = ("QQQ", "TLT", "BIL", "SPY")                               # SPY for the index dips of team C
HALF, YEAR = 182, 365
HOLD_BACK = 7                                                       # days: the month-end bond trade is only seen once the next month has begun


def end_of(until):
    return pd.Period(until, "M").end_time.normalize() + pd.Timedelta(days=1)


def allowed(until, warm_up):
    if until > OPEN_UNTIL and not warm_up:
        raise SystemExit("Stopped: this would read 2026 prices, which are sealed. It needs Rudolph's yes first, then the switch --warm-up-2026.")


def fetch(out, until):
    import coin_data as CD
    import perp_data as PD
    import search_data as SD
    import search_data2 as D2
    import team_data as TD3
    CD.LAST = PD.LAST = until
    SD.END = end_of(until)
    TD3.FUNDS = FUNDS
    if out.exists() and any(out.iterdir()):
        raise SystemExit(f"{out} is not empty. Use a new folder, so that old and new files never mix.")
    (out / "coins").mkdir(parents=True)
    with cf.ThreadPoolExecutor(24) as pool:
        for c in ("BTC", "ETH"):
            CD.fetch(c, out / "coins", pool)
        SD.coins(out, pool, [c for c in COINS if c != "BTC"])
        D2.bitcoin(out, pool)
        for c in COINS:
            TD3.futures(out, pool, c)
            D2.funding(out, pool, c)
        TD3.funds(out)
        TD3.gold(out, pool)
    PD.fetch(out / "perps")


def complete(out, until):
    """The last day of the month must be there in every file that still trades, or the month isn't finished yet."""
    last = (end_of(until) - pd.Timedelta(days=1))
    day = lambda f: pd.Timestamp(int(np.load(f)["t"][-1]), unit="s").normalize()  # noqa: E731
    late = [c for c in ("BTC", "ETH") for f in (out / "sealed" / f"{c}.npz", out / "sealed" / "extra" / f"PERP_{c}.npz", out / "sealed" / "extra" / f"FUND_{c}.npz") if day(f) < last]
    late += [f for f in FUNDS + ("XAUUSD",) if day(out / "sealed" / f"{f}.npz") < last - pd.Timedelta(days=5)]
    late += ["coin futures"] * (pd.read_pickle(out / "perps" / "close.pkl").index[-1] < last)
    if late:
        raise SystemExit(f"The files of {until} are not complete yet: {sorted(set(late))}. Try again in a few days.")


def book(out, start, until, times=1):
    """The locked rules on the downloaded prices: every player's daily result, from `start` to the end of `until`."""
    import btc_hold_switch_v1 as B
    import team_round13 as R
    import team_round3 as T
    import team_round4 as U
    import team_round5 as V
    end = str(end_of(until).date())
    B.L.HOLDOUT = end
    folder, load, pool4 = out / "sealed", T.load, V.U_POOL
    if not (out / f"bot_{times}.npz").exists():
        z = np.load(out / "coins" / "BTC.npz")
        mk = B.Market(B.X.load_coin(out / "coins", "BTC"), B.daily(z["t"], z["c"]))
        mk.fee = mk.fee * times
        v, facts = B.yardsticks(mk, False)["bot"]
        np.savez(out / f"bot_{times}.npz", d=mk.days[mk.j0:], v=v, trades=np.array([mk.days[x[0]] for x in facts["bot"]]))

    def stand_in(where, name):
        if (where / f"{name}.npz").exists():
            return load(where, name)
        assert name not in COINS + list(FUNDS) + ["XAUUSD"], f"{name} is missing"
        d = np.arange(T.day("2015-01-01"), T.day(end))
        return pd.DataFrame({k: 100 + np.sin(d) for k in "ohlc"}, index=d * 86400)

    def pool(a, where, stop, times=1, fee_share=1.0):
        days, r, on, ent = pool4(a, where, stop, times, fee_share)
        for k in ("bonds", "coinhold"):                              # as in round 5: the money limit counts only days with an open position
            on[k] = (r[k] != 0).astype(float)
        h = R.helper(a, stop, times).reindex(days)
        return days, r.assign(helper=h.fillna(0)), on.assign(helper=h.notna().astype(float)), {**ent, "helper": np.array([])}

    a = argparse.Namespace(data=out, coins=out / "coins", perps=out / "perps", long=out / "long", exness=None)
    a.long.mkdir(exist_ok=True)
    pd.DataFrame({"RF": 0.0}, pd.date_range("2019-01-01", end)).to_pickle(a.long / "market.pkl")      # only used for holding, never for the helper
    T.load, U.pool = stand_in, pool
    try:
        b = V.Book(a, folder, start, end, times, 1.0)
        b.fund, b.bot = alone(out)
        _, r, on, _ = pool(a, folder, end, times)
        r.index = on.index = pd.to_datetime(r.index, unit="D")
        paid = on["carry"].fillna(0)
        b.parts = r[["bot", "eth", "carry", "helper"]].copy()          # results per unit of size; the fees pay for their trading and for borrowed money, as in round 53
        b.parts["carry"] = r["carry"] * paid - paid * .01 / 365 - paid.diff().abs().fillna(0) * T.COST["carry"] * times
        return b
    finally:
        T.load, U.pool = load, pool4


def alone(out):
    """Daily results of the Nasdaq fund (dividends included) and of the bot at 0.25% risk, each by itself."""
    f, z = np.load(out / "sealed" / "QQQ.npz"), np.load(out / "bot_1.npz")
    f = pd.Series(f["c"], pd.to_datetime(f["t"], unit="s").normalize()).groupby(level=0).last()
    v = pd.Series(z["v"], pd.to_datetime(z["d"], unit="D")).groupby(level=0).last()
    return f.pct_change(), v.pct_change()


def results(b):
    """Daily results of each runner at its locked size, without the last days of the month, which can still change."""
    import team_round4 as U
    x = {}
    for name, r in LOCK["runners"].items():
        if "bot_size" in r:                                          # the fund is never sold, the bot trades beside it
            x[name] = (b.fund.reindex(b.dates).fillna(0) + r["bot_size"] * b.bot.reindex(b.dates).fillna(0)).to_numpy()
            continue
        if "sizes" in r:                                             # the same, with more earners beside the fund
            x[name] = (b.fund.reindex(b.dates).fillna(0) + sum(k * b.parts[n].reindex(b.dates).fillna(0) for n, k in r["sizes"].items())).to_numpy()
            continue
        out = np.empty(len(b.rows))
        U.run(r["size"], b.idx(r["members"]), *b.arr, b.rows, out)
        x[name] = out / np.r_[1, out[:-1]] - 1
    return pd.DataFrame(x, b.dates).iloc[:-HOLD_BACK]


def weekly(x):
    """One line per runner for every full week, Sunday to Sunday."""
    rows = []
    for name in x:
        v = (1 + x[name]).cumprod()
        top = v.cummax().clip(lower=1)
        worst = (1 - v / top).cummax()
        for d in x.index[x.index.dayofweek == 6]:
            part = x[name][:d]
            rows.append(dict(week_to=str(d.date()), runner=name, days=len(part), week_pct=100 * ((1 + part.iloc[-7:]).prod() - 1), total_pct=100 * (v[d] - 1), worst_drop_pct=100 * worst[d]))
    return pd.DataFrame(rows).sort_values(["week_to", "runner"]).round(3).reset_index(drop=True)


def add(new, log=LOG):
    """Adds the new weeks. Old lines are never changed: if the replay disagrees with one, nothing is written."""
    if log.exists():
        old = pd.read_csv(log)
        both = old.merge(new, on=["week_to", "runner"], how="left", suffixes=("", "_now"))
        gap = (both.total_pct - both.total_pct_now).abs()
        if not (gap <= .05).all():
            bad = both[~(gap <= .05)].iloc[0]
            raise SystemExit(f"Stopped: {bad.runner}, week to {bad.week_to}, was logged at {bad.total_pct}% and is now {bad.total_pct_now}%. Find out why. If it was a bug, that runner starts again.")
        fresh = new[~(new.week_to + new.runner).isin(old.week_to + old.runner)]
        new = pd.concat([old, fresh])
    new.to_csv(log, index=False)
    return len(new)


def verdict(x, b):
    """The locked lines of docs/paper-race.md. The first line crossed counts, whatever happens later."""
    import team_round5 as V
    out = {}
    for name, r in LOCK["runners"].items():
        y = x[name]
        v = (1 + y).cumprod()
        drop = 100 * (1 - v / v.cummax().clip(lower=1))
        says, over = "still running", np.flatnonzero(drop > r["out_at_any_time_drop_pct"])
        deep = over[0] + 1 if len(over) else 10 ** 9
        if deep <= min(len(y), YEAR):
            says = f"OUT on {y.index[deep - 1].date()}: dropped too far"
        if len(y) >= HALF and deep > HALF and 100 * (v.iloc[HALF - 1] - 1) < r["out_at_six_months_below_pct"]:
            says = "OUT after six months: result too low"
        if len(y) >= YEAR and says == "still running":
            z = y.iloc[:YEAR]
            pay = float(z.mean() / z.std(ddof=0) * YEAR ** .5)
            if "bot_size" in r:                                      # this one only has to be better for its risk than the fund alone
                f = b.fund.reindex(z.index).fillna(0)
                out[name] = ("PASS" if pay > f.mean() / f.std(ddof=0) * YEAR ** .5 else "missed") + f" after 12 months, gain for its risk {pay:.2f}"
                continue
            if "sizes" in r:                                         # this one has to be better for its risk than the simpler version, which has only the bot beside the fund
                f = x[r["beats"]].iloc[:YEAR]
                out[name] = ("PASS" if pay > f.mean() / f.std(ddof=0) * YEAR ** .5 else "missed") + f" after 12 months, gain for its risk {pay:.2f}"
                continue
            ok = pay >= r["pass_risk_pay_after_a_year"]
            if name != "helper alone":                              # a team must also beat the bot and holding at the same worst drop, over the same 12 months
                keep, b.rows = b.rows, b.rows[:YEAR]
                d, g = 100 * float((1 - (1 + z).cumprod() / (1 + z).cumprod().cummax().clip(lower=1)).max()), 100 * ((1 + z).prod() ** (365.25 / YEAR) - 1)
                ok = ok and all(g > np.interp(d, V.GRID, q) for q in b_yard(b).values())
                b.rows = keep
            says = ("PASS" if ok else "missed") + f" after 12 months, gain for its risk {pay:.2f}"
        out[name] = says
    return out


def b_yard(b):
    keep, b.dates = b.dates, b.dates[:len(b.rows)]
    try:
        return b.yardsticks()
    finally:
        b.dates = keep


def score(out, until, start=START, log=LOG):
    if until < start[:7]:
        raise SystemExit(f"The race starts on {start}.")
    complete(out, until)
    b = book(out, start, until)
    x = results(b)
    assert str(x.index[0].date()) == start
    print(add(weekly(x), log), "lines in the log")
    print(weekly(x).groupby("runner").tail(1).to_string(index=False))
    print(verdict(x, b))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True, help="a new folder for the prices")
    ap.add_argument("--until", required=True, help="last month, such as 2027-01")
    ap.add_argument("--warm-up-2026", action="store_true", help="only after Rudolph's yes")
    ap.add_argument("--fetch", action="store_true")
    ap.add_argument("--score", action="store_true", help="add the new weeks to the log")
    ap.add_argument("--rehearse-from", help="replay old years; needs --until 2025-12 or earlier")
    a = ap.parse_args()
    allowed(a.until, a.warm_up_2026)
    if a.fetch:
        fetch(a.out, a.until)
    if a.rehearse_from:
        if a.until > OPEN_UNTIL:
            raise SystemExit("A rehearsal must end in 2025 or earlier.")
        complete(a.out, a.until)
        b = book(a.out, a.rehearse_from, a.until)
        x = results(b)
        x.to_pickle(a.out / f"rehearsal_{a.rehearse_from}.pkl")
        print(weekly(x).groupby("runner").tail(1).to_string(index=False))
        print(verdict(x, b))
    if a.score:
        score(a.out, a.until)


if __name__ == "__main__":
    main()
