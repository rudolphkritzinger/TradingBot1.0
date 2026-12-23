# Coin data check: Binance vs Exness on Bitcoin (2026-12-23)

**Gate missed: 87.4% (373 of 427 trades) against the 90% written in the [plan](plans/2026-12-23_Coins_TrendH4_plan.md).**
As the plan says, the work stopped here. No other coin has been tested. Tries stay 285.

Scripts: `backtests/coins_trend_v1.py --check` and `research/coin_data_gate_diagnosis.py`. Data up to 2025-12-31 only.

## Result of the same rules on both sources
| | Exness BTC | Binance BTC |
|---|---|---|
| Trades | 427 | 419 |
| Profit factor | 1.61 | 1.64 |
| Total | +149.3R | +155.0R |
| Worst drop | 12.2R | 13.0R |
| 2022 | -2.8R | -9.5R |

The Exness run uses real spreads from 2021 and 0.10% before; the Binance run uses the coin costs in the plan.
This script gives exactly the original 427 trades on Exness data.

## Why it missed
- **The miss is in the early years.** 2018-2020: 107 of 144 trades match (74.3%). 2021-2025: 266 of 283 (94.0%).
- **Prices differed more back then.** The gap was up to about 2% in 2018 and 1.5% in 2019 (95th percentile), and 0.1-0.3% from
  2020. Binance quotes in USDT, not dollars, and the two sources had different prices; which effect dominated was not checked.
- **One different trade shifts the next.** 24 of the 54 missing trades had the same signal on Binance, but that version
  was still in another trade.
- **The signals agree on 95.1% of signal bars,** and month-by-month results have a correlation of 0.97.

## Data quality (all nine coins)
Checksums match Binance's. No impossible bars. 0.13-0.16% of minutes are missing; the longest hole is 10 hours.
XRP's one 80% one-minute move is on its first day of trading (2018-05-04), inside the warm-up before any trade can start.
