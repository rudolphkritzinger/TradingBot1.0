"""Second look at "gold into the weekend" with separate code and no stop, plus what the gap over the weekend does.

Plain English: works out the Thursday 20:00 to Friday 19:00 UTC move again from the raw prices, next to the same hours on
other days, in shorter pieces and in different years. Nothing here is a trading version, so nothing counts as a try.

Run:  python research/gold_weekend_checks.py --oanda <folder with XAUUSD parquet files> --exness <XAUUSDmM1_2016-2026.csv>
Results: results/2026-12-24_Gold_round1.md
"""
import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backtests"))
import niche_lib as L  # noqa: E402
from pattern_lib import Minutes  # noqa: E402


def px(s, days, h):
    """Opening price of the first minute from this hour (UTC) on; nothing if the market is shut for 30 minutes after it."""
    t = days + pd.Timedelta(hours=h)
    i = np.minimum(s.index.searchsorted(t), len(s) - 1)
    v = s.values[i].copy()
    v[(s.index[i] - t) > pd.Timedelta(minutes=30)] = np.nan
    return v


def move(s, a, b, weekday, h0, h1):
    d = pd.date_range(a, b, tz="UTC")
    d = d[d.weekday == weekday]
    return pd.Series((px(s, d, h1) / px(s, d, h0) - 1) * 100, index=d).dropna()


def say(r):
    return f"{r.mean():+.3f}% (t {r.mean() / r.std() * len(r) ** .5:.1f}, n {len(r)})"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--oanda", required=True)
    ap.add_argument("--exness", required=True)
    a = ap.parse_args()
    o = Minutes(a.oanda)
    x = L.load_m1("XAU", a.exness, "2017-04-27")
    k = x.t < L.to_min(L.HOLDOUT)
    oanda = pd.Series(o.o, index=pd.to_datetime(o.t, unit="s", utc=True))
    oanda = oanda[oanda.index < L.HOLDOUT]
    exness = pd.Series(x.o[k], index=pd.to_datetime(x.t[k] * 60, unit="s", utc=True))
    old, new, whole = ("2006-06-01", "2016-12-30"), ("2017-05-01", "2025-12-30"), ("2006-06-01", "2025-12-30")
    for name, s, p in (("Oanda 2006-2016", oanda, old), ("Oanda 2017-2025", oanda, new), ("Exness 2017-2025", exness, new)):
        print(name, {d: say(move(s, *p, i, 20, 43)) for i, d in enumerate(("Mon-Tue", "Tue-Wed", "Wed-Thu", "Thu-Fri"))})
    f = move(oanda, *whole, 3, 20, 43)
    first = (f.index + pd.Timedelta(days=1)).day <= 7
    print("first Friday of the month (US jobs report)", say(f[first]), "| other Fridays", say(f[~first]))
    print("without the 10 best", say(f.sort_values()[:-10]))
    for h0, h1 in ((20, 24), (24, 31), (31, 36.5), (36.5, 43)):
        print(f"part {h0}-{h1} hours after Thursday 00:00 UTC", say(move(oanda, *whole, 3, h0, h1)))
    for h0 in (18, 19, 20):
        print("enter", h0, {f"leave {h1 - 24}": say(move(oanda, *whole, 3, h0, h1)) for h1 in (41, 42, 43, 44)})
    for name, s, p in (("Oanda 2006-2016", oanda, old), ("Oanda 2017-2025", oanda, new), ("Exness 2017-2025", exness, new)):
        w = move(s, p[0], "2025-12-19" if p[1] > "2025" else p[1], 4, 19, 72)
        print(name, "Friday 19:00 to Monday 00:00", say(w), "without 2020:", say(w[w.index.year != 2020]))


if __name__ == "__main__":
    main()
