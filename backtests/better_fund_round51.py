"""Search round 51: can a bot improve on a strong fund? Plan: results/plans/2026-12-26_Search_Round51_plan.md

Plain English: part A takes the funds that look best today (the five strongest of the past three years, chosen again every year) and tries to hold them more cleverly.
Part B keeps the fund untouched and lets the Bitcoin bot trade beside it with the same money.

Usage:  data: python backtests/fund_data.py, long_data.py, team_data.py; Bitcoin minutes 2012 to 2018 as in round 29
        python backtests/better_fund_round51.py --test | --search | --luck 0 40 | --stack | --check
"""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

import two_stretch as T

RESULTS = Path(__file__).resolve().parents[1] / "results"
FOUND, STACK, CHECKED = (RESULTS / f"2026-12-26_Search_Round51_{k}.json" for k in ("practice", "bot_beside", "check"))
PLAYERS = dict(brake=(200, 100, 300), calm=(20, 10, 60), both=(200, 100, 300))
OLD, CHECK = (("1966-01-01", "1988-12-31"), ("1989-01-01", "2012-12-31")), ("2013-01-01", "2025-12-31")
COUNT, BACK, COST, MOST, LOAN, STEP = 5, 756, .001, 1.5, .01 / 252, .1
BETTER, SHARES = 1.25, (1 / 2, 1 / 3, 1)                              # 40% to 50% a year is 1.25 times; the bot's usual swing as a share of the fund's


class Basket:
    """The five strongest of the past three years, chosen on the last day of each year, equal money."""
    def __init__(self, r, cash, start, end, money=None):
        r = r[:end]
        self.r, self.cash = r, cash.reindex(r.index).ffill().fillna(0)
        self.t, self.start, self.end = r.index, start, end
        L = np.log1p(r.fillna(0)).cumsum()
        years = self.t.year.to_numpy()
        ends = np.flatnonzero(years[1:] != years[:-1])
        self.w, self.log = pd.DataFrame(np.nan, self.t, r.columns), []
        for i in ends:
            if i < BACK:
                continue
            ok = r.iloc[i - BACK + 1:i + 1].notna().mean() > .98
            if money is not None:                                     # real funds: the 100 most traded of that moment
                m = money.iloc[i - 125:i + 1].median().where(ok)
                ok &= m.rank(ascending=False) <= 100
            up = (L.iloc[i] - L.iloc[i - BACK]).where(ok).dropna().sort_values(ascending=False)
            got = []
            for s in up.index:                                        # twins of a fund already chosen are skipped
                if money is None or all(r[s].iloc[i - 251:i + 1].corr(r[g].iloc[i - 251:i + 1]) <= .95 for g in got):
                    got.append(s)
                if len(got) == COUNT:
                    break
            self.w.iloc[i] = 0.0
            self.w.loc[self.t[i], got] = 1 / COUNT
            self.log.append((str(self.t[i].date()), got))
        self.w = self.w.ffill().fillna(0)
        used = self.w.columns[(self.w > 0).any()]
        self.w, self.r = self.w[used], r[used]
        self.level = (1 + self.r.fillna(0)).cumprod()


