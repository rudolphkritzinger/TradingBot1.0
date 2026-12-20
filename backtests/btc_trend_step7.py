"""BTC trend breakout H4, step 7 stress tests: walk-forward and Monte Carlo.

Plan (committed before the run): results/plans/2026-12-20_BTC_TrendH4_step7_plan.md

Plain English: walk-forward picks the settings blind on older years and checks the next unseen year.
Monte Carlo shuffles the bot's past trades 10,000 times to see how bad a losing stretch could get by luck.

Reads only results/runs/2026-12-15_BTC_TRENDH4_v1b.json (trades, no price data). Never touches 2026.
Writes:
  results/runs/2026-12-20_BTC_TRENDH4_WF.json   (standard results file: the walk-forward OOS trade lists)
  results/2026-12-20_BTC_TrendH4_step7.md        (summary with both tests)

Run: python backtests/btc_trend_step7.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from results_format import compute_stats, make_variation, write_results  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / "results/runs/2026-12-15_BTC_TRENDH4_v1b.json"
OUT_MD = ROOT / "results/2026-12-20_BTC_TrendH4_step7.md"
FROZEN = "n20_k4_sma200"
MIN_TRAIN_TRADES = 30
SIMS, SEED = 10_000, 7
RISK = 0.0025
KILL = 0.12
PAUSE_STREAK = 4
HOLDOUT_AVG_R = 8.2 / 62          # results/holdout_log.json, 2026 hold-out (62 trades, +8.2R)


# ---------------------------------------------------------------- walk-forward
def year_trades(v, years):
    ys = {str(y) for y in years}
    return [t for t in v["trades"] if t[0][:4] in ys]


def pick(variations, train_years, by):
    best, key = None, None
    for v in variations:
        st = compute_stats([t[3] for t in year_trades(v, train_years)])
        if st["n"] < MIN_TRAIN_TRADES:
            continue
        k = (st["pf"], st["tot_r"]) if by == "pf" else (st["tot_r"], st["pf"])
        if key is None or k > key:
            best, key = v, k
    return best, key


def walk_forward(variations, windows, by):
    rows, oos = [], []
    for train, test in windows:
        v, key = pick(variations, train, by)
        tt = year_trades(v, [test])
        st = compute_stats([t[3] for t in tt])
        fz = compute_stats([t[3] for t in year_trades(next(x for x in variations if x["id"] == FROZEN), [test])])
        rows.append(dict(train=f"{train[0]}-{train[-1]}", test=test, picked=v["id"], train_pf=key[0] if by == "pf" else key[1],
                         test_n=st["n"], test_pf=st["pf"], test_r=st["tot_r"], frozen_r=fz["tot_r"]))
        oos += tt
    st = compute_stats([t[3] for t in oos])
    prof = sum(r["test_r"] > 0 for r in rows)
    return dict(rows=rows, oos=oos, stats=st, profitable=prof, years=len(rows))


def rolling(n, first_test, last_test=2025):
    return [(list(range(y - n, y)), y) for y in range(first_test, last_test + 1)]


def expanding(first_test, last_test=2025):
    return [(list(range(2018, y)), y) for y in range(first_test, last_test + 1)]


# ---------------------------------------------------------------- Monte Carlo
def path_stats(R, risk):
    """R: (sims, n) trade results. Compounded equity; drawdown in % from peak; streaks."""
    eq = np.cumprod(1.0 + risk * R, axis=1)
    eq = np.concatenate([np.ones((R.shape[0], 1)), eq], axis=1)
    peak = np.maximum.accumulate(eq, axis=1)
    dd = np.max(1.0 - eq / peak, axis=1)
    loss = R <= 0
    longest = np.zeros(R.shape[0], dtype=int)
    cur = np.zeros(R.shape[0], dtype=int)
    pauses = np.zeros(R.shape[0], dtype=int)
    pcur = np.zeros(R.shape[0], dtype=int)
    for j in range(R.shape[1]):
        cur = np.where(loss[:, j], cur + 1, 0)
        longest = np.maximum(longest, cur)
        pcur = np.where(loss[:, j], pcur + 1, 0)
        hit = pcur >= PAUSE_STREAK
        pauses += hit
        pcur = np.where(hit, 0, pcur)          # the pause resets the loss counter
    return dd, longest, pauses


def mc(r, risk, rng):
    n = len(r)
    shuf = np.stack([rng.permutation(r) for _ in range(SIMS)])
    boot = rng.choice(r, size=(SIMS, n), replace=True)
    real = path_stats(r[None, :], risk)
    out = {}
    for name, R in (("shuffle", shuf), ("bootstrap", boot)):
        dd, lg, pz = path_stats(R, risk)
        out[name] = dict(dd50=np.percentile(dd, 50) * 100, dd90=np.percentile(dd, 90) * 100,
                         dd95=np.percentile(dd, 95) * 100, dd99=np.percentile(dd, 99) * 100,
                         kill_pct=(dd >= KILL).mean() * 100,
                         streak50=np.percentile(lg, 50), streak95=np.percentile(lg, 95), streak99=np.percentile(lg, 99),
                         pauses_mean=pz.mean(), loss_runs_pct=(R.sum(axis=1) <= 0).mean() * 100)
    out["real"] = dict(dd=real[0][0] * 100, streak=int(real[1][0]), pauses=int(real[2][0]))
    return out


def main():
    run = json.loads(RUN.read_text())
    vs = run["variations"]
    assert all(t[0] < "2026-01-01" for v in vs for t in v["trades"]), "2026 trade found"

    # ---- walk-forward
    designs = [
        ("wf_roll3_pf", "Rolling 3-year window, pick by PF (graded)", rolling(3, 2021), "pf"),
        ("wf_roll3_r", "Rolling 3-year window, pick by total R", rolling(3, 2021), "r"),
        ("wf_roll2_pf", "Rolling 2-year window, pick by PF", rolling(2, 2020), "pf"),
        ("wf_exp_pf", "Expanding window from 2018, pick by PF", expanding(2021), "pf"),
    ]
    wf = {d[0]: walk_forward(vs, d[2], d[3]) for d in designs}
    main_wf = wf["wf_roll3_pf"]
    wf_pass = main_wf["profitable"] >= 3 and main_wf["stats"]["pf"] >= 1.2

    # ---- Monte Carlo
    fz = next(v for v in vs if v["id"] == FROZEN)
    r = np.array([t[3] for t in fz["trades"]], dtype=float)
    rng = np.random.default_rng(SEED)
    mcs = {risk: mc(r, risk, rng) for risk in (0.0025, 0.005, 0.01)}
    weak = r - (r.mean() - HOLDOUT_AVG_R)
    mc_weak = mc(weak, RISK, rng)
    base = mcs[RISK]
    mc_pass = base["shuffle"]["dd95"] < KILL * 100 and base["bootstrap"]["dd95"] < KILL * 100
    years = 7.85              # Feb 2018 to Dec 2025
    verdict = "pass" if wf_pass and mc_pass else "fail"

    # ---- standard results file (walk-forward OOS trade lists; re-check, not new tries)
    checks = {"wf_years": "At least 3 of 5 unseen years profitable", "wf_pf": "Joined unseen-year PF >= 1.2"}
    variations = []
    for vid, label, _, _ in designs:
        w = wf[vid]
        need = (w["years"] // 2) + 1
        c = {"wf_years": w["profitable"] >= need, "wf_pf": w["stats"]["pf"] >= 1.2}
        variations.append(make_variation(
            vid, label, dict(picks={str(x["test"]): x["picked"] for x in w["rows"]}),
            w["oos"], c, all(c.values()) if vid == "wf_roll3_pf" else False,
            extra=dict(graded=vid == "wf_roll3_pf", profitable_years=w["profitable"], test_years=w["years"])))
    doc = dict(
        test_id="2026-12-20_BTC_TRENDH4_WF", run_date="2026-12-20", kind="backtest", market="BTC", symbol="BTCUSDm",
        strategy="Trend breakout H4, walk-forward (step 7)", strategy_id="TRENDH4", version="wf1", period="in_sample",
        data=dict(file=run["data"]["file"], to="2025-12-31", source_run=RUN.name),
        costs=run["costs"], script="backtests/btc_trend_step7.py",
        pass_bar=dict(text=["Walk-forward: at least 3 of 5 unseen years profitable, and joined unseen-year PF >= 1.2",
                            "Monte Carlo: 95th-percentile worst drop under 12% at 0.25% risk (shuffle and bootstrap)"],
                      checks=checks),
        fixed_settings=dict(note="Re-check of the 18 v1b settings; picks only, no new settings. Not new tries.",
                            min_train_trades=MIN_TRAIN_TRADES),
        grid={}, verdict=verdict,
        summary=(f"Walk-forward {'PASS' if wf_pass else 'FAIL'}: {main_wf['profitable']} of 5 unseen years profitable, "
                 f"joined PF {main_wf['stats']['pf']:.2f}, {main_wf['stats']['tot_r']:+.1f}R. "
                 f"Monte Carlo {'PASS' if mc_pass else 'FAIL'}: 95th-pct worst drop {base['shuffle']['dd95']:.1f}% "
                 f"(shuffle), {base['bootstrap']['dd95']:.1f}% (bootstrap) at 0.25% risk."),
        next="Step 7 done if both pass; carry on to demo (step 9).", variations=variations)
    path = write_results(doc)

    # ---- markdown summary
    f1 = lambda x: f"{x:.1f}"
    L = [
        "# BTC trend breakout H4: step 7 stress tests (walk-forward + Monte Carlo)",
        "",
        f"Run 2026-12-20. Plan written first: [plan](plans/2026-12-20_BTC_TrendH4_step7_plan.md). "
        f"Script: `backtests/btc_trend_step7.py`. Trades from [`runs/{RUN.name}`](runs/{RUN.name}) "
        f"(Feb 2018 to Dec 2025, real swap). 2026 not used. Re-check, not new tries (tries stay 285).",
        "",
        f"**Verdict: {verdict.upper()}.** Walk-forward {'PASS' if wf_pass else 'FAIL'}, Monte Carlo {'PASS' if mc_pass else 'FAIL'}.",
        "",
        "## 1. Walk-forward (graded: rolling 3-year window, pick by PF, min 30 training trades)",
        "",
        "Bar: at least 3 of 5 unseen years profitable, and joined unseen-year PF >= 1.2.",
        "",
        "| Trained on | Picked setting | Train PF | Unseen year | Trades | PF | Total R | Frozen setting that year (R) |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for x in main_wf["rows"]:
        L.append(f"| {x['train']} | `{x['picked']}` | {x['train_pf']:.2f} | {x['test']} | {x['test_n']} | "
                 f"{x['test_pf']:.2f} | {x['test_r']:+.1f} | {x['frozen_r']:+.1f} |")
    s = main_wf["stats"]
    L += ["", f"**Joined unseen years:** {s['n']} trades, PF {s['pf']:.2f}, {s['tot_r']:+.1f}R, worst drop {s['dd_r']:.1f}R, "
          f"{main_wf['profitable']} of 5 years profitable.", "",
          "Other designs (reported only, not graded):", "",
          "| Design | Unseen years | Profitable | Trades | PF | Total R | Picks |", "|---|---|---|---|---|---|---|"]
    for vid, label, _, _ in designs[1:]:
        w = wf[vid]
        picks = ", ".join(f"{x['test']}: {x['picked']}" for x in w["rows"])
        L.append(f"| {label} | {w['years']} | {w['profitable']} | {w['stats']['n']} | {w['stats']['pf']:.2f} | "
                 f"{w['stats']['tot_r']:+.1f} | {picks} |")
    L += ["", f"## 2. Monte Carlo ({SIMS:,} runs each, seed {SEED}, frozen `{FROZEN}`, {len(r)} trades, compounded)", "",
          "Bar: 95th-percentile worst drop under 12% at 0.25% risk, shuffle and bootstrap.", "",
          "| Risk per trade | Run type | Worst drop: median | 90th pct | 95th pct | 99th pct | Kill switch (12%) fires | "
          "Longest losing streak: median | 95th pct | 99th pct | 4-loss pauses per run | Runs that lose money |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for risk, m in list(mcs.items()) + [("weak", mc_weak)]:
        lab = "0.25%, weaker edge (2026 average)" if risk == "weak" else f"{risk*100:g}%"
        for kind in ("shuffle", "bootstrap"):
            q = m[kind]
            L.append(f"| {lab} | {kind} | {f1(q['dd50'])}% | {f1(q['dd90'])}% | {f1(q['dd95'])}% | {f1(q['dd99'])}% | "
                     f"{q['kill_pct']:.2f}% of runs | {q['streak50']:.0f} | {q['streak95']:.0f} | {q['streak99']:.0f} | "
                     f"{q['pauses_mean']:.1f} | {q['loss_runs_pct']:.1f}% |")
    rl = base["real"]
    L += ["", f"Real order at 0.25% risk: worst drop {rl['dd']:.1f}%, longest losing streak {rl['streak']}, "
          f"4-loss pauses {rl['pauses']} ({rl['pauses']/years:.1f} a year over ~7.85 years).",
          f"4-loss pauses per year (shuffle, 0.25%): {base['shuffle']['pauses_mean']/years:.1f}.",
          f"Weaker edge = every trade cut by {r.mean()-HOLDOUT_AVG_R:.3f}R so the average trade is "
          f"{HOLDOUT_AVG_R:.3f}R (2026 hold-out average, [holdout_log.json](holdout_log.json)).",
          "", "## Limits", "",
          "- We chose the 18-setting grid ourselves after seeing the data; walk-forward only tests whether the pick travels.",
          "- Monte Carlo treats trades as independent; real trend trades bunch up, so real streaks can be longer.",
          "- In-sample trades are the best of 18 settings, so Monte Carlo is on the optimistic side; the weaker-edge row covers that.",
          "- 5 unseen years is a small sample."]
    OUT_MD.write_text("\n".join(L) + "\n")
    print("\n".join(L))
    print("->", path.name)


if __name__ == "__main__":
    main()
