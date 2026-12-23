"""Where does the Bitcoin trend bot win and lose? Its past trades sorted by market condition.

Plain English: takes the demo bot's 427 backtest trades (2018-2025) and labels each one with the market at the moment of
entry (trending or sideways, quiet or wild), using only prices known at that time. Then it does the same per calendar month with hindsight,
to see what perfect labels would show, and looks at which older, non-trend tests earned money in the months the bot lost.
A study of trades we already have: no new strategy setting is tried, 2026 is not used.

Labels, fixed before looking at any result (daily closes, UTC, completed days only):
- trendiness = efficiency ratio over 30 days: net move / sum of the daily moves (1 = straight line, 0 = going nowhere)
- wildness = average true range of 14 days as % of price
- "trending" or "wild" = above the middle value of the previous 365 days (at least 30 days of history), otherwise "sideways" or "quiet"

Usage: python research/btc_condition_map.py --exness /folder/with/BTCUSDm_csv
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backtests"))
import coins_trend_v1 as X  # noqa: E402
import niche_ideas_v1 as N  # noqa: E402
import niche_lib as L  # noqa: E402

RUNS = ROOT / "results" / "runs"
OLD = [  # best setting of each older non-trend test, as named in its report, plus the 8 h Monday near miss
    ("BTCMONDAY", None), ("BTCMONDAY", "8"), ("CMEGAP", None), ("BTCEVE", None), ("DIPBUY", None), ("TOM", None), ("NR7", None),
    ("GOLDASIA", None), ("GOLDLDN", None), ("XAU_TRENDH4", None), ("MultiDayHolds", None), ("NOISE", None)]


def labels(m):
    d = L.daily_from_m1(m, False).set_index("d")
    c = d.close
    er = (c - c.shift(30)).abs() / c.diff().abs().rolling(30).sum()
    pc = c.shift(1)
    tr = pd.concat([d.high - d.low, (d.high - pc).abs(), (d.low - pc).abs()], axis=1).max(axis=1)
    atr = tr.rolling(14).mean() / c * 100
    out = pd.DataFrame(dict(er=er, atr=atr, ret30=c / c.shift(30) - 1))
    out["trending"] = er > er.rolling(365, min_periods=30).median()
    out["wild"] = atr > atr.rolling(365, min_periods=30).median()
    ok = er.rolling(365, min_periods=30).median().notna() & atr.rolling(365, min_periods=30).median().notna()
    return out.where(ok).shift(1), c          # shift: a day only sees the days before it


def row(x):
    r = x.r.to_numpy()
    s = L.compute_stats(r)
    return f"n={s['n']:>3} win={s['win']:>4.1f}% PF={s['pf']:.2f} total={s['tot_r']:+7.1f}R avg={s['avg_r']:+.2f}R no5={L.pf_of(np.sort(r)[:-5]) if len(r) > 5 else 0:.2f}"


def rotate_p(df, flag, runs=2000):
    """How often does a randomly shifted label show a gap in average R at least this big? Keeps labels in their natural streaks."""
    r, f = df.r.to_numpy(), df[flag].to_numpy(bool)
    gap = lambda q: r[q].mean() - r[~q].mean()  # noqa: E731
    real = gap(f)
    rng = np.random.default_rng(7)
    return real, float(np.mean([abs(gap(np.roll(f, k))) >= abs(real) for k in rng.integers(10, len(f) - 10, runs)]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--exness", required=True)
    a = ap.parse_args()
    L.BTC_SWAP_MODE = "real_pct"
    ex = L.load_m1("BTC", Path(a.exness) / N.FILES["BTC"])
    k = ex.t < L.to_min(L.HOLDOUT)
    m = L.M1("BTC", *(q[k] for q in (ex.t, ex.o, ex.h, ex.l, ex.c, ex.spr)))
    lab, close = labels(m)
    df = pd.DataFrame(X.frozen(m, "BTC"))
    assert len(df) == 427
    df["d"] = pd.to_datetime(df.date)
    df = df.join(lab, on="d")
    known = df.dropna(subset=["trending"]).copy()
    known[["trending", "wild"]] = known[["trending", "wild"]].astype(bool)
    days = lab.dropna()
    print("ALL      ", row(df), "| without a label:", len(df) - len(known))
    print("\n1. Known at entry")
    for f, yes, no in (("trending", "trending", "sideways"), ("wild", "wild", "quiet")):
        for v, nm in ((True, yes), (False, no)):
            q = known[known[f] == v]
            print(f"{nm:<9}", row(q), f"| {np.mean(days[f].astype(bool) == v) * 100:.0f}% of days |",
                  "2018-21", row(q[q.d.dt.year < 2022])[:42], "| 2022-25", row(q[q.d.dt.year >= 2022])[:42])
        print("   gap in average R, chance of a gap this big by luck:", rotate_p(known, f))
    for t in (True, False):
        for w in (True, False):
            q = known[(known.trending == t) & (known.wild == w)]
            print(f"{'trending' if t else 'sideways'} + {'wild' if w else 'quiet':<5}", row(q),
                  f"| {np.mean((days.trending.astype(bool) == t) & (days.wild.astype(bool) == w)) * 100:.0f}% of days",
                  {y: round(g.r.sum(), 1) for y, g in q.groupby(q.d.dt.year)})
    print("side", {s: row(g) for s, g in known.groupby("side")})

    print("\n2. Calendar months, labelled afterwards")
    mon = pd.DataFrame(dict(r=df.groupby(df.d.dt.to_period("M")).r.sum()))
    mon = mon.reindex(pd.period_range("2018-03", "2025-12", freq="M"), fill_value=0.0)
    g = close.groupby(close.index.to_period("M"))
    prev = g.last().shift(1)
    mon["move"] = g.last() / prev - 1
    path = close.diff().abs().groupby(close.index.to_period("M")).sum()
    mon["er"] = (g.last() - prev).abs() / path
    for nm, q in zip(("straightest third", "middle third", "most sideways third"), (mon.er.rank(pct=True) > 2 / 3, mon.er.rank(pct=True).between(1 / 3, 2 / 3), mon.er.rank(pct=True) < 1 / 3)):
        print(f"{nm:<20} months={q.sum()} total={mon.r[q].sum():+.1f}R losing months={int((mon.r[q] < 0).sum())}")
    bad = mon.index[mon.r < 0]
    print("losing months:", len(bad), "of", len(mon), "sum", round(mon.r[bad].sum(), 1))
    lastlab = lab.er.groupby(lab.index.to_period("M")).first()      # what was known on the 1st of the month
    both = pd.concat([mon.er, lastlab], axis=1, keys=["now", "before"]).dropna()
    print("does last month's trendiness predict this month's? correlation", round(both.now.rank().corr(both.before.rank()), 2))

    df["q"] = df.d.dt.to_period("Q")
    print("\n3. Older non-trend tests in the bot's losing months")
    for key, hold in OLD:
        f = next(p for p in sorted(RUNS.glob("*.json")) if key in p.name)
        vs = [v for v in json.loads(f.read_text())["variations"] if v["stats"]["n"] >= 100]
        if hold:
            vs = [v for v in vs if str(v["params"].get("hold_h", v["params"].get("hold"))) == hold]
        v = max(vs, key=lambda v: v["stats"]["pf"])
        t = pd.DataFrame(v["trades"], columns=["date", "side", "minute", "r", "why"])
        s = t.groupby(pd.to_datetime(t.date).dt.to_period("M")).r.sum()
        x = pd.concat([mon.r, s], axis=1, keys=["bot", "old"]).loc[max(s.index[0], mon.index[0]):s.index[-1]].fillna(0)
        print(f"{key:<13} {v['label'][:52]:<52} PF={v['stats']['pf']:.2f} total={v['stats']['tot_r']:+6.1f} months={len(x)} corr={x.bot.corr(x.old):+.2f} "
              f"in bot's losing months={x.old[x.bot < 0].sum():+6.1f}R ({(x.old[x.bot < 0] > 0).sum()}/{(x.bot < 0).sum()} up) "
              f"2022={v['years'].get('2022', {}).get('tot_r', float('nan')):+.1f} 2x={v['extra'].get('pf_cost_2x')} params={v['params']}")


if __name__ == "__main__":
    main()
