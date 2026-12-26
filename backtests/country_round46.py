"""Search round 46: country funds that trade in New York while their own market sleeps. Plan: results/plans/2026-12-26_Search_Round46_plan.md

Plain English: a fund with Japanese shares trades in New York while Tokyo is closed. Its price then moves on American mood, not on news from Japan. We bet that such moves are taken back.

Usage:  python -W ignore backtests/country_round46.py --old /tmp/long/funds.zip --new /tmp/countries --bot /tmp/s1/bot_1.npz --test | --search | --luck 0 40 | --fetch | --check
        (--old: Kaggle borismarjanovic/price-volume-data-for-all-us-stocks-etfs; --fetch: Alpaca, only after something is locked)
"""
import argparse
import json
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

import two_stretch as T

RESULTS = Path(__file__).resolve().parents[1] / "results"
FOUND, CHECKED = RESULTS / "2026-12-26_Search_Round46_practice.json", RESULTS / "2026-12-26_Search_Round46_check.json"
FIRST, SECOND, NEW = ("2005-07-01", "2010-12-31"), ("2011-01-01", "2017-10-31"), ("2018-01-01", "2025-12-31")
PLAYERS = dict(daytime=(5, 2, 10), whole=(5, 2, 10), night=(5, 2, 10))
GROUPS = dict(asia="EWJ EWY EWT EWH EWA EWS EWM FXI THD EPI INDA EIDO".split(), europe="EWG EWU EWQ EWI EWP EWL EWD EWN EWO EWK TUR EZA".split())
FUNDS = GROUPS["asia"] + GROUPS["europe"]
COST, BORROW, LEAST = .0005, .01, 1e6                                  # per dollar traded; a year's fee on what is sold short; dollars traded a day


class Countries:
    def __init__(self, a, end, new=False):
        o, c, m = {}, {}, {}
        for s in FUNDS + ["SPY"]:
            if new:
                d = pd.read_pickle(a.new / "bars.pkl")[s]
            else:
                with zipfile.ZipFile(a.old) as z:
                    d = pd.read_csv(z.open(f"Data/ETFs/{s.lower()}.us.txt"), parse_dates=["Date"], index_col="Date")
            d = d[:end]
            o[s], c[s], m[s] = d.Open, d.Close, d.Close * d.Volume
        o, c, m = (pd.DataFrame(x) for x in (o, c, m))
        i = c.SPY.dropna().index
        self.o, self.c, m = o.loc[i], c.loc[i], m.loc[i]
        self.live = (m.rolling(60, min_periods=40).median() >= LEAST)[FUNDS] & self.c[FUNDS].notna() & self.o[FUNDS].notna()
        self.day = (self.c / self.o - 1)[FUNDS]
        self.night = (self.o / self.c.shift() - 1)[FUNDS]
        self.oo = (self.o.shift(-1) / self.o - 1)[FUNDS].clip(-.3, .3)    # from this morning to tomorrow morning
        self.cc = (self.c / self.c.shift() - 1)[FUNDS].clip(-.3, .3)
        self.spy = self.c.SPY / self.c.SPY.shift() - 1

    def weights(self, player, n):
        """Known at the close. Within Asia and within Europe: own what fell most by the score, sell what rose most; half the money per group, a dollar in all."""
        s = dict(daytime=-self.day, whole=-(self.day + self.night), night=self.night)[player].rolling(n, min_periods=n).sum().where(self.live)
        out = []
        for g in GROUPS.values():
            x = s[g].sub(s[g].mean(axis=1), axis=0)
            x = x.where(s[g].notna().sum(axis=1) >= 4)
            out.append(x.div(x.abs().sum(axis=1), axis=0) / 2)
        return pd.concat(out, axis=1)[FUNDS].fillna(0)


