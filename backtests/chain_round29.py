"""Search round 29: own Bitcoin or stay out, going by what its owners do. Plan: results/plans/2026-12-25_Search_Round29_plan.md

Plain English: every Bitcoin payment is public. So we can see whether old coins start moving, whether more people use the network, whether miners switch machines off and whether big wallets fill up.

Usage:  Kaggle datasets, unzipped: maketocom/bitcoin-onchain-statistics to CHAIN, mczielinski/bitcoin-historical-data (Bitstamp minutes) to BITSTAMP.zip
        python backtests/chain_round29.py --chain CHAIN --bitstamp BITSTAMP.zip --bot /tmp/s1/bot_1.npz --test | --search | --luck 0 40 | --check
"""
import argparse
import itertools
import json
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

from futures_round14 import fit as fit261  # the size for a 20% worst drop

RESULTS = Path(__file__).resolve().parents[1] / "results"
FOUND, CHECKED = RESULTS / "2026-12-25_Search_Round29_practice.json", RESULTS / "2026-12-25_Search_Round29_check.json"
FIRST, SECOND, NEW = ("2013-01-01", "2018-03-31"), ("2018-04-01", "2022-12-31"), ("2023-01-01", "2025-12-31")
YEAR, COST, TRIES = 365, .001, 1000                                   # 0.10% for every purchase or sale
PLAYERS = dict(patient=("own while few old coins are moving", (730, 365, 1095)), crowd=("own while more people use the network", (365, 180, 730)), miners=("own while miners add machines", (30, 20, 45)), whales=("own while big wallets fill up", (90, 45, 180)))


