# US500 opening drive pullback v1: plan (written before any results)

Written 2026-12-14, committed before the backtest was run. Rudolph picked this idea on the
decision card ("Opening drive pullback"). Second test under the fixed pass bar.

## Hypothesis
When the US500 moves strongly in one direction from the 9:30 New York open to 10:00 (the
"opening drive"), big buyers or sellers are still active. Buying the first pullback after an up
drive (selling the first bounce after a down drive) catches the continuation, and pays more than it costs.

What would prove it wrong: pullbacks keep going (the drive reverses), or the continuation is too
small to cover costs. Fails the random-entry check if any entry after 10:00 does as well.

## Fixed rules (same for all 24)
- Times are New York; the bot must apply US daylight saving (broker clock is UTC all year).
- Drive = 10:00 price (close of the 9:59 bar) minus the 9:30 open, measured in ATR
  (ATR = average 9:30-16:00 range of the previous 20 full sessions, past data only).
- Drive extreme = highest high (up drive) or lowest low (down drive) from 9:30 to 10:00.
- Entry: a limit order placed at 10:00 at the pullback level = extreme minus depth x (extreme - 9:30 open)
  (up drive; mirrored for down). Live from 10:00 to 11:29. Fills at the level, or at the bar's open
  if a bar opens beyond it. No fill by 11:30 = no trade. One trade per day. No entry before 9:45 (rule met).
- Hard stop on every trade, at least 0.10 x ATR from entry.
- Costs: 0.60 points spread per trade; 0.10 points slippage on stop and time exits (limit entries
  and targets fill at their price). Cautious fills: on the fill bar only the stop is checked; if a
  later bar touches stop and target, the stop counts; a bar that opens past the stop exits at its open.
- 0.25% risk per trade (results in R). US holidays and half days excluded. Flat well before rollover and weekends.

## Grid: 24 settings (2 x 3 x 2 x 2)
| Rule | Options | Why |
|---|---|---|
| Drive size | 0.10 / 0.20 x ATR | From drive sizes only (no profits looked at): keeps about 59% / 33% of days |
| Pullback depth | 0.33 / 0.50 / 0.62 of the drive | Shallow, half, deep retrace |
| Stop | at the 9:30 open (the whole drive undone = idea wrong) / fixed 0.15 x ATR from entry | Structure stop vs plain distance |
| Exit | target = drive extreme, else close at 12:00 / no target, close at 15:59 (15:58 bar close) | Retest of the high vs ride a trend day |

The 0.20 ATR drive keeps about 165 days before fills, so its settings may fall short of 150 trades.

## Pass bar (the fixed bar, same for every test; all must be true)
1. Profit factor 1.2+ after costs
2. 150+ trades
3. Profitable in 2024 and in 2025, each on its own
4. Worst drawdown 15R or less
5. Better than 95% of 200 random-entry runs (same days, coin-flip direction, random entry minute 10:00-11:29
   at that bar's open + slippage, same stop and target distances, same exit time)
6. Then, once only, on frozen settings: 2026 profitable with profit factor 1.1+, then the demo forward test.

Reported but not pass checks: profit factor with double costs; one-step neighbours.
Tries count: 72 before this test; this test makes it 96.

## Known gap (flagged before the run)
The confirmed risk rule says no trades within 15 minutes of high-impact news. US data often comes out
at 10:00 (ISM, consumer confidence, JOLTS). We have no news calendar in the backtest, so 10:00-10:15
fills on those days are included. A passing setting would need a re-run with those days removed.

If none pass: log it as failed and do not add variations.

## Data
Build period Dec 2023 to Dec 2025 only. 2026 is cut off before the test sees any data.