class Book:
    def __init__(self, D, span):
        self.D, self.span, self.days = D, span, pd.date_range(*span)
        self.x = D.spy.reindex(self.days).fillna(0).to_numpy()
        self.W = {(p, n): D.weights(p, n) for p, ns in PLAYERS.items() for n in ns}
        self.keep = {}

    def out(self, x):
        return x[self.span[0]:self.span[1]].reindex(self.days).fillna(0).to_numpy()

    def line(self, k, times=1, late=False):
        """Decided at the close, traded at the next morning's opening price. Late: at that day's closing price."""
        q = (k, times, late)
        if q not in self.keep:
            w = self.W[k].shift(2 if late else 1).fillna(0)
            r = (w * (self.D.cc if late else self.D.oo).fillna(0)).sum(axis=1)
            self.keep[q] = self.out(r - w.diff().abs().sum(axis=1) * COST * times - w.clip(upper=0).abs().sum(axis=1) * BORROW / 252 * times)
        return self.keep[q]

    def fake(self, rng, k):
        """The same bets moved to other dates, without costs: a lenient opponent."""
        w = self.W[k].shift(1).fillna(0)
        w = w[self.span[0]:self.span[1]]
        r = self.D.oo.fillna(0).loc[w.index]
        return self.out(pd.Series((np.roll(w.to_numpy(), int(rng.integers(60, len(w) - 60)), axis=0) * r.to_numpy()).sum(1), w.index))


def fetch(folder):
    import requests

    import transfer_data as TD
    folder.mkdir(parents=True, exist_ok=True)
    got, page = {s: [] for s in FUNDS + ["SPY"]}, None
    while True:
        r = requests.get("https://data.alpaca.markets/v2/stocks/bars", params=dict(symbols=",".join(got), timeframe="1Day", start="2017-06-01", end="2025-12-31", limit=10000, feed="sip", adjustment="all", **({"page_token": page} if page else {})), headers=TD.KEYS, timeout=60)
        r.raise_for_status()
        for s, v in (r.json()["bars"] or {}).items():
            got[s] += v
        page = r.json().get("next_page_token")
        if not page:
            break
    out = {}
    for s, v in got.items():
        d = pd.DataFrame(v)
        d.index = pd.to_datetime(d.t.str[:10])
        out[s] = d.rename(columns=dict(o="Open", c="Close", v="Volume"))[["Open", "Close", "Volume"]]
    pd.to_pickle(out, folder / "bars.pkl")
    print({s: len(d) for s, d in out.items()})


def main():
    ap = argparse.ArgumentParser()
    for k in ("old", "new", "bot"):
        ap.add_argument(f"--{k}", type=Path, required=True)
    ap.add_argument("--luck", type=int, nargs=2)
    for k in ("test", "search", "fetch", "check"):
        ap.add_argument(f"--{k}", action="store_true")
    a = ap.parse_args()
    if a.fetch:
        fetch(a.new)
        return
    if a.check:
        T.check(Book(Countries(a, NEW[1], True), NEW), PLAYERS, FOUND, CHECKED, a.bot)
        return
    D = Countries(a, SECOND[1])
    books = [Book(D, s) for s in (FIRST, SECOND)]
    if a.test:                                                         # shows no results
        H = Countries(a, "2012-06-15")
        for k in books[0].W:
            x, y = D.weights(*k), H.weights(*k)
            print(*k, "changed by hiding the future: %.1e" % float((x.reindex(y.index) - y).abs().max().max()), "| yearly cost per dollar: %.1f%%, %.1f%%" % tuple(100 * 365 * (b.line(k, 0) - b.line(k)).mean() for b in books), "| traded a year %.0fx" % (252 * x.diff().abs().sum(axis=1).mean()))
        print("funds live:", D.live.sum(axis=1).groupby(D.live.index.year).median().to_dict())
        n, d = D.night.where(D.live).stack(), D.day.where(D.live).stack()
        print("largest nights and days:", n[n.abs() > .17].round(2).to_dict(), d[d.abs() > .17].round(2).to_dict())
    if a.search:
        T.search(books, PLAYERS, FOUND)
    if a.luck:
        T.luck(books, PLAYERS, a.luck)


if __name__ == "__main__":
    main()
