"""Tokyo payday dollars v2, the one refining round. Plan: results/plans/2026-12-24_TokyoFix_v2_plan.md

Plain English: buy dollar-yen 9 hours before Tokyo sets its payday rate and sell at that moment. Two repairs are tried: skip
paydays right after a weekend, and a wider stop. One version is picked on 2005-2021 (Oanda minutes), then checked once on
2022-2025 with Exness's own buy and sell prices.

Run:  pip install pyarrow jpholiday
      python backtests/tokyo_fix_v2.py --oanda <folder with USDJPY parquet files>                      (step 1, the pick)
      python backtests/tokyo_fix_v2.py --oanda <folder> --exness <folder with USDJPYm zips> --check    (step 2, once)
Exness files: Exness_USDJPYm_YYYY_MM.zip from https://www.exness.com/tick-history/
"""
from __future__ import annotations

import argparse
import io
import json
import zipfile
from datetime import date, timedelta
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.csv as pacsv

from pattern_lib import RESULTS, Minutes, beats, line, pf, summary, walk
from results_format import make_variation, write_results
from tokyo_fix_v1 import business_day, paydays

RUNS = 2000
COST, COST_WEEKEND, SLIP = 0.00008, 0.0005, 0.0001        # round trips; SLIP = 0.005% a side, on top of the real spread
VERSIONS = {"R1": ("The original: trade every payday, stop 0.5%", False, 0.005), "R2": ("Skip after a weekend, stop 0.5%", True, 0.005),
            "R3": ("Trade every payday, stop 1.0%", False, 0.01), "R4": ("Skip after a weekend, stop 1.0%", True, 0.01)}
NEIGHBOURS = {"R1": ["R2", "R3"], "R2": ["R1", "R4"], "R3": ["R1", "R4"], "R4": ["R2", "R3"]}
STOPS = (0.005, 0.01)


def fix_second(d):
    return int(pd.Timestamp(d, tz="UTC").timestamp()) + 55 * 60


def nights_oanda(folder, y0, y1):
    m, rows, d = Minutes(folder), [], date(y0, 1, 4)
    while d <= date(y1, 12, 30):
        if business_day(d):
            fix = fix_second(d)
            i, j = m.at(fix - 32400), m.at(fix)
            if j < len(m.t) and m.t[j] - fix <= 600 and m.t[i] < fix - 3600:
                row = dict(d=d, closed=m.t[i] - (fix - 32400) > 1800)
                for s in STOPS:
                    row[f"long{s}"], row[f"why{s}"] = walk(m, i, j, 1, s)
                    row[f"short{s}"], _ = walk(m, i, j, -1, s)
                rows.append(row)
        d += timedelta(days=1)
    return pd.DataFrame(rows)


def month_exness(path):
    """Every bank night of one month on real ticks: buy at the ask, stop and sell on the bid (a short the other way round)."""
    with zipfile.ZipFile(path) as z:
        d = pacsv.read_csv(io.BytesIO(z.read(z.namelist()[0])), convert_options=pacsv.ConvertOptions(include_columns=["Timestamp", "Bid", "Ask"]))
    t = pd.to_datetime(d["Timestamp"].to_pandas(), utc=True, format="mixed").dt.tz_localize(None).to_numpy("datetime64[ms]").astype(np.int64) / 1000
    bid, ask = d["Bid"].to_numpy(), d["Ask"].to_numpy()
    y, mth = int(path.stem[-7:-3]), int(path.stem[-2:])
    rows = []
    for day in pd.date_range(f"{y}-{mth:02d}-01", periods=31):
        if day.month != mth or not business_day(day.date()):
            continue
        fix = fix_second(day.date())
        at = lambda sec: int(np.searchsorted(t, sec))
        i, j = at(fix - 32400), at(fix)
        if i == 0 or j >= len(t) or t[j] - fix > 600 or t[i] >= fix - 3600:
            continue
        row = dict(d=day.date(), closed=t[i] - (fix - 32400) > 1800)
        for tag, a, b in (("", i, j), ("_late_in", at(max(fix - 32400, t[i]) + 300), j), ("_late_out", i, at(fix + 60))):
            for s in STOPS:
                e = ask[a]
                hit = np.flatnonzero(bid[a:b] <= e * (1 - s))
                k = a + hit[0] if len(hit) else b
                row[f"long{s}{tag}"], row[f"why{s}{tag}"] = bid[k] / e - 1, "stop" if len(hit) else "time"
                if not tag:
                    e = bid[a]
                    hit = np.flatnonzero(ask[a:b] >= e * (1 + s))
                    row[f"short{s}"] = 1 - ask[a + hit[0] if len(hit) else b] / e
        rows.append(row)
    return rows


