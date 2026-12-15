# Niche ideas v1: plan (written before any results)

Written 2026-12-15, committed before any backtest was run. Source of the ideas:
the report "Niche strategy ideas to test" (https://claude.ai/artifact/YGq5d7V54SyYUFAY2dcHN4).
Rudolph (2026-12-15): "you can do research and decide yourself please. Rather test more then less
so that we can figure out what works and what doesn't." So Claude picked the ideas, rules and filters below.

## Data (exported by Rudolph from the Exness MT5 demo)
| Market | File | Used in sample | Hold-out |
|---|---|---|---|
| BTCUSDm M1 | BTCUSDm_M1_201802091000_202612151232.csv | 2018-02-09 to 2025-12-31 | 2026 |
| XAUUSDm M1 | XAUUSDmM1_2016-2026.csv (M1 starts 2017-04-27; daily rows before) | 2017-04-27 to 2025-12-31 | 2026 |
| US500m, USTECm, US30m, DE30m D1 | *_Daily_2018..._20261215.csv | 2018-07 (DE30 2018-01) to 2025-12-31 | 2026 |
| US500m M1 | US500m_M1_202312140000_202612141141.csv | 2024-2025 (as before) | 2026 |

Sunday stub bars in the daily files are merged into Monday. Daily bars are UTC days.

## Fixed pass bar (same as every test, doc Step 6)
1. Profit factor 1.2 or more after spread, slippage and swap
2. 150 or more trades
3. Profitable in every calendar year of the in-sample period, each on its own
4. Worst drawdown 15R or less
5. Better than 95% of 200 random runs (random direction for two-sided rules; random timing for long-only rules)
6. Two-sided rules only: total R above the same trades taken always long (drift check)
Then once, on frozen settings: 2026 profitable with profit factor 1.1 or more, then demo forward test.
Note: the bar was written for 2 years of data. Here samples are 5-9 years, so rule 3 and rule 4 are
much stricter than before. The bar is not changed; near misses are reported separately.

## Project risk rules applied in every test
- Hard stop on every trade, placed at entry. 1R = entry to stop. One position at a time per test.
- No new entries 20:30-22:30 UTC (covers Exness rollover 21:00 summer / 22:00 winter, +-30 min).
- Weekend flat for indices and gold (decision below): exit by Friday 19:00 UTC on M1 tests;
  daily index tests exit at Friday's daily close (about 2 hours later; flagged).
- BTC trades 24/7 and may hold over weekends.
- Not simulated (portfolio level): daily/weekly caps, 4-loss pause, news blackouts. Flagged.

## Gold weekend decision (Claude decided, Rudolph delegated)
Gold is treated like indices and oil: flat by Friday 19:00 UTC. Reason: gold closes for the weekend and
can reopen far from Friday's price, so a hard stop cannot protect a weekend position.

## Costs (ESTIMATES: no swap or spread screenshots were sent)
| Market | Spread | Slippage per side | Swap per night held (long and short) |
|---|---|---|---|
| BTC | recorded SPREAD column (2021+), 0.10% of price before 2021 | 0.01% of price | 0.05% of price, every night incl. weekends |
| Gold | recorded SPREAD column (2021+), 0.30 USD before 2021 | 0.05 USD | 0.02% of price |
| Indices (D1) | 0.02% of price | 0.005% of price | 0.02% of price |
| US500 M1 | 0.60 points | 0.10 points | none (intraday) |
Every result also shows PF at 2x costs and with zero swap (reported only).

## Tests and grids (134 settings; tries so far 152, so 286 after this)
| Test | Market | Settings |
|---|---|---|
| T1 Trend breakout H4 | BTC | lookback 20/55/100 H4 bars x trailing stop 2/3/4 ATR x filter none/200-bar average = 18 |
| T2 Trend breakout H4 | Gold | same 18 |
| T3 Gold Asia-session drift | Gold | exit 06/08/12 UTC x stop 0.5/1.0 Asia ATR x filter none/after down NY session/above 50-day average = 18 |
| T4 Index washout dip-buy | US500, USTEC, US30, DE30 pooled | trigger 5-day low close/RSI(2)<10/3 lower lows x stop 1.5/2.5 ATR x exit close above 5-day avg/after 3 days = 12 |
| T5 BTC Monday Asia open | BTC | signal weekend momentum/weekend range breakout/always long x hold 8/24 h x stop 1/2 daily ATR = 12 |
| T6 Turn of month | 4 indices + gold + BTC pooled | window -1..+3 / -3..+3 / -4..+3 x stop 2/3 ATR x filter none/above 200-day = 12 |
| T7 Narrow-range breakout | 4 indices + gold + BTC pooled | NR4/NR7 x inside day required yes/no x exit 1 day/3 days/2R target = 12 |
| T8 Gold London breakout | Gold | box 00-07 / 02-07 UTC x target 2/2.5/3R x range filter on/off = 12 (blog rules: 00-07, 2.5R, filter on) |
| T9 BTC late-evening hours | BTC | long 22:30-00:00 UTC, stop 1 daily ATR = 1 |
| T10 BTC CME weekend gap | BTC | gap 0.25/0.5/1.0 daily ATR x stop 1x gap / 1 ATR = 6 |
| T11 Noise-area intraday momentum | US500 M1 | lookback 14/20 days x check every 30/60 min x width 1.0/1.25/1.5 = 12 |

Rule details are in the docstring of backtests/niche_ideas_v1.py (committed with this plan).

## Not tested and why
- FX month-end fix flow and oil EIA-Wednesday momentum: no FX or USOIL data exported yet.
- Gap fade lead fresh-data check: needs US500 M1 before Dec 2023; daily bars cannot show the 9:30 New York open
  or the 15:59 close, so the check is not possible with this data.
- ICT Silver Bullet and funding-rate fade: skipped (weak evidence, subjective rules / outside data).
