# BTC trend H4: normal range of 30 demo trades (step 9 pass bar, Part B)

Source trades: `results/runs/2026-12-15_BTC_TRENDH4_v1b.json`, setting `n20_k4_sma200`, 427 trades, Feb 2018 to Dec 2025, real swap. Script: `backtests/btc_demo_range.py` (seed 1, 20000 random draws of 30 trades).

| 30-trade result | Worst 5% | Worst 10% | Worst 25% | Middle (median) |
|---|---|---|---|---|
| Total R, random draws | -10.0 | -6.6 | -0.2 | 8.3 |
| Worst drop R, random draws | 14.4 | 12.4 | 9.6 | 7.1 |
| Total R, real order (rolling) | -2.8 | -0.9 | 3.3 | 10.2 |
| Worst drop R, real order (rolling) | 9.8 | 9.3 | 7.9 | 6.5 |

Share of 30-trade stretches that lost money: 26% (random draws), 11% (real order).

The bar uses the random draws: they are wider (harsher on the bot's luck) than the real order, where winning trades bunch up in trends.