def judge(t, v, cost, seed, tag=""):
    """t = every bank night with a `pay` mark. cost = per night, as a fraction of the price (real spreads are already in the ticks)."""
    _, skip, stop = VERSIONS[v]
    q, c = (t[~t.closed], cost[~t.closed]) if skip else (t, cost)
    r = (q[f"long{stop}{tag}"] - c) / stop
    pay = q.pay
    real = r[pay].to_numpy()
    if tag:
        return pf(real), real.sum()
    # double costs: the spread part of real ticks can't be split off, so there the measured average is charged again
    r2 = (q[f"long{stop}"] - c - q.again) / stop
    back = ((q[f"short{stop}"] - c) / stop)[pay].to_numpy()
    wd = pd.Series([x.weekday() for x in q.d], index=q.index)
    rng = np.random.default_rng(seed)
    other = np.sum([rng.choice(r[~pay & (wd == w)].to_numpy(), (RUNS, k)).sum(axis=1) for w, k in wd[pay].value_counts().items()], axis=0) / len(real)
    coin = np.where(rng.random((RUNS, len(real))) < .5, real, back).mean(axis=1)
    s = summary(q.d[pay], real, r2[pay], {"other nights": beats(real.mean(), other), "coin flip": beats(real.mean(), coin)})
    s["pf_other_nights"] = round(pf(r[~pay]), 3)
    s["stops_hit"] = int((q[f"why{stop}"][pay] == "stop").sum())
    return s, [[str(a), 1, 1075, b, w] for a, b, w in zip(q.d[pay], real, q[f"why{stop}"][pay])]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--oanda", required=True, type=Path)
    ap.add_argument("--exness", type=Path)
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    pay = paydays(2005, 2025)
    old = nights_oanda(a.oanda, 2005, 2021)
    old["pay"] = [d in pay for d in old.d]
    cost = pd.Series(np.where(old.closed, COST_WEEKEND, COST), index=old.index)
    old["again"] = cost
    print(f"2005-2021: {len(old)} nights, {old.pay.sum()} paydays, {(old.pay & old.closed).sum()} of them after a closed market")
    res = {v: judge(old, v, cost, 1) for v in VERSIONS}
    mid = {v: float(np.median([res[x][0]["stats"]["pf"] for x in [v] + NEIGHBOURS[v]])) for v in VERSIONS}
    for v in VERSIONS:
        print(line(v, res[v][0]), f" middle PF {mid[v]:.3f}  stops {res[v][0]['stops_hit']}")
    pick = max(VERSIONS, key=lambda v: (mid[v], res[v][0]["stats"]["pf"]))
    print("picked", pick)
    if not a.check:
        return

    with Pool(4) as p:
        new = pd.DataFrame([r for x in p.map(month_exness, sorted(a.exness.glob("Exness_USDJPYm_202[2-5]_*.zip")), chunksize=1) for r in x])
    new["pay"] = [d in pay for d in new.d]
    new["again"] = np.where(new.closed, COST_WEEKEND, COST) + SLIP
    slip = pd.Series(SLIP, index=new.index)
    s, trades = judge(new, pick, slip, 2)
    st = s["stats"]
    good = [int(x) for x in s["years_profitable"].split(" of ")]
    bar = {"pf_1.2": st["pf"] >= 1.2, "trades_150": st["n"] >= 150, "dd_15": st["dd_r"] <= 15, "other_nights_95": s["beats"]["other nights"] >= 95,
           "coin_flip_95": s["beats"]["coin flip"] >= 95, "years_3_of_4": good[0] >= 3}
    s["bar"], s["passed"] = {k: bool(x) for k, x in bar.items()}, bool(all(bar.values()))
    s["late_entry_5min"], s["late_exit_1min"] = ([round(float(x), 3) for x in judge(new, pick, slip, 2, k)] for k in ("_late_in", "_late_out"))
    print(line(f"CHECK {pick}", s), s["years"], "stops", s["stops_hit"])
    print("bar", s["bar"], "PASSED" if s["passed"] else "MISSED", "| 5 min late in (PF, R)", s["late_entry_5min"], "| 1 min late out", s["late_exit_1min"])
    (RESULTS / "2026-12-24_TokyoFix_v2_check.json").write_text(json.dumps(dict(
        picked=pick, check=s, trades=[x[:3] + [round(float(x[3]), 4), x[4]] for x in trades]), indent=1))

    variations = []
    for v, (label, skip, stop) in VERSIONS.items():
        q, tr = res[v]
        hard = min(q["beats"], key=q["beats"].get)
        nb = np.mean([res[x][0]["stats"]["pf"] > 1 for x in NEIGHBOURS[v]])
        variations.append(make_variation(v, label, dict(skip_weekend=skip, stop_pct=stop * 100), tr,
                          dict(pf_1=q["stats"]["pf"] > 1, random_80=q["beats"][hard] >= 80, neighbours=nb >= .5), False,
                          dict(kind=hard, runs=RUNS, pf_median=q["pf_other_nights"], beats_pct=q["beats"][hard]),
                          dict(pf_cost_2x=q["pf_cost_2x"], middle_pf=round(mid[v], 3), score=q["score"], beats=q["beats"])))
    write_results(dict(
        test_id="2026-12-24_USDJPY_TOKYOFIX_v2", run_date="2026-12-24", kind="backtest", market="USDJPY", symbol="USDJPY",
        strategy="Tokyo payday dollars, refined", strategy_id="TOKYOFIX", version="v2", period="in_sample",
        data={"file": "bunqi/OANDA_USDJPY_USDJPY", "from": "2005-01-04", "to": "2021-12-31"},
        costs=dict(round_trip_pct=0.008, round_trip_after_weekend_pct=0.05, swap="none"), script="backtests/tokyo_fix_v2.py",
        pass_bar=dict(text=["Step 1: pick on 2005-2021 by the middle profit factor", "Step 2, once, on 2022-2025 Exness ticks: the strict bar"],
                      checks=dict(pf_1="PF > 1.0", random_80="Beats 80% of random", neighbours="Half of neighbours profitable")),
        fixed_settings=dict(entry="9 hours before 00:55 UTC", exit="00:55 UTC"), grid=dict(skip_weekend=[False, True], stop_pct=[0.5, 1.0]),
        verdict="pass" if s["passed"] else "fail",
        summary=f"Picked {pick} on 2005-2021. On Exness's own prices, 2022-2025: PF {st['pf']:.2f}, {st['n']} trades, {st['tot_r']:+.1f}R, "
                f"{s['years_profitable']} years profitable. The strict bar was {'passed' if s['passed'] else 'missed'}.",
        next="Ask Rudolph for the 2026 check." if s["passed"] else "Dropped, no second round. 2026 not used.", variations=variations))


if __name__ == "__main__":
    main()
