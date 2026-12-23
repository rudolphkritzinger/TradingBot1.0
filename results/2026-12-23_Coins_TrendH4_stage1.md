# Trend breakout on eight other coins: stage 1 (2026-12-23)

**Verdict: FAIL.** The basket missed two lines of the pass bar: 2023 lost money, and the worst drop was 16.3R against 15R.
Under the [plan](plans/2026-12-23_Coins_TrendH4_plan.md) stage 2 (23 rule changes) is cancelled. Tries: 285 + 8 = **293**.

Frozen rules of the BTC demo bot, 2018-2025, Binance prices, assumed costs. 2026 was not downloaded or used.
Script: `backtests/coins_trend_v1.py`. Every trade: [`runs/2026-12-23_COINS8_TRENDH4_v1.json`](runs/2026-12-23_COINS8_TRENDH4_v1.json).

## The basket against the bar (each coin risks 1/8 R)
| Check | Result | |
|---|---|---|
| PF 1.2 or more after costs | 1.30 | pass |
| 150+ trades | 3,365 | pass |
| Every year profitable | 2023 lost 5.5R | **miss** |
| Worst drop 15R or less | 16.3R (15.9R in exit order) | **miss** |
| Beats 95% of random-direction runs | 99.6% | pass |
| Beats always-long | +72.9R vs +49.4R | pass |
| 5+ of 8 coins with PF 1.2 | 5 | pass |

## Year by year, basket
| 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 |
|---|---|---|---|---|---|---|---|
| +16.1R | +13.1R | +19.7R | +17.7R | +2.2R | -5.5R | +2.9R | +6.8R |

## Each coin
| Coin | Trades | PF | Total R | Worst drop (R) | Years profitable | PF at double cost |
|---|---|---|---|---|---|---|
| ETH | 406 | 1.79 | +176.8 | 19.6 | 8/8 | 1.66 |
| ADA | 404 | 1.53 | +114.6 | 15.4 | 7/8 | 1.44 |
| BNB | 410 | 1.50 | +118.8 | 24.3 | 6/8 | 1.38 |
| TRX | 444 | 1.25 | +66.7 | 28.4 | 6/8 | 1.13 |
| ETC | 443 | 1.24 | +62.3 | 26.5 | 3/8 | 1.17 |
| XRP | 424 | 1.13 | +32.8 | 40.4 | 6/8 | 1.06 |
| EOS | 387 | 1.06 | +14.9 | 50.8 | 6/8 | 1.00 |
| NEO | 447 | 0.99 | -3.3 | 64.9 | 4/8 | 0.93 |

## What it says
- **The pattern is not only Bitcoin.** Seven of eight coins made money, and the direction beat 99.6% of random runs.
- **It has faded (looked at after the result, not a graded check).** 2018-2021: PF 1.66, +66.6R. 2022-2025: PF 1.04, +6.3R. About 91%
  of the profit came before 2022. BTC held up better: PF 1.44, +60.1R over 2022-2025
  ([v1b trades](runs/2026-12-15_BTC_TRENDH4_v1b.json)).
- **Don't pick ETH from this table.** It is the best of eight seen after the fact, beat only 94.1% of random runs, and made
  less than always buying at the same entries (+176.8R vs +179.1R).

## Limits
- Costs are assumptions, not Exness quotes. The data gate was missed (87.4%, bar 90%) and overridden by Rudolph; early years are the
  least reliable, and those are the years with most of the profit.
- Coins move together, so this is far fewer than eight independent tests.

## What happens now
No rule changes, no 2026 check and no coin bot. The BTC bot keeps running unchanged, and its demo test decides the strategy's future.
