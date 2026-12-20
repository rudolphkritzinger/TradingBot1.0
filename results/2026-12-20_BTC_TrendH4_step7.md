# BTC trend breakout H4: step 7 stress tests (walk-forward + Monte Carlo)

Run 2026-12-20. Plan written first: [plan](plans/2026-12-20_BTC_TrendH4_step7_plan.md). Script: `backtests/btc_trend_step7.py`. Trades from [`runs/2026-12-15_BTC_TRENDH4_v1b.json`](runs/2026-12-15_BTC_TRENDH4_v1b.json) (Feb 2018 to Dec 2025, real swap). 2026 not used. Re-check, not new tries (tries stay 285).

**Verdict: PASS.** Walk-forward PASS, Monte Carlo PASS.

## 1. Walk-forward (graded: rolling 3-year window, pick by PF, min 30 training trades)

Bar: at least 3 of 5 unseen years profitable, and joined unseen-year PF >= 1.2.

| Trained on | Picked setting | Train PF | Unseen year | Trades | PF | Total R | Frozen setting that year (R) |
|---|---|---|---|---|---|---|---|
| 2018-2020 | `n20_k4_sma200` | 2.03 | 2021 | 52 | 1.31 | +9.7 | +9.7 |
| 2019-2021 | `n20_k4_sma200` | 1.79 | 2022 | 55 | 0.92 | -2.8 | -2.8 |
| 2020-2022 | `n20_k4_sma200` | 1.48 | 2023 | 64 | 1.87 | +36.7 | +36.7 |
| 2021-2023 | `n20_k4_sma200` | 1.41 | 2024 | 53 | 1.74 | +21.3 | +21.3 |
| 2022-2024 | `n20_k4_sma200` | 1.53 | 2025 | 59 | 1.16 | +4.9 | +4.9 |

**Joined unseen years:** 283 trades, PF 1.42, +69.8R, worst drop 12.2R, 4 of 5 years profitable.

Other designs (reported only, not graded):

| Design | Unseen years | Profitable | Trades | PF | Total R | Picks |
|---|---|---|---|---|---|---|
| Rolling 3-year window, pick by total R | 5 | 4 | 302 | 1.34 | +61.8 | 2021: n20_k4_none, 2022: n20_k4_sma200, 2023: n20_k4_sma200, 2024: n20_k4_sma200, 2025: n20_k4_sma200 |
| Rolling 2-year window, pick by PF | 6 | 5 | 318 | 1.42 | +80.1 | 2020: n20_k4_none, 2021: n20_k4_sma200, 2022: n100_k4_sma200, 2023: n100_k4_sma200, 2024: n20_k4_sma200, 2025: n20_k4_sma200 |
| Expanding window from 2018, pick by PF | 5 | 4 | 283 | 1.42 | +69.8 | 2021: n20_k4_sma200, 2022: n20_k4_sma200, 2023: n20_k4_sma200, 2024: n20_k4_sma200, 2025: n20_k4_sma200 |

## 2. Monte Carlo (10,000 runs each, seed 7, frozen `n20_k4_sma200`, 427 trades, compounded)

Bar: 95th-percentile worst drop under 12% at 0.25% risk, shuffle and bootstrap.

| Risk per trade | Run type | Worst drop: median | 90th pct | 95th pct | 99th pct | Kill switch (12%) fires | Longest losing streak: median | 95th pct | 99th pct | 4-loss pauses per run | Runs that lose money |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.25% | shuffle | 5.0% | 7.0% | 7.7% | 9.4% | 0.05% of runs | 12 | 18 | 21 | 32.4 | 0.0% |
| 0.25% | bootstrap | 5.0% | 7.6% | 8.7% | 10.9% | 0.51% of runs | 12 | 18 | 22 | 32.5 | 0.2% |
| 0.5% | shuffle | 9.8% | 13.6% | 15.1% | 18.1% | 21.20% of runs | 12 | 18 | 21 | 32.4 | 0.0% |
| 0.5% | bootstrap | 9.9% | 14.8% | 16.7% | 20.9% | 26.17% of runs | 12 | 18 | 22 | 32.5 | 0.1% |
| 1% | shuffle | 18.7% | 25.6% | 28.1% | 33.2% | 98.83% of runs | 12 | 18 | 21 | 32.4 | 0.0% |
| 1% | bootstrap | 19.0% | 27.8% | 31.2% | 37.9% | 96.50% of runs | 12 | 18 | 22 | 32.5 | 0.2% |
| 0.25%, weaker edge (2026 average) | shuffle | 8.9% | 12.4% | 13.6% | 16.1% | 12.78% of runs | 14 | 21 | 24 | 39.8 | 0.0% |
| 0.25%, weaker edge (2026 average) | bootstrap | 9.2% | 15.0% | 17.0% | 21.3% | 24.20% of runs | 14 | 21 | 26 | 40.0 | 16.3% |

Real order at 0.25% risk: worst drop 3.0%, longest losing streak 10, 4-loss pauses 31 (3.9 a year over ~7.85 years).
4-loss pauses per year (shuffle, 0.25%): 4.1.
Weaker edge = every trade cut by 0.218R so the average trade is 0.132R (2026 hold-out average, [holdout_log.json](holdout_log.json)).

## Limits

- We chose the 18-setting grid ourselves after seeing the data; walk-forward only tests whether the pick travels.
- Monte Carlo treats trades as independent; real trend trades bunch up, so real streaks can be longer.
- In-sample trades are the best of 18 settings, so Monte Carlo is on the optimistic side; the weaker-edge row covers that.
- 5 unseen years is a small sample.