class Book:
    def __init__(self, b):
        self.b, self.days = b, pd.date_range(b.start, b.end)
        self.kept = {}
        self.x = self.run(b.w * 1.0, 1, False)

    def spread(self, x):
        return pd.Series(x, self.b.t).reindex(self.days).fillna(0).to_numpy()

    def size(self, k):
        b, (n, d) = self.b, k
        s = pd.DataFrame(1.0, b.t, b.w.columns)
        if n in ("brake", "both"):
            s = (b.level > b.level.rolling(d).mean()).astype(float)
        if n in ("calm", "both"):
            m = d if n == "calm" else 20
            q = (b.r.rolling(BACK, min_periods=BACK // 2).std() / b.r.rolling(m).std()).clip(upper=MOST).to_numpy()
            held, old = np.zeros_like(q), np.zeros(q.shape[1])
            for i in range(len(q)):                                   # small changes are not traded
                v = np.nan_to_num(q[i])
                old = np.where(np.abs(v - old) > STEP, v, old)
                held[i] = old
            s = s * held
        return s

    def run(self, w, times, late):
        b = self.b
        h = w.shift(2 + late).fillna(0)                               # judged at a close, traded at the next close, earning from the day after
        x = (h * b.r.fillna(0).sub(b.cash, axis=0)).sum(axis=1) - (h.sum(axis=1) - 1).clip(lower=0) * LOAN
        return self.spread(x - times * COST * h.diff().abs().sum(axis=1))

    def line(self, k, times=1, late=False):
        q = (k, times, late)
        if q not in self.kept:
            self.kept[q] = self.run(self.b.w * self.size(k), times, late)
        return self.kept[q]

    def fake(self, rng, k):
        """The same sizes, moved to another time."""
        s = self.size(k)
        lo = int(self.b.t.searchsorted(pd.Timestamp(self.b.start)))
        v = s.to_numpy().copy()
        v[lo:] = np.roll(v[lo:], rng.integers(120, len(v) - lo - 120), axis=0)
        return self.run(self.b.w * v, 1, False)


def judge(books, players, never=()):
    """Which way of holding is a clear improvement (plan, part A)? One way at a time, no mixes."""
    j, rows = T.Joined(books), []
    for n in players:
        r, q = T.look(j, (n,), players, True), [T.look(b, (n,), players, True) for b in books]
        near = [T.fit(j.line((n, v)))[0] for v in players[n][1:]]
        ok = r["growth"] >= BETTER * r["hold"] and all(v["growth"] >= v["hold"] for v in q) and r["growth_double"] > r["hold"] and min(near) > r["hold"] and T.fit(j.line((n, players[n][0]), late=True))[0] > r["hold"]
        r["beats"] = None
        if ok:
            r = T.look(j, (n,), players)
            ok = r["beats"] >= 95
        r["neighbours"] = near
        rows.append(dict(team=(n,), helper=False, star=True, passed=bool(ok), normal_bar=bool(r["pay"] >= .7 and r["growth"] >= 10), whole=r, first=q[0], second=q[1]))
    rows.sort(key=lambda r: -r["whole"]["growth"])
    return rows, [r for r in rows if r["passed"]][:1]


def plain(days, x, cash=None):
    """What an account really makes, cash interest included: growth a year, worst drop."""
    v = np.cumprod(1 + x + (0 if cash is None else cash))
    return float(100 * (v[-1] ** (365.25 / len(v)) - 1)), float(100 * np.max(1 - v / np.maximum.accumulate(np.r_[1, v])[1:]))


def old_books(a):
    r = pd.read_pickle(a.long / "industries.pkl")["1960":]
    cash = pd.read_pickle(a.long / "market.pkl").RF
    return [Book(Basket(r, cash, *s)) for s in OLD]


def funds(a, end):
    """Closing prices of all funds as one table of daily returns: the snapshot until 2015, Alpaca from 2016 on."""
    c, m = pd.read_pickle(a.funds / "old_close.pkl"), pd.read_pickle(a.funds / "old_money.pkl")
    n, q = pd.read_pickle(a.funds / "new_close.pkl"), pd.read_pickle(a.funds / "new_money.pkl")
    r, s = c.pct_change(fill_method=None)["2009":], n.pct_change(fill_method=None)
    s.iloc[0] = r.reindex(s.index[:1]).iloc[0].reindex(s.columns)
    r = pd.concat([r[r.index < s.index[0]], s])
    m = pd.concat([m["2009":][lambda z: z.index < s.index[0]], q])
    ok = r.SPY.notna()
    return r[ok][:end], m[ok][:end].reindex(columns=r.columns)


def early_bot(a, times):
    """The demo bot's unchanged rules at 0.25% risk on Bitcoin from 2013 to March 2018 (engine of the chooser test)."""
    f = a.data / f"bot_early_{times}.npz"
    if not f.exists():
        import btc_chooser_v1 as C
        C.RISK = .0025
        C.World.signals = lambda *_: None
        d = pd.read_pickle(a.minutes)
        d = d[(d.index >= "2012-01-01") & (d.index < C.START)]
        t = d.index.to_numpy().astype("datetime64[m]").astype(np.int64)
        c = d.Close.to_numpy(float)
        m = C.L.M1("COIN", t, *(d[k].to_numpy(float) for k in ("Open", "High", "Low")), c, c * C.L.COSTS["COIN"]["spread_pct"] / 100)
        w = C.World(m, None, None, "2013-01-01", cost_x=times)
        g = pd.Series(np.log1p(w.rb[w.j0:]), w.day[w.j0:]).groupby(level=0).sum()
        np.savez(f, d=g.index.to_numpy(), r=np.expm1(g.to_numpy()), trades=np.array([x[0] // 1440 for x in w.trades]))
    z = np.load(f)
    return pd.Series(z["r"], pd.to_datetime(z["d"], unit="D"))


def late_bot(a, times):
    z = np.load(a.data / f"bot_{times}.npz")
    v = pd.Series(z["v"], z["d"]).groupby(level=0).last()
    v.index = pd.to_datetime(v.index, unit="D")
    return v.pct_change().fillna(0)


def stack(a):
    """Part B: the fund stays, the bot trades beside it."""
    r, m = funds(a, "2025-12-31")
    cash = pd.read_pickle(a.long / "market.pkl").RF
    btc = pd.read_pickle(a.minutes).Close.resample("1D").last().ffill().pct_change()
    spans, out = {"2013 to March 2018": ("2013-01-01", "2018-03-21"), "March 2018 to 2022": ("2018-03-23", "2022-12-31"), "2023 to 2025": ("2023-01-01", "2025-12-31")}, {}
    base = {"Nasdaq fund (QQQ)": r.QQQ}
    if a.examples:
        base = {"Chip fund (SMH)": r.SMH, "AI fund (AIQ)": r.AIQ, "Robots and AI fund (BOTZ)": r.BOTZ}
    for name, f in base.items():
        for sp, (s, e) in spans.items():
            days = pd.date_range(s, e)
            fund = f[s:e].dropna()
            if len(fund) < 700:
                continue
            days = days[days >= fund.index[0]]
            c = cash.reindex(fund.index, method="ffill").fillna(0).reindex(days).fillna(0).to_numpy()
            x = fund.reindex(days).fillna(0).to_numpy() - c
            row = dict(fund=dict(growth=T.fit(x)[0], pay=T.pay(x), plain=plain(days, x, c)))
            for share in SHARES:
                for times in (1, 2):
                    b = (early_bot if e < "2018-04" else late_bot)(a, times).reindex(days).fillna(0).to_numpy()
                    ref = early_bot(a, 1)["2013":]                    # the size is set on 2013 to March 2018 alone, and never changed
                    qqq = r.QQQ["2013":"2018-03-21"].std() * 252 ** .5
                    k = share * qqq / (ref.std() * 365 ** .5)
                    y = x + k * b
                    z = dict(growth=T.fit(y)[0], pay=T.pay(y), plain=plain(days, y, c), risk=.25 * k, like=float(np.corrcoef(x, b)[0, 1]))
                    if times == 1:
                        g = btc.reindex(days).fillna(0).to_numpy()
                        v = x + share * qqq / (btc["2013":"2018-03-21"].std() * 365 ** .5) * g
                        z["coin"] = dict(growth=T.fit(v)[0], plain=plain(days, v, c))
                        rng, n, wins = np.random.default_rng(0), len(x), 0
                        for _ in range(300):                          # blocks of 30 days in random order
                            i = (rng.integers(0, n, n // 30 + 1)[:, None] + np.arange(30)).ravel()[:n] % n
                            wins += T.fit(y[i])[0] >= T.fit(x[i])[0]
                        z["ahead"] = wins / 3
                    row[f"{share:.2f} x{times}"] = z
            out[f"{name} | {sp}"] = row
            print(name, sp, "fund: %.1f%% a year at a 20%% drop, plain %.1f%% (drop %.1f%%)" % (row["fund"]["growth"], *row["fund"]["plain"]))
            for k, z in row.items():
                if k != "fund":
                    print("   bot beside it, share", k, "risk a trade %.2f%%: %.1f%% at a 20%% drop, plain %.1f%% (drop %.1f%%), moves with the fund %.2f" % (z["risk"], z["growth"], *z["plain"], z["like"]), "| bitcoin instead: %.1f%%, plain %.1f%% (%.1f%%); ahead of the fund in %.0f%%" % (z["coin"]["growth"], *z["coin"]["plain"], z["ahead"]) if "coin" in z else "")
    f = STACK.with_name(STACK.stem + "_examples.json") if a.examples else STACK
    f.write_text(json.dumps(out, indent=1, default=float) + "\n")


def main():
    ap = argparse.ArgumentParser()
    for k, v in dict(long="/tmp/long", funds="/tmp/funds", data="/tmp/s1", minutes="/tmp/chain/bs_m1.pkl", bot="/tmp/s1/bot_1.npz").items():
        ap.add_argument(f"--{k}", type=Path, default=v)
    for f in ("test", "search", "stack", "examples", "check"):
        ap.add_argument(f"--{f}", action="store_true")
    ap.add_argument("--luck", nargs=2, type=int)
    a = ap.parse_args()
    if a.test:
        r, cash = pd.read_pickle(a.long / "industries.pkl")["1960":], pd.read_pickle(a.long / "market.pkl").RF
        x, y = Book(Basket(r, cash, "1966-01-01", "1988-12-31")), Book(Basket(r, cash, "1966-01-01", "1979-06-29"))
        for n, s in PLAYERS.items():
            for q in s:
                u, v = x.line((n, q)), y.line((n, q))
                assert np.allclose(u[:len(v)], v, atol=1e-12), n       # hiding the future changes nothing
        print("future hidden: same;", x.b.log[:2], x.b.log[-1])
        import btc_chooser_v1 as C
        b = early_bot(a, 1)["2013":]
        print("early bot at 2.5%% risk, end of $100 (chooser exam said $10,074): about", round(100 * float(np.prod(1 + 10 * b))), "| growth at a 20% drop (exam 99.5%):", round(T.fit(b.to_numpy())[0], 1), C.START)
    if a.search or a.luck:
        B = old_books(a)
        if a.search:
            T.search(B, PLAYERS, FOUND, judge=judge)
        else:
            T.luck(B, PLAYERS, a.luck, judge=judge)
    if a.stack or a.examples:
        stack(a)
    if a.check:
        r, m = funds(a, CHECK[1])
        cash = pd.read_pickle(a.long / "market.pkl").RF
        k = Basket(r, cash, *CHECK, money=m)
        for q in k.log:
            print(*q)
        T.check(Book(k), PLAYERS, FOUND, CHECKED, a.bot)


if __name__ == "__main__":
    main()
