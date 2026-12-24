"""Tokyo payday dollars, dollar-yen (pattern idea 3). Plan: results/plans/2026-12-24_TokyoFix_v1_plan.md

Plain English: Japanese companies pay bills in dollars on the 5th, 10th, 15th, 20th, 25th and 30th, at a rate set at
09:55 in Tokyo (00:55 UTC, 02:55 South African time). We buy dollars 9 hours before and sell at that moment.

Run:  pip install pyarrow jpholiday
      python backtests/tokyo_fix_v1.py --data <folder with the monthly USDJPY parquet files>
Prices: huggingface.co/datasets/bunqi/OANDA_USDJPY_USDJPY, folder 1 (1-minute bars, Oanda).
"""
from __future__ import annotations

import argparse
import json
from datetime import date, timedelta
from pathlib import Path

import jpholiday
import numpy as np
import pandas as pd

from pattern_lib import RESULTS, Minutes, beats, line, pf, summary, walk
from results_format import make_variation, write_results

COST = 0.00012         # of price, round trip
STOP = 0.005           # of price = 1R
RUNS = 2000
PERIODS = {"2005-2017": (2005, 2017), "2018-2021": (2018, 2021), "2022-2025": (2022, 2025)}
VERSIONS = {"T1": "Buy 9 hours before the rate, sell at it", "T2": "Buy 6 hours before, sell at it",
            "T3": "T1, then sell dollars until 05:00 SA time"}


def business_day(d: date) -> bool:
    """Tokyo bank day: no weekend, no national holiday, not 31 December to 3 January."""
    return d.weekday() < 5 and not jpholiday.is_holiday(d) and (d.month, d.day) not in ((12, 31), (1, 1), (1, 2), (1, 3))


def paydays(y0, y1):
    """The 5th to the 30th in fives, moved back to the last business day. February has no 30th, so it has five."""
    out = set()
    for y in range(y0, y1 + 1):
        for mth in range(1, 13):
            for dd in (5, 10, 15, 20, 25, 30):
                try:
                    d = date(y, mth, dd)
                except ValueError:
                    continue
                while not business_day(d):
                    d -= timedelta(days=1)
                out.add(d)
    return out