def load(chain, bitstamp, end):
    """Daily closes (midnight UTC) and the chain's daily records, nothing after `end`."""
    end = pd.Timestamp(end)
    with zipfile.ZipFile(bitstamp) as z, z.open("btcusd_1-min_data.csv") as f:
        m = pd.read_csv(f, usecols=["Timestamp", "Close"])
    m = m[m.Timestamp < (end + pd.Timedelta(days=1)).timestamp()].dropna()
    price = m.groupby((m.Timestamp // 86400).astype(int)).Close.last()
    price.index = pd.to_datetime(price.index, unit="D")
    read = lambda n: pd.read_csv(chain / f"bitcoin_{n}_daily.csv", parse_dates=["date"]).set_index("date").loc["2011":end]  # noqa: E731
    age, size = read("supply_by_age"), read("supply_by_wallet_size")
    D = pd.DataFrame(dict(young=age.under_1_day_pct + age["1_day_to_1_week_pct"] + age["1_week_to_1_month_pct"], users=read("addresses").active_addresses, power=read("mining").hashrate_7d_avg_eh_s, big=size["100_to_1000_btc_pct"] + size["1000_to_10000_btc_pct"]))
    return price.asfreq("D").ffill(), D


def signal(D, player, n):
    if player == "patient":                                           # out when the share of coins moved in the last month is among the highest quarter of the past n days
        x = D.young.rolling(30).mean()
        s = x <= x.rolling(n, min_periods=int(n * .7)).quantile(.75)
    elif player == "crowd":
        s = D.users.rolling(30).mean() > D.users.rolling(n, min_periods=int(n * .7)).mean()
    elif player == "miners":
        s = D.power.rolling(n).mean() > D.power.rolling(2 * n).mean()
    else:
        x = D.big.rolling(7).mean()
        s = x > x.shift(n)
    return s.astype(float)


class Book:
    def __init__(self, price, D, span):
        self.r = price.pct_change().fillna(0)
        self.days = self.r.loc[span[0]:span[1]].index
        self.x = self.r.reindex(self.days).to_numpy()
        self.pos = {}
        for p in PLAYERS:
            for n in PLAYERS[p][1]:
                s = signal(D, p, n).shift(1).reindex(self.r.index)    # Sunday's decision knows the records up to Saturday
                s = s.where(self.r.index.dayofweek == 6).ffill().fillna(0)
                self.pos[p, n] = s.shift(2).fillna(0).reindex(self.days).to_numpy()        # bought at Monday's close, earning from Tuesday

    def team(self, keys):
        return np.mean([self.pos[k] for k in keys], axis=0)

    def earn(self, pos, times=1):
        return pos * self.x - np.abs(np.diff(pos, prepend=pos[0])) * COST * times


def pay(x):
    return float(np.mean(x) / np.std(x) * YEAR ** .5) if np.std(x) > 0 else 0.0


def fit(x):
    g, d, k = fit261(x)
    return 100 * ((1 + g / 100) ** (YEAR / 261) - 1), d, min(k, 20)


def late(B, pos, tries, rng):
    """Share of the same position, moved in time by chance, that it beats on gain for the risk."""
    real = pay(B.earn(pos))
    return 100 * float(np.mean([real > pay(B.earn(np.roll(pos, k))) for k in rng.integers(60, len(pos) - 60, tries)]))


def reshuffled(x, h, rng, block=30, tries=500):
    """Share of reshuffled histories (blocks of 30 days, same days for both) in which the team grows faster than holding at the same 20% drop."""
    n, won = len(x), 0
    for _ in range(tries):
        i = (rng.integers(0, n, n // block + 1)[:, None] + np.arange(block)).ravel()[:n] % n
        won += fit(x[i])[0] > fit(h[i])[0]
    return 100 * won / tries


def row(B, names, tries):
    main = [(p, PLAYERS[p][1][0]) for p in names]
    pos = B.team(main)
    x = B.earn(pos)
    g, d, k = fit(x)
    h = fit(B.x)[0]
    near = [fit(B.earn(B.team([m if m[0] != p else (p, s) for m in main])))[0] for p in names for s in PLAYERS[p][1][1:]]
    y = {int(v): round(100 * float(np.prod(1 + x[B.days.year == v]) - 1), 1) for v in np.unique(B.days.year)}
    return dict(growth=g, drop=d, size=k, hold=h, pay=pay(x), hold_pay=pay(B.x), double=fit(B.earn(pos, 2))[0], near=float(np.mean([v > h for v in near])), owned=100 * float(pos.mean()), changes=float(np.abs(np.diff(pos)).sum() / len(pos) * YEAR), total=100 * float(np.prod(1 + x) - 1), hold_total=100 * float(np.prod(1 + B.x) - 1),
                late=late(B, pos, tries, np.random.default_rng(1)), years=y)


def good(r, luck):
    return bool(r["growth"] >= max(1.1 * r["hold"], 10) and r["pay"] >= .7 and r["double"] > r["hold"] and r["near"] >= .5 and r["late"] >= luck)


def judge(A, B, tries, shuffle=True):
    rows = []
    for n in range(1, 5):
        for t in itertools.combinations(PLAYERS, n):
            q = dict(team=list(t), first=row(A, t, tries), second=row(B, t, tries))
            q["passed"] = good(q["first"], 80) and good(q["second"], 80)
            if q["passed"] and shuffle:
                for k, S in (("first", A), ("second", B)):
                    q[k]["reshuffled"] = reshuffled(S.earn(S.team([(p, PLAYERS[p][1][0]) for p in t])), S.x, np.random.default_rng(2))
                q["passed"] = min(q["first"]["reshuffled"], q["second"]["reshuffled"]) >= 80
            rows.append(q)
    rows.sort(key=lambda q: -min(q["first"]["pay"], q["second"]["pay"]))
    locked = []
    for q in rows:
        if q["passed"] and len(locked) < 3 and all(len(set(q["team"]) ^ set(o["team"])) >= 2 for o in locked):
            locked.append(q)
    return rows, locked


def bot(path, B, x):
    """The Bitcoin bot on the same days: its growth at the same drop, the team's, and how much they move together."""
    z = np.load(path)
    b = pd.Series(z["v"], z["d"]).groupby(level=0).last()
    b.index = pd.to_datetime(b.index, unit="D")
    i = B.days >= "2018-07-01"
    b = b.reindex(B.days).ffill().pct_change().fillna(0).to_numpy()[i]
    return dict(bot_growth=fit(b)[0], team_growth=fit(x[i])[0], with_bot=float(np.corrcoef(b, x[i])[0, 1]))


def short(q):
    return {k: (round(float(v), 2) if isinstance(v, (float, np.floating)) else short(v) if isinstance(v, dict) and k != "years" else v) for k, v in q.items()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--chain", type=Path, required=True)
    ap.add_argument("--bitstamp", type=Path, required=True)
    ap.add_argument("--bot", type=Path)
    for k in ("test", "search", "check"):
        ap.add_argument(f"--{k}", action="store_true")
    ap.add_argument("--luck", type=int, nargs=2)
    a = ap.parse_args()
    if a.check:
        if CHECKED.exists():
            raise SystemExit("The kept-aside years were already opened. No second look.")
        locked = json.loads(FOUND.read_text())["locked"]
        if not locked:
            raise SystemExit("Nothing is locked, so the kept-aside years stay closed.")
        B, out = Book(*load(a.chain, a.bitstamp, NEW[1]), NEW), []
        for q in locked:
            r = dict(team=q["team"], **row(B, q["team"], TRIES))
            r.update(bot(a.bot, B, B.earn(B.team([(p, PLAYERS[p][1][0]) for p in q["team"]]))))
            r["checks"] = {k: bool(v) for k, v in dict(growth=r["growth"] >= max(1.1 * r["hold"], 10), pay=r["pay"] >= .7, double=r["double"] > r["hold"], timing=r["late"] >= 90, years=min(r["years"].values()) > 0).items()}
            r["counts"] = bool(r["team_growth"] >= 1.1 * r["bot_growth"] and r["with_bot"] <= .6)
            r["passed"] = all(r["checks"].values())
            print("PASS" if r["passed"] else "miss", short(r))
            out.append(r)
        CHECKED.write_text(json.dumps(dict(years="2023 to 2025", opened="2026-12-25", rows=out), indent=1, default=float) + "\n")
        return
    price, D = load(a.chain, a.bitstamp, SECOND[1])
    A, B = Book(price, D, FIRST), Book(price, D, SECOND)
    if a.test:                                                        # hides the future and works out the costs; shows no results
        cut = Book(price[:"2020-06-30"], D[:"2020-06-30"], ("2018-04-01", "2020-06-30"))
        for k in B.pos:
            print(k, "hiding the future changes %d days" % int((B.pos[k][:len(cut.days)] != cut.pos[k]).sum()), "; purchases and sales a year %.1f and %.1f" % tuple(np.abs(np.diff(S.pos[k])).sum() / len(S.days) * YEAR for S in (A, B)), "; share of days owned %.0f%% and %.0f%%" % tuple(100 * S.pos[k].mean() for S in (A, B)))
        print("days without a price", int(price.loc["2013":].isna().sum()), "records missing", D.loc["2012":].isna().sum().to_dict(), "largest day", float(A.r.loc["2013":].abs().max()))
    if a.search:
        rows, locked = judge(A, B, TRIES)
        for (p, n) in A.pos:
            print(f"{p:8s}{n:5d}", *["pay %.2f growth %.1f%% (holding %.2f, %.1f%%)" % (pay(S.earn(S.pos[p, n])), fit(S.earn(S.pos[p, n]))[0], pay(S.x), fit(S.x)[0]) for S in (A, B)], sep=" | ")
        for q in rows[:6]:
            print("  best by the weaker stretch", short(q))
        print("teams", len(rows), "passed", sum(q["passed"] for q in rows))
        for q in locked:
            q["bot"] = bot(a.bot, B, B.earn(B.team([(p, PLAYERS[p][1][0]) for p in q["team"]])))
            print("LOCKED", short(q))
        FOUND.write_text(json.dumps(dict(plan="results/plans/2026-12-25_Search_Round29_plan.md", years=[FIRST, SECOND], versions={f"{p} {n}": [dict(pay=pay(S.earn(S.pos[p, n])), growth=fit(S.earn(S.pos[p, n]))[0]) for S in (A, B)] for p, n in A.pos}, locked=locked, teams=rows), indent=1, default=float) + "\n")
    if a.luck:
        n = []
        for seed in range(*a.luck):
            rng = np.random.default_rng(seed)
            real = [dict(S.pos) for S in (A, B)]
            for S in (A, B):
                move = {p: int(rng.integers(60, len(S.days) - 60)) for p in PLAYERS}
                S.pos = {k: np.roll(v, move[k[0]]) for k, v in S.pos.items()}
            n.append(len(judge(A, B, 200)[1]))
            A.pos, B.pos = real
        print("luck seeds", a.luck, "searches that locked something:", sum(v > 0 for v in n), "of", len(n))


if __name__ == "__main__":
    main()
