"""Oil: Thursdays, big days and weekday profiles (pattern ideas 5, 8 and 14).
Plan: results/plans/2026-12-24_Oil_Weekdays_v1_plan.md

Plain English: is Thursday really special for oil, does a big day keep going, and does a "usual direction" per weekday help?
Every trade is closed at the end of its session (18:00 to 17:00 New York time).

Run:  pip install pyarrow
      python backtests/oil_weekdays_v1.py --data <folder with the monthly WTICOUSD parquet files>
Prices: huggingface.co/datasets/bunqi/OANDA_WTICOUSD_West-Texas-Oil, folder 1 (1-minute bars, Oanda).
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from pattern_lib import RESULTS, Minutes, beats, line, pf, summary, walk
from results_format import make_variation, write_results

COST = 0.0007          # of price, round trip: 0.05% plus 0.01% slippage per side
RUNS, SHUFFLES = 2000, 10000
DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri"]
BIG = {"O2": (11, 1.5), "O3": (11, 2.0), "O4": (13, 1.5), "O5": (13, 2.0)}
NEIGHBOURS = {"O2": ["O3", "O4"], "O3": ["O2", "O5"], "O4": ["O2", "O5"], "O5": ["O3", "O4"]}


def sessions(m: Minutes):
    """One row per session, named after the day it ends on. Bars in the 17:00 to 18:00 break are ignored."""
    ny = pd.to_datetime(m.t, unit="s", utc=True).tz_convert("America/New_York").tz_localize(None)
    s = ny + pd.Timedelta(hours=6)
    day, clock = s.normalize(), np.asarray((s - s.normalize()) // pd.Timedelta(minutes=1))   # 0 = 18:00 New York
    ok = clock < 23 * 60
    b = pd.DataFrame(dict(i=np.arange(len(m.t))[ok], day=day[ok], clock=clock[ok], h=m.h[ok], l=m.l[ok]))
    g = b.groupby("day")
    d = pd.DataFrame(dict(first=g.i.first(), end=g.i.last() + 1, open_clock=g.clock.first(), hi=g.h.max(), lo=g.l.min()))
    for name, hour in (("c04", 10), ("c1030", 16.5), ("c11", 17), ("c12", 18), ("c13", 19)):
        q = b[b.clock >= hour * 60].groupby("day")
        k, at = q.i.first().reindex(d.index), q.clock.first().reindex(d.index)
        d[name] = k.where(at < hour * 60 + 30)
    d = d[(d.index.dayofweek < 5) & (d.open_clock <= 120)].copy()
    d["wd"], d["y"] = d.index.dayofweek, d.index.year
    d["o"], d["c"] = m.o[d["first"]], m.c[d["end"] - 1]
    d["ret"] = d.c / d.o - 1
    d["adr"] = ((d.hi - d.lo) / d.o).shift().rolling(20, min_periods=10).mean()
    return d


def fill(m, d, col, side):
    """R before costs, entering at the open of bar `col`, and the stop size. side: array of +1, -1 (0 = no trade)."""
    r = np.full(len(d), np.nan)
    for n, (i, e, a, s) in enumerate(zip(d[col], d.end, d.adr, side)):
        if s and i == i and a == a and i < e:
            r[n] = walk(m, int(i), int(e), int(s), a, close_exit=True)[0] / a
    return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True, type=Path)
    m = Minutes(ap.parse_args().data)
    full = sessions(m)
    late = full[(full.y == 2026) & (full.index >= "2026-10-22") & (full.index <= "2026-12-23")]
    d = full[full.y.between(2004, 2025)].copy()
    print(f"sessions {len(d)}, days under $10: {(d.lo < 10).sum()}")
    cost = COST / d.adr.to_numpy()
    out, trades = {}, {}

    def finish(v, mask, r, side, cmp, clock):
        idx = np.flatnonzero(mask & np.isfinite(r))
        s = summary(d.index[idx], (r - cost)[idx], (r - 2 * cost)[idx], cmp)
        out[v] = s
        trades[v] = [[str(d.index[k].date()), int(side[k]), clock, (r - cost)[k], "stop" if r[k] <= -1 else "time"] for k in idx]
        print(line(v, s), s["years"])

    # ---- O1: every weekday bought at the open, Thursday against the best shuffled day
    long = fill(m, d, "first", np.ones(len(d)))
    use = (d.y >= 2005).to_numpy() & np.isfinite(long)
    net = long - cost
    rng = np.random.default_rng(1)
    x, wd = net[use], d.wd.to_numpy()[use]
    week = (d.index[use] - pd.to_timedelta(wd, unit="D")).asi8
    real = np.array([x[wd == k].mean() for k in range(5)])
    best, thu = np.empty(SHUFFLES), np.empty(SHUFFLES)
    for n in range(SHUFFLES):
        order = np.lexsort((rng.random(len(x)), week))          # shuffles the days inside each week
        y = x[order]
        means = np.bincount(wd, y, 5) / np.bincount(wd, minlength=5)
        best[n], thu[n] = means.max(), means[3]
    finish("O1", use & (d.wd == 3).to_numpy(), long, np.ones(len(d)), {"best of five shuffled days": beats(real[3], best)}, 0)
    out["O1"]["beats_one_shuffled_day"] = round(beats(real[3], thu), 1)
    print("   average R by weekday", dict(zip(DAYS, real.round(3))), "| Thursday against one shuffled day", out["O1"]["beats_one_shuffled_day"])

    # ---- O2 to O5: a big move so far, followed to the end of the session
    pool = {}
    for v, (hour, k) in BIG.items():
        col = f"c{hour}"
        ok = d[col].notna().to_numpy()
        px = np.full(len(d), np.nan)
        px[ok] = m.o[d.loc[ok, col].astype(int)]
        move = px / d.o.to_numpy() - 1
        usual = pd.Series(np.abs(move)).shift().rolling(20, min_periods=15).mean().to_numpy()
        side = np.sign(np.nan_to_num(move))
        if col not in pool:
            pool[col] = fill(m, d, col, side), fill(m, d, col, -side)
        follow, against = pool[col]
        big = np.abs(move) >= k * usual
        for name, y0, y1 in (("", 2005, 2012), (" check", 2013, 2025)):
            inp = d.y.between(y0, y1).to_numpy() & np.isfinite(follow)
            sig = inp & big
            rng = np.random.default_rng(y0)
            a, b = (follow - cost)[sig], (against - cost)[sig]
            coin = np.where(rng.random((RUNS, len(a))) < .5, a, b).mean(axis=1)
            rand = rng.choice((follow - cost)[inp], (RUNS, len(a))).mean(axis=1)
            cmp = {"coin flip": beats(a.mean(), coin), "random days": beats(a.mean(), rand)}
            pool[v + name] = (sig, follow, side, cmp, hour * 60)
        finish(v, *pool[v])
    mid = {v: float(np.median([out[x]["stats"]["pf"] for x in [v] + NEIGHBOURS[v]])) for v in BIG}
    pick = max(BIG, key=lambda v: (mid[v], out[v]["stats"]["pf"]))
    print("middle PF", {k: round(v, 2) for k, v in mid.items()}, "picked", pick)
    finish(f"{pick} check", *pool[f"{pick} check"])

    # ---- O6: a usual direction per weekday, from the 5 years before, traded only if the 04:00 price agrees
    ok = d.c04.notna().to_numpy()
    px = np.full(len(d), np.nan)
    px[ok] = m.o[d.loc[ok, "c04"].astype(int)]
    early = np.sign(np.nan_to_num(px / d.o.to_numpy() - 1))
    follow = fill(m, d, "c04", early)
    ret, y, wd = d.ret.to_numpy(), d.y.to_numpy(), d.wd.to_numpy()

    def profile(labels):
        """Usual direction for every session, from the average session of its weekday label over the 5 years before."""
        use = np.zeros(len(d))
        s = np.zeros((2026, 5))
        np.add.at(s, (y, labels), ret)
        for yr in range(2010, 2026):
            sel = y == yr
            use[sel] = np.sign(s[yr - 5:yr].sum(axis=0))[labels[sel]]     # the sign of the sum is the sign of the average
        return use

    want = profile(wd)
    inp = (y >= 2010) & np.isfinite(follow) & (early != 0)
    sig = inp & (want == early)
    r = follow - cost
    rng = np.random.default_rng(6)
    week = (d.index - pd.to_timedelta(wd, unit="D")).asi8
    shuf = np.empty(RUNS)
    for n in range(RUNS):
        lab = wd[np.lexsort((rng.random(len(d)), week))]
        shuf[n] = r[inp & (profile(lab) == early)].mean()
    plain = rng.choice(r[inp], (RUNS, int(sig.sum()))).mean(axis=1)
    finish("O6", sig, follow, early, {"shuffled weekdays": beats(r[sig].mean(), shuf), "no weekday at all": beats(r[sig].mean(), plain)}, 600)
    out["O6"]["no_weekday_rule"] = dict(n=int(inp.sum()), pf=round(pf(r[inp]), 3), avg_r=round(float(r[inp].mean()), 4))
    prof = {int(yr): "".join("+" if want[(y == yr) & (wd == k)][0] > 0 else "-" for k in range(5)) for yr in range(2010, 2026)}
    out["O6"]["profiles_mon_to_fri"] = prof
    print("   no weekday at all:", out["O6"]["no_weekday_rule"], "| profiles Mon-Fri", prof)

    # ---- description only: size of the move per weekday, and the chart's 16:30 to 18:00 stretch (10:30 to 12:00 New York)
    q = d[d.y >= 2005].copy()
    both = q.c1030.notna() & q.c12.notna()
    q.loc[both, "eia"] = m.o[q.loc[both, "c12"].astype(int)] / m.o[q.loc[both, "c1030"].astype(int)] - 1
    q["range"] = (q.hi - q.lo) / q.o
    g = q.groupby("wd")
    desc = pd.DataFrame(dict(sessions=g.size(), up_pct=g.ret.apply(lambda s: (s > 0).mean() * 100), avg_move_pct=g.ret.mean() * 100,
                             avg_size_pct=g.ret.apply(lambda s: s.abs().mean() * 100), avg_range_pct=g.range.mean() * 100,
                             late_afternoon_avg_pct=g.eia.mean() * 100, late_afternoon_up_pct=g.eia.apply(lambda s: (s.dropna() > 0).mean() * 100))).round(3)
    desc.index = DAYS
    print(desc.to_string())
    out["by_weekday_2005_2025"] = desc.to_dict("index")

    # ---- Thursdays after the chart ended: information only
    t = late[late.wd == 3]
    rr = fill(m, t, "first", np.ones(len(t))) - COST / t.adr.to_numpy()
    out["thursdays_after_chart"] = [[str(a.date()), round(b * 100, 2), round(float(c), 2)] for a, b, c in zip(t.index, t.ret, rr)]
    print("Thursdays after the chart (date, move %, R):", out["thursdays_after_chart"])

    labels = {"O1": "Buy every Thursday", "O6": "Weekday profile, if 04:00 New York agrees"}
    labels.update({v: f"Big day at {h}:00 New York, {k} times usual, followed" for v, (h, k) in BIG.items()})
    variations = []
    for v in ("O1", *BIG, "O6"):
        s = out[v]
        hard = min(s["beats"], key=s["beats"].get)
        nb = [out[x]["stats"]["pf"] > 1 for x in NEIGHBOURS.get(v, [])]
        variations.append(make_variation(v, labels[v], dict(version=v), trades[v],
                          dict(pf_1=s["stats"]["pf"] > 1, random_80=s["beats"][hard] >= 80, neighbours=not nb or np.mean(nb) >= .5), False,
                          dict(kind=hard, runs=SHUFFLES if v == "O1" else RUNS, pf_median=None, beats_pct=s["beats"][hard]),
                          dict(pf_cost_2x=s["pf_cost_2x"], score=s["score"], beats=s["beats"])))
    k = f"{pick} check"
    say = lambda v: f"PF {out[v]['stats']['pf']:.2f}, score {out[v]['score']}"
    write_results(dict(
        test_id="2026-12-24_USOIL_WEEKDAYS_v1", run_date="2026-12-24", kind="backtest", market="USOIL", symbol="WTICOUSD",
        strategy="Oil weekdays and big days", strategy_id="OILDAYS", version="v1", period="in_sample",
        data={"file": "bunqi/OANDA_WTICOUSD_West-Texas-Oil", "from": "2005-01-03", "to": "2025-12-31"},
        costs=dict(round_trip_pct=0.07, swap="none, flat at the session end"), script="backtests/oil_weekdays_v1.py",
        pass_bar=dict(text=["Score 0 to 100. 60 or more: dig deeper"],
                      checks=dict(pf_1="PF > 1.0", random_80="Beats 80% of random", neighbours="Half of neighbours profitable")),
        fixed_settings=dict(stop="1 average daily range"), grid=dict(big_day_hour=[11, 13], big_day_size=[1.5, 2.0]), verdict="fail",
        summary=f"Thursday: {say('O1')}. Big day, picked {pick} on 2005-2012, on 2013-2025: {say(k)}. Weekday profile: {say('O6')}.",
        next="2026 not used, except Thursdays after 22 October for information.", variations=variations))
    out[k]["trades"] = [x[:3] + [round(float(x[3]), 4), x[4]] for x in trades[k]]
    (RESULTS / "2026-12-24_Oil_Weekdays_v1_check.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
