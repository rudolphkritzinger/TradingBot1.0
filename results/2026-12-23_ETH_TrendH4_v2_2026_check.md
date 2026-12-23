# New ETH trend version: the one 2026 check (2026-12-23)

**Verdict: FAIL.** On seven coins in January to November 2026 the frozen version made 133 trades, profit factor (PF) **0.99**, total **-1.2R**. It
needed a total above 0 and PF 1.1. By the [plan](plans/2026-12-23_ETH_TrendH4_v2_2026_check_plan.md), written before any price was
downloaded, the version is dropped and ETH tuning ends. These coins' 2026 prices are now used up.

Frozen rules: 30-bar breakout, longs only, 200-bar filter, first stop 2 ATR, trail 6 ATR. Script: `backtests/eth_trend_v2_2026.py`.
Trades: [`2026-12-23_ETH_TrendH4_v2_2026_trades.json`](2026-12-23_ETH_TrendH4_v2_2026_trades.json). Logged in [`holdout_log.json`](holdout_log.json).

| Coin | Trades | PF | Total R | Current rules, PF / total R | Coin's price |
|---|---|---|---|---|---|
| ETH | 22 | 1.12 | +2.0 | 1.17 / +6.7 | -44% |
| XRP | 18 | 0.75 | -3.5 | 0.98 / -0.8 | -49% |
| TRX | 17 | 2.88 | +20.1 | 1.25 / +7.9 | +3% |
| ADA | 16 | 0.66 | -3.6 | 0.99 / -0.5 | -56% |
| ETC | 19 | 0.68 | -5.0 | 0.93 / -2.7 | -50% |
| NEO | 19 | 0.38 | -10.3 | 0.77 / -8.6 | -56% |
| BNB | 22 | 0.93 | -1.0 | 0.96 / -1.7 | -36% |
| **All seven** | **133** | **0.99** | **-1.2** | 1.00 / +0.4 | |

## What it means
- **PF 2.86 on 2018-2025 became 1.12 on ETH in 2026,** and 0.99 across the coins. The high score did not carry over.
- **It was a hard year for a version that only buys:** six of the seven coins fell 36% to 56%. It lost less than buying at random times (middle PF 0.79) and beat
  74% of those random runs, well short of the 95% we normally ask for.
- **One month carried it.** August made +40.2R. Every other month with trades lost money, May the most (-15.3R).
- **Without its single best trade** (ETH, 19 August, +15.4R) the PF is 0.83. At double cost it is 0.84.
- **Worst drop 41.6R** with 1R risked on every coin's trade. Coins lose together, so running seven at once stacks the risk.
- The current rules (both directions) did no better: PF 1.00 over 390 trades. That is weak news for trend breakouts on these coins, but it was not the
  test, and Bitcoin has its own 2026 result (PF 1.21).

## Notes
- The first launch stopped before showing any result: a safety check compared saved results rounded to 4 decimals too strictly. Only that check was
  fixed. The frozen rules and the pass bar did not change.
- All trades had closed before the data ended. No missing minutes or impossible bars. Costs are assumed, not Exness quotes.
