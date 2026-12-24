"""How far can the BTC trend bot's risk per trade be pushed, with the 3x trade-size limit on, loosened or off?

Plan (committed before the run): results/plans/2026-12-24_BTC_risk_limits_sweep_plan.md

Plain English: same trades and same random three-year runs as btc_risk_profiles.py, at bigger and bigger bets, until the
account breaks. 2026 prices are never used.

Run:    python backtests/btc_risk_limits_sweep.py --data /folder/with/BTCUSDm_M1_csv --png out.png
        leave out --data to redraw the chart from the saved numbers
Writes: results/2026-12-24_BTC_risk_limits_sweep.json and the chart
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import btc_risk_profiles as P

OUT = P.ROOT / "results/2026-12-24_BTC_risk_limits_sweep.json"
RISKS = (1, 2, 2.5, 3, 3.5, 4, 5, 6, 7, 8, 10, 12)
LIMITS = {"3x": 3.0, "5x": 5.0, "8x": 8.0, "off": 1e6}
LATE_STOPS, LATE_SIZE = 3, 3.0
MIN_GROWTH, MAX_HALF, MAX_DROP = 10.3, 25, 75
KILLS = P.KILLS + P.MORE_KILLS["Extreme"]


def late_stops(pr, start):
    """Three losing trades, evenly spread, close at three times their loss."""
    out, last = pr.copy(), start[1:] - 1
    losers = last[pr[last] < 0]
    out[losers[((np.arange(LATE_STOPS) + .5) * len(losers) / LATE_STOPS).astype(int)]] *= LATE_SIZE
    return out


def summary(o):
    eq, dd = o[:, 0], o[:, 1] * 100
    yr = (np.maximum(eq, 1e-9) ** (1 / P.YEARS) - 1) * 100
    r = lambda x: round(float(x), 1)  # noqa: E731
    return dict(growth=r(np.median(yr)), growth_p5=r(np.percentile(yr, 5)), growth_p95=r(np.percentile(yr, 95)), lose_pct=r((eq < 1).mean() * 100),
                drop_median=r(np.median(dd)), drop_p95=r(np.percentile(dd, 95)), half_pct=r((dd >= 50).mean() * 100),
                nearly_all_pct=r((dd >= 90).mean() * 100), kill_pct=round(float((o[:, 2] >= 0).mean() * 100), 2))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data")
    ap.add_argument("--png", required=True)
    a = ap.parse_args()
    if not a.data:
        return chart(json.loads(OUT.read_text())["rows"], a.png)
    m = P.L.load_m1("BTC", Path(a.data) / P.N.FILES["BTC"])
    pt, pr, _, start, info = P.build_paths(m)
    entry, exit_ = np.array([x["entry"] for x in info]), np.array([x["exit"] for x in info])
    mod, gap = entry % P.DAY, np.r_[0, np.maximum(entry[1:] - exit_[:-1], 0)]
    size, r = 100 / np.array([x["stop_pct"] for x in info]), np.array([x["r"] for x in info])
    weak = P.shrink_winners(pr, start, P.EDGE_WEAK)[0]
    edges = dict(backtest=pr, unseen=P.shrink_winners(pr, start, P.EDGE_UNSEEN)[0], weak=weak, weak_late=late_stops(weak, start))

    def sim(edge, risk, limit, day=P.OFF, week=P.OFF, kill=100.0, streak=10 ** 6):
        # account() refuses trades above 3x, so scale the size it sees to test another limit
        o = P.many(P.SIMS, P.SEED, P.BLOCK, pt, edges[edge], start, mod, gap, size * P.MAX_EXPOSURE / limit, P.YEARS * P.YEAR,
                   risk / 100, day / 100, week / 100, kill / 100, streak, 3)
        return summary(o)

    saved = json.loads(P.OUT.read_text())["bet_size_curve"]
    rows = []
    for name, limit in LIMITS.items():
        for risk in RISKS:
            blocked = risk / 100 * size > limit
            twin = next((x for x in rows if x["risk"] == risk and x["blocked"] == 0), None)
            row = dict(limit=name, risk=risk, blocked=int(blocked.sum()), blocked_r=round(float(r[blocked].sum()), 1),
                       biggest_trade_x=round(float((risk / 100 * size)[~blocked].max()), 1))
            row |= {e: twin[e] for e in edges} if twin and not blocked.any() else {e: sim(e, risk, limit) for e in edges}
            w = row["weak"]
            row["broken"] = [k for k, bad in dict(less_than_extra_bold=w["growth"] < MIN_GROWTH, half_too_often=w["half_pct"] > MAX_HALF,
                                                  drop_75=w["drop_p95"] >= MAX_DROP, late_stops_lose=row["weak_late"]["growth"] < 0).items() if bad]
            rows.append(row)
            old = saved.get(str(risk)) if name == "3x" else None
            assert not old or (old["weak"]["growth_median"], old["weak"]["drop_p95"]) == (w["growth"], w["drop_p95"]), "differs from the profile report"

    def brakes(risk, limit):
        """Caps and kill switch by the rules of the risk profiles plan."""
        lim, base = LIMITS[limit], sim("backtest", risk, LIMITS[limit], streak=4)["growth"]
        d, w = next((d * risk, w * risk) for w in P.WEEKLY_R for d in P.DAILY_R if d <= w
                    and sim("backtest", risk, lim, d * risk, w * risk, streak=4)["growth"] >= base * .95)
        for k in KILLS:
            res = {e: sim(e, risk, lim, d, w, k, 4) for e in ("backtest", "weak")}
            if res["weak"]["kill_pct"] <= 10 and res["backtest"]["kill_pct"] <= 1:
                z = P.account(np.arange(len(r)), pt, pr, start, mod, gap, size * P.MAX_EXPOSURE / lim, 10 ** 9, risk / 100, d / 100, w / 100, k / 100, 4, 3)
                return dict(risk=risk, limit=limit, day=d, week=w, kill=k, real_order_end_10k=round(z[0] * 1e4), real_order_drop=round(z[1] * 100, 1),
                            **{e: sim(e, risk, lim, d, w, k, 4) for e in edges})
        return dict(risk=risk, limit=limit, day=d, week=w, kill=None)

    ok = [x for x in rows if not x["broken"]]
    top = max(ok, key=lambda x: (x["risk"], -LIMITS[x["limit"]]))
    picks = dict.fromkeys([(top["risk"], top["limit"]), (3, "5x")])
    keep = m.t < P.L.to_min(P.L.HOLDOUT)
    o, h, lo, c, t = m.o[keep], m.h[keep], m.l[keep], m.c[keep], m.t[keep]
    jump = np.abs(o[1:] / c[:-1] - 1) * 100
    near = np.diff(t) <= 5
    doc = dict(plan="results/plans/2026-12-24_BTC_risk_limits_sweep_plan.md", sims=P.SIMS, years=P.YEARS, trades=len(r),
               late_stops=dict(count=LATE_STOPS, times_the_loss=LATE_SIZE), broken_if=dict(weak_growth_below=MIN_GROWTH, half_pct_above=MAX_HALF, drop_p95_from=MAX_DROP),
               market_jumps_pct=dict(biggest_minute_range=round(float(((h - lo) / o).max() * 100), 1), biggest_gap_between_minutes=round(float(jump[near].max()), 1),
                                     biggest_gap_after_a_pause=round(float(jump[~near].max()), 1)),
               rows=rows, highest_unbroken=[top["risk"], top["limit"]], with_brakes=[brakes(*x) for x in picks])
    OUT.write_text(json.dumps(doc, indent=1) + "\n")
    for x in rows:
        print(x["limit"], x["risk"], "blocked", x["blocked"], x["blocked_r"], "max", x["biggest_trade_x"],
              *[(e, x[e]["growth"], x[e]["drop_p95"], x[e]["half_pct"], x[e]["nearly_all_pct"], x[e]["lose_pct"]) for e in edges], x["broken"])
    print(doc["market_jumps_pct"], doc["highest_unbroken"], *doc["with_brakes"], sep="\n")
    chart(rows, a.png)


def chart(rows, png):
    ink, ink2, grid = "#191919", "#666666", "#e6e6e6"
    colors = {"3x": "#257de0", "5x": "#f47230", "off": "#00b894"}
    names = {"3x": "3x (today)", "5x": "5x", "off": "no limit"}
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11})
    fig, axes = plt.subplots(2, 1, figsize=(8, 9), dpi=200, sharex=True)
    fig.subplots_adjust(left=.09, right=.96, top=.84, bottom=.1, hspace=.2)
    for ax, key, title in ((axes[0], "growth", "Yearly growth, middle run (%)"), (axes[1], "half_pct", "Runs that fall by half at some point (%)")):
        for lim, col in colors.items():
            xs = [x for x in rows if x["limit"] == lim and x["risk"] <= 8]
            ax.plot([x["risk"] for x in xs], [x["weak"][key] for x in xs], "-o", ms=5, lw=2, color=col, label=names[lim])
        ax.set_title(title, loc="left", fontsize=11.5, color=ink, weight="bold")
        ax.grid(axis="y", color=grid, lw=.8)
        ax.set_axisbelow(True)
        ax.tick_params(length=0, colors=ink2)
        ax.axvspan(2.5, 8.25, color="#f5f5f5", lw=0, zorder=0)
        ax.axvline(2.5, color=ink2, lw=1, ls=(0, (4, 3)))
        ax.set_xlim(.75, 8.25)
        for s in ax.spines.values():
            s.set_visible(False)
    axes[0].axhline(0, color=ink2, lw=1)
    axes[0].set_ylim(-30, 22)
    axes[0].annotate("2.5%: the highest that passed.\nPast it, growth stalls while the drops keep getting worse.", (2.5, 21), xytext=(8, 0),
                     textcoords="offset points", va="top", fontsize=9.5, color=ink)
    axes[1].set_xticks(range(1, 9), [f"{x}%" for x in range(1, 9)])
    axes[1].set_xlabel("Risk per trade", color=ink2)
    fig.text(.03, .955, "How far can the Bitcoin bot's risk be pushed?", fontsize=15, weight="bold", color=ink)
    fig.text(.03, .925, "Weak edge like 2026, 10,000 random three-year runs. Lines: biggest trade allowed against the account.", fontsize=9.5, color=ink2)
    fig.legend(*axes[0].get_legend_handles_labels(), loc="upper left", bbox_to_anchor=(.02, .92), ncol=3, frameon=False, labelcolor=ink)
    fig.text(.03, .02, "Simulated from 427 backtest trades. No daily limit and no kill switch. 2026 prices not used.", fontsize=9, color=ink2)
    fig.savefig(png, facecolor="white")


if __name__ == "__main__":
    main()
