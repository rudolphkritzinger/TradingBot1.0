"""Strategy search round 2: four ideas about slow or forced reactions. Plan: results/plans/2026-12-25_Search_Round2_plan.md

Plain English: 16 versions of four ideas on the practice years (up to 2022). Same rules, random comparisons and pass bar as round 1 (backtests/search_round1.py, whose
engine runs here): at most three ideas are locked, and only those get one check on 2023 to 2025. 2026 is never downloaded.

Usage:  python backtests/search_data.py --out /tmp/s1 --part cfd     (then coins)
        python backtests/search_data2.py --out /tmp/s1
        python backtests/search_round2.py --data /tmp/s1 --test       the signals never look ahead
        python backtests/search_round2.py --data /tmp/s1 --search     step 1
        python backtests/search_round2.py --data /tmp/s1 --check      step 2, once
        python backtests/search_round2.py --data /tmp/s1 --export     files for the dashboard
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import json
from pathlib import Path

import numpy as np
import pandas as pd

import search_round1 as S

PLAN = "results/plans/2026-12-25_Search_Round2_plan.md"
HOUR, DAY = 3600, 86400
FEAR = ("JP225USD", "EU50EUR", "US2000USD")                       # one index per part of the world
RAW = ("XCUUSD", "XAGUSD", "XPTUSD", "NATGASUSD", "CORNUSD", "WHEATUSD", "SOYBNUSD", "SUGARUSD")
PAIRS = {"AUDUSD": 1, "NZDUSD": 1, "USDCAD": -1}                  # +1 if the commodity currency is quoted first


def extra(folder, name):
    f = folder / "extra" / f"{name}.npz"
    if not f.exists():
        return None
    z = np.load(f)
    return pd.Series(z["v"], index=z["t"])


def known(series, t):
    """Last value stamped strictly before each time t."""
    k = np.searchsorted(series.index.to_numpy(), t, "left") - 1
    return np.where(k >= 0, series.to_numpy()[np.maximum(k, 0)], np.nan)


def day_range(m):
    """Average range of the last 20 finished UTC days, per bar."""
    day = m["t"] // DAY
    g = pd.DataFrame(dict(d=day, h=m["h"], l=m["l"], c=m["c"])).groupby("d").agg(h=("h", "max"), l=("l", "min"), c=("c", "last"))
    return ((g.h - g.l) / g.c).rolling(20).mean().shift(1).reindex(day).to_numpy()


def late_currencies(folder, pairs, k, hold, cost):
    """Commodity currencies that have not followed raw materials yet. pairs: +1 if the commodity currency is quoted first."""
    def score(x):
        r = x.diff(5)
        return r / r.rolling(250, min_periods=120).std().shift(5)
    closes = {}
    for name in RAW + tuple(pairs):
        m = S.load(folder, name)
        dec = S.daily_bar(m["t"], "Europe/London", 17, 3 if name in pairs else 0)      # raw materials: never a price later than 17:00
        closes[name] = (m, dec, pd.Series(np.log(m["c"][dec - 1]), index=S.local(m["t"][dec], "Europe/London")[1]))
    raw = pd.concat([score(closes[n][2]) for n in RAW], axis=1).sort_index()
    raw = raw.mean(axis=1).where(raw.notna().sum(axis=1) >= 4)
    raw = raw / raw.rolling(250, min_periods=120).std()
    out = []
    for name, q in pairs.items():
        m, dec, c = closes[name]
        z, x = score(c).to_numpy() * q, raw.reindex(c.index).to_numpy()
        side = np.where((abs(x) > k) & (z * np.sign(x) < abs(x) / 2), np.sign(np.nan_to_num(x)), 0) * q
        out.append((name, m, dec, S.ranges(m, dec), side.astype(int), np.nan_to_num(abs(x) - z * np.sign(x)), None, None, hold, cost[name]))
    return out


def decisions(idea, v, folder):
    out = []
    if idea == "H":                                               # buy at the next opening after the fear gauge jumps
        vix = extra(folder, "VIX")
        jump = vix.pct_change()
        limit = jump.rolling(500).quantile(1 - v[0])
        for name in FEAR:
            tz, h0, _, cost = S.INDEX[name]
            m = S.load(folder, name)
            dec = S.daily_bar(m["t"], tz, h0)
            _, d = S.local(m["t"][dec], tz)
            j, q = known(jump, d * DAY), known(limit, d * DAY)    # VIX days before the local date
            new = known(pd.Series(vix.index, index=vix.index), d * DAY)
            fresh = np.r_[False, new[1:] != new[:-1]]             # each VIX close is used once
            out.append((name, m, dec, S.ranges(m, dec), np.where(fresh & (j > q) & (j > 0), 1, 0), np.nan_to_num(j), None, None, v[1], cost))
    if idea == "I":                                               # coins that have not followed Bitcoin yet
        w = v[0]
        b = S.load(folder, "BTC")
        lead = pd.Series(np.log(b["c"]), index=b["t"])
        zb = lead.diff(w) / lead.diff(w).rolling(720).std().shift(w)
        for name in S.group(folder, "Coins"):
            m = S.load(folder, name)
            own = pd.Series(np.log(m["c"]))
            z = (own.diff(w) / own.diff(w).rolling(720).std().shift(w)).to_numpy()
            x = zb.reindex(m["t"]).to_numpy()
            side = np.where((abs(x) > 2) & (z * np.sign(x) < abs(x) / 2), np.sign(np.nan_to_num(x)), 0)
            gap = np.nan_to_num(abs(x) - z * np.sign(x))
            out.append((name, m, np.arange(len(z)), day_range(m), np.r_[0, side[:-1]].astype(int), np.r_[0, gap[:-1]], None, None, v[1], .15))
    if idea == "J":                                               # against the crowd that pays to stay in
        for name in S.group(folder, "Coins"):
            f = extra(folder, f"FUND_{name}")
            if f is None:
                continue
            m = S.load(folder, name)
            dec = np.flatnonzero(m["t"] % DAY == 0)
            t = m["t"][dec]
            pay = f.rolling(9).mean()
            lo, hi = pay.rolling(270, min_periods=180).quantile(v[0]), pay.rolling(270, min_periods=180).quantile(1 - v[0])
            p, a, b = known(pay, t), known(lo, t), known(hi, t)
            side = np.where((p <= a) & (p < 0), 1, np.where((p >= b) & (p > .0001), -1, 0))
            out.append((name, m, dec, day_range(m)[dec], side, np.nan_to_num(abs(p)), None, None, v[1], .15))
    if idea == "K":
        out = late_currencies(folder, PAIRS, v[0], v[1], dict.fromkeys(PAIRS, .015))
    return out


def label(idea, i):
    a, n = S.GRID[idea][i]
    return {"H": f"top {a:.0%} of jumps, hold {n} day{'s' * (n > 1)}", "I": f"Bitcoin's move over {a} hours, hold {n} hours", "J": f"most extreme {a:.0%}, hold {n} days",
            "K": f"raw materials move {a} times normal, hold {n} days"}[idea]


def setup():
    """Points the shared engine at this round."""
    S.decisions = decisions
    S.NAMES = {"H": "Buy stock indices after fear jumps", "I": "Coins follow Bitcoin late", "J": "Against the crowded side in coins", "K": "Commodity currencies follow raw materials late"}
    S.GRID = {"H": [(q, n) for q in (.1, .2) for n in (1, 3)], "I": [(w, n) for w in (4, 24) for n in (12, 48)],
              "J": [(q, n) for q in (.05, .1) for n in (3, 7)], "K": [(k, n) for k in (1, 1.5) for n in (2, 5)]}
    S.START = {"H": S.sec("2005-01-01"), "I": S.sec("2018-01-01"), "J": S.sec("2020-07-01"), "K": S.sec("2005-01-01")}
    S.STOP = dict.fromkeys("HIJK", 2)
    S.TWO_SIDED = "IJK"
    S.FOUND, S.CHECKED = S.RESULTS / "2026-12-25_Search_Round2_practice.json", S.RESULTS / "2026-12-25_Search_Round2_check.json"
    S.MARKET = dict(H=("INDICES", "3 stock indices"), I=("COINS", "25 coins"), J=("COINS", "25 coins"), K=("FX", "3 commodity currencies"))
    S.ROUND, S.PLAN = 2, PLAN
    S.label = label


def test(folder, decisions=decisions):
    """No look-ahead: cutting off the future must not change any earlier signal. (Reads practice prices only, prints no results.)"""
    import shutil
    import tempfile
    cut = S.sec("2021-06-01")
    with tempfile.TemporaryDirectory() as tmp:
        short = Path(tmp) / "practice"
        (short / "extra").mkdir(parents=True)
        for f in list(folder.glob("*.npz")) + list((folder / "extra").glob("*.npz")):
            z = np.load(f)
            if "meta" in z.files and str(z["meta"]) == "Stocks":
                continue
            k = z["t"] < cut
            np.savez(short / f.relative_to(folder), **{n: z[n][k] if z[n].ndim else z[n] for n in z.files})
        for a in S.GRID:
            full, part = decisions(a, S.GRID[a][0], folder), decisions(a, S.GRID[a][0], short)
            n = 0
            for x, y in zip(full, part):
                assert x[0] == y[0]
                m = len(y[2]) - 1
                assert np.array_equal(x[2][:m], y[2][:m]) and np.array_equal(x[4][:m], y[4][:m]) and np.allclose(x[3][:m], y[3][:m], equal_nan=True), (a, x[0])
                n += int((y[4] != 0).sum())
            print(a, len(part), "markets,", n, "signals unchanged without the future")
        shutil.rmtree(short)


def main():
    setup()
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", type=Path, required=True)
    for k in ("test", "search", "check", "export"):
        ap.add_argument(f"--{k}", action="store_true")
    a = ap.parse_args()
    if a.test:
        S.test()
        test(a.data / "practice")
    if a.export:
        S.export(a.data)
    with cf.ProcessPoolExecutor(4) as pool:
        if a.search:
            S.search(a.data, pool)
            doc, one = json.loads(S.FOUND.read_text()), json.loads((S.RESULTS / "2026-12-25_Search_Round1_practice.json").read_text())
            doc["luck_both_rounds"] = dict(versions=26 + sum(map(len, S.GRID.values())), ideas_expected_by_luck=round(one["luck_ideas_expected"] + doc["luck_ideas_expected"], 2),
                                           chance_of_at_least_one_pct=round(100 * (1 - np.prod([1 - x / 100 for d in (one, doc) for x in d["luck_pct_per_idea"].values()])), 1))
            S.FOUND.write_text(json.dumps(doc, indent=1) + "\n")
            print(doc["luck_both_rounds"])
        if a.check:
            S.check(a.data, pool)


if __name__ == "__main__":
    main()
