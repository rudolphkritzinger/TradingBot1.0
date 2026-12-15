# US500 overnight range test v1: plan (written before any results)

Written 2026-12-14, committed before the backtest was run. Rudolph asked to test the 5th idea
before the review of why the first four failed. Third test under the fixed pass bar.

## Hypothesis
The highest and lowest prices traded overnight (16:00 New York the day before to 9:30 today) are
levels many traders watch. The first time the regular session reaches one of them after 9:45, price
reacts in a predictable way: either it bounces off (fade) or it breaks through and keeps going
(break). One of the two pays more than it costs.

Both directions are in the grid on purpose (half the settings each), because traders argue both ways.
That counts as 24 tries, the same as any other test.

What would prove it wrong: neither fading nor breaking the first test beats random entries after costs.

## Fixed rules (same for all 24)
- Times are New York; the bot must apply US daylight saving (broker clock is UTC all year).
- Overnight high/low: every 1-minute bar from 16:00 of the previous full session to 9:29 today.
  Used only if the previous full session was the previous business day and it has 100+ bars.
- Day qualifies only if the 9:45 bar opens inside the overnight range.
- First test: the first bar from 9:45 to 12:59 whose high reaches the overnight high or whose low
  reaches the overnight low. A bar that reaches both = no trade. One trade per day.
- Hard stop on every trade, fixed distance from entry. Every trade closes by the 15:58 bar's close
  (Exness often has no 15:59 bar), 61+ minutes before rollover; flat before weekends.
- ATR = average 9:30-16:00 range of the previous 20 full sessions (past data only).
- Costs: 0.60 points spread per trade; 0.10 points slippage on market and stop-order entries, stops
  and time exits. Limit entries and targets fill at their price.
- Cautious fills: on the entry bar only the stop is checked; stop first if a bar touches both;
  a bar that opens past the stop exits at its open.

## Grid: 24 settings (2 x 2 x 2 x 3)
| Rule | Options | Why |
|---|---|---|
| Direction | fade (sell at the high, buy at the low) / break (buy above the high, sell below the low) | The two common readings of these levels |
| Trigger | touch: order resting at the level (fade = limit, break = stop order) / confirm: wait for the test bar to close, enter at the next bar's open, only if that bar closed back inside (fade) or beyond (break) | Does waiting for proof help? |
| Stop | 0.10 / 0.20 x ATR from entry | Tight vs normal |
| Exit | target 1R / target 2R / no target (close 15:59) | |

Window and day counts were set from test frequencies only (no profits looked at): about 371 qualifying
days, 307 with a first test by 13:00. Confirm settings split those days between fade and break, so
some may fall short of 150 trades.

## Pass bar (the fixed bar, same for every test; all must be true)
1. Profit factor 1.2+ after costs
2. 150+ trades
3. Profitable in 2024 and in 2025, each on its own
4. Worst drawdown 15R or less
5. Better than 95% of 200 random-entry runs (same days, coin-flip direction, random entry minute 9:45-12:59
   at that bar's open + slippage, same stop and target distances, same exit time)
6. Then, once only, on frozen settings: 2026 profitable with profit factor 1.1+, then the demo forward test.

Reported but not pass checks: profit factor with double costs; one-step neighbours.
Tries count: 96 before this test; this test makes it 120.

If none pass: log it as failed and do not add variations.

## Data
Build period Dec 2023 to Dec 2025 only. 2026 is cut off before the test sees any data.
