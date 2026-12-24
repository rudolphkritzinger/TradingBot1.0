# ETH joins the demo test: what to expect, and the pass bar (written before the first trade)

**In plain words:** ETH gets the Bitcoin bot's exact rules on its own practice account. The rules match the backtest trade for trade. This page says
what a normal good or bad run looks like, so we can't move the goalposts later.

No new settings and no new test: the same 406 ETH trades as in [stage 1](2026-12-23_Coins_TrendH4_stage1.md), 2018 to 2025, Binance prices, assumed costs. Tries
unchanged. Script: `backtests/eth_trend_demo_prep.py`.

## Do the bot's rules match the backtest?
- With the backtest's cautious shortcut copied: **406 of 406** trades.
- As it trades live: 390 of 406. The other 16 are fake early stop-outs in the backtest, the same effect as on Bitcoin. Don't read the difference as an improvement.

## What is normal? (20,000 random draws, no overnight fee, because the account is swap-free)
| | Worst 5% | Worst 25% | Middle |
|---|---|---|---|
| Total after 30 trades | -8.6R | +1.7R | +10.9R |
| Worst drop in 30 trades | 13.3R | 8.9R | 6.6R |

About 1 in 5 runs of 30 trades loses money even if the backtest is right. Expect about 51 trades a year, so 30 trades take about 7 months.
The longest losing run was 11. With the overnight fee: PF 1.79 instead of 1.82, and almost the same table.

Kill switch (12%) over three years at 0.25% risk: 0% of runs with the backtest's edge, **7%** with an edge as weak as ETH had in 2026 (0.12R a trade,
[2026 check](2026-12-23_ETH_TrendH4_v2_2026_check.md)).

## Demo pass bar for ETH
**Part A, the machinery (4 weeks):** the same five points as for Bitcoin ([STATUS.md](../STATUS.md), section 3b). Costs are measured against what the backtest assumed: 0.10%
spread, 0.02% slippage per side.

**Part B, the results (first 30 trades):**

| Grade | Total R after 30 trades | Worst drop | Then |
|---|---|---|---|
| Green | +1.7R or better | 8.9R or less | Part B passed |
| Amber | -8.6R to +1.7R | 8.9R to 13.3R | Run to 60 trades and check again |
| Red | worse than -8.6R | more than 13.3R | Stop, find out why |

Each bot is graded alone. A good ETH run can't rescue a bad Bitcoin run, or the other way round.

## Still open in earlier steps (going ahead is an override)
| Step | Open for ETH |
|---|---|
| 3 Data | Binance and Exness prices matched on 87.4% of Bitcoin trades, 90% was needed. Exness's real ETH costs are unknown |
| 4 Research | Missed three lines of the fixed bar: worst drop 19.6R, beats 94.1% of random, no better than always buying |
| 7 Stress test | No year-by-year check of its own. The settings were frozen on Bitcoin, so nothing was picked on ETH |
| Order | The Bitcoin bot's Part A isn't finished, so a bug could hit both |

## Traps
- **ETH was the best of eight coins, chosen after the fact.** On eight other new coins the rules barely broke even (PF 1.08, [repairs](2026-12-23_Trend_Repairs_v3.md)). Expect
  less than the table shows. That makes amber or red more likely, which is the point of the bar.
- ETH and Bitcoin move together, so 30 trades on each are less than 60 separate trades.