def night(m: Minutes, d: date, hours):
    """Bars for one night: (entry bar, bar at the rate, bar at 03:00 UTC), or None if the market has a hole there."""
    fix = int(pd.Timestamp(d, tz="UTC").timestamp()) + 55 * 60
    i, j, k = m.at(fix - hours * 3600), m.at(fix), m.at(fix + 125 * 60)
    if k >= len(m.t) or m.t[j] - fix > 600 or m.t[k] - fix - 7500 > 600 or m.t[i] >= fix - 3600:
        return None
    return i, j, k


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True, type=Path)
    m = Minutes(ap.parse_args().data)
    pay = paydays(2005, 2025)
    rows, skipped = [], []
    d = date(2005, 1, 4)
    while d <= date(2025, 12, 30):
        if business_day(d):
            n9, n6 = night(m, d, 9), night(m, d, 6)
            if n9 is None or n6 is None:
                skipped.append((d, d in pay))
            else:
                long9, why = walk(m, n9[0], n9[1], 1, STOP)
                short9, _ = walk(m, n9[0], n9[1], -1, STOP)
                long6, _ = walk(m, n6[0], n6[1], 1, STOP)
                short6, _ = walk(m, n6[0], n6[1], -1, STOP)
                after, _ = walk(m, n9[1], n9[2], -1, STOP)
                rows.append((d, d in pay, long9, short9, long6, short6, after, why))
        d += timedelta(days=1)
    t = pd.DataFrame(rows, columns=["d", "pay", "long9", "short9", "long6", "short6", "after", "why"])
    t["y"], t["wd"] = [x.year for x in t.d], [x.weekday() for x in t.d]
    print(f"nights {len(t)}, paydays {t.pay.sum()}, skipped {len(skipped)} (paydays among them {sum(s for _, s in skipped)})")

    # T3 is two trades, so it pays the cost twice. Its coin flip turns both legs around.
    legs = {"T1": (t.long9, t.short9, 1), "T2": (t.long6, t.short6, 1), "T3": (t.long9 + t.after, t.short9 - t.after, 2)}
    out, trades = {}, {}
    for name, (y0, y1) in PERIODS.items():
        rng = np.random.default_rng(y0)
        inp = t.y.between(y0, y1)
        for v, (fwd, rev, n) in legs.items():
            r, r2, back = ((x - n * c * COST) / STOP for x, c in ((fwd, 1), (fwd, 2), (rev, 1)))
            p, o = inp & t.pay, inp & ~t.pay
            real = r[p].to_numpy()
            pools = {w: r[o & (t.wd == w)].to_numpy() for w in range(5)}
            other = np.sum([rng.choice(pools[w], (RUNS, k)).sum(axis=1) for w, k in t.wd[p].value_counts().items()], axis=0) / len(real)
            coin = np.where(rng.random((RUNS, len(real))) < .5, real, back[p].to_numpy()).mean(axis=1)
            s = summary(t.d[p], real, r2[p], {"other nights": beats(real.mean(), other), "coin flip": beats(real.mean(), coin)})
            s.update(avg_move_pct=round(float(fwd[p].mean() * 100), 4), avg_move_other_nights_pct=round(float(fwd[o].mean() * 100), 4),
                     pf_other_nights=round(pf(r[o]), 3))
            out.setdefault(v, {})[name] = s
            trades.setdefault(v, {})[name] = [[str(a), 1, 1075, b, w] for a, b, w in zip(t.d[p], real, t.why[p])]
            print(line(f"{v} {name}", s), f" move {s['avg_move_pct']:+.3f}% v {s['avg_move_other_nights_pct']:+.3f}%")
    final = min(out["T1"]["2005-2017"]["score"], out["T1"]["2022-2025"]["score"])
    print("T1 score (the lower one counts):", final)

    main_p = "2005-2017"
    variations = []
    for v, label in VERSIONS.items():
        s = out[v][main_p]
        hard = min(s["beats"], key=s["beats"].get)
        variations.append(make_variation(v, label, dict(version=v), trades[v][main_p],
                          dict(pf_1=s["stats"]["pf"] > 1, random_80=s["beats"][hard] >= 80), False,
                          dict(kind=hard, runs=RUNS, pf_median=s["pf_other_nights"], beats_pct=s["beats"][hard]),
                          dict(pf_cost_2x=s["pf_cost_2x"], score=s["score"], beats=s["beats"])))
    a, b = out["T1"][main_p], out["T1"]["2022-2025"]
    write_results(dict(
        test_id="2026-12-24_USDJPY_TOKYOFIX_v1", run_date="2026-12-24", kind="backtest", market="USDJPY", symbol="USDJPY",
        strategy="Tokyo payday dollars", strategy_id="TOKYOFIX", version="v1", period="in_sample",
        data={"file": "bunqi/OANDA_USDJPY_USDJPY", "from": "2005-01-04", "to": "2017-12-31"},
        costs=dict(round_trip_pct=0.012, swap="none"), script="backtests/tokyo_fix_v1.py",
        pass_bar=dict(text=["Score 0 to 100, the lower of 2005-2017 and 2022-2025. 60 or more: dig deeper"],
                      checks=dict(pf_1="PF > 1.0", random_80="Beats 80% of random")),
        fixed_settings=dict(stop_pct=0.5), grid=dict(version=list(VERSIONS)), verdict="fail",
        summary=f"T1 on 2005-2017: PF {a['stats']['pf']:.2f}, score {a['score']}. On 2022-2025: PF {b['stats']['pf']:.2f}, score {b['score']}. The lower one counts.",
        next=f"Score {final}. 2026 not used.", variations=variations))
    (RESULTS / "2026-12-24_TokyoFix_v1_check.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
