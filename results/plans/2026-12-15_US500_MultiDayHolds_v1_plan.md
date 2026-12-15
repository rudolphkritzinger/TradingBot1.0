# US500 ideas 1-4 with multi-day holds v1: plan (written before any results)

Written 2026-12-15, committed before the backtest was run. Rudolph: "You can go ahead with retesting
strategies 1-4 with longer holds". Fixed pass bar (doc Step 6) plus a drift check (below).

## Hypothesis
The four intraday ideas had no edge over a few hours, and costs ate them. If their entry signals
carry information over days instead, holding 1-5 sessions makes each move much bigger than the
0.80-point trading cost, and the trades pay.

What would prove it wrong: profits that are no better than random direction, or no better than simply
being long (the US500 rose in 2024-25, so any long-heavy rule can look good by accident).

## One entry per strategy, fixed (not picked by results)
To avoid choosing the best-looking setting from the failed tests, each strategy uses its middle or
"plain" setting, chosen by rule, not by profit:
| Strategy | Entry (unchanged from its intraday test) | Original stop |
|---|---|---|
| 1. Opening range breakout | 15-min box (plan default), first break 9:45-11:30, box size filter and jobs-Friday skip as in v1 | other side of the box |
| 2. Gap fade | gap >= 0.25 ATR (middle), enter 9:45 against the gap, skip if already filled | beyond the opening extreme (min 0.10 ATR) |
| 3. First 30 min predicts last 30 min | previous close to 10:00 signal (the paper's main one), any size, enter 15:30 | 0.20 ATR (middle) |
| 4. Opening drive pullback | drive >= 0.10 ATR, limit at 50% pullback (middle), 10:00-11:29 | at the 9:30 open (min 0.10 ATR) |

## Grid: 32 settings (4 strategies x 4 holds x 2 stops)
| Rule | Options |
|---|---|
| Hold | exit at the close (15:58 bar) of the 1st / 2nd / 3rd / 5th session after the entry day |
| Stop | the strategy's original stop / wide stop 1.0 x ATR from entry |
No targets. Stops are live around the clock (positions are walked through every overnight 1-minute bar).

## Forced exits and limits (project rules)
- Weekend: flat by Friday 21:00 SA time = 19:00 UTC (14:00 NY winter, 15:00 NY summer). A Friday entry
  or a hold reaching Friday exits at the last bar before 19:00 UTC. Strategy 3 enters 15:30 NY (after
  19:00 UTC), so it skips Fridays.
- Holidays and half days: exit at the 15:58 close of the last full session before them.
- One position at a time: a new signal is skipped while a trade is open.
- 0.25% risk per trade, hard stop on every trade.

## Costs
- 0.60 points spread per trade; 0.10 points slippage on market/stop-order entries, stops and time exits
  (strategy 4's limit entry has none).
- Swap: Exness US500m swap values are not in the repo or doc. ESTIMATE until Rudolph reads them from MT5:
  long and short both pay 0.02% of price per night (about 1.2 points at 6,000), conservative because
  shorts often pay less. No triple swap is ever charged because nothing is held over Friday.
  Reported with double swap too.

## Pass bar (all must be true)
1. Profit factor 1.2+ after costs (spread, slippage and swap)
2. 150+ trades
3. Profitable in 2024 and in 2025, each on its own
4. Worst drawdown 15R or less
5. Better than 95% of 200 random-direction runs (same entry times, holds, stop distances and exits)
6. Drift check (new for multi-day holds): total R above the same trades taken always long.
   This applies "beats random" to the index's upward drift; it is not a raised bar.
7. Then, once only, on frozen settings: 2026 profit factor 1.1+, then the demo forward test.

Expected trouble: longer holds mean fewer trades. With one position at a time, 3- and 5-day holds may
fall short of 150 trades in 2 years. More history (US500 M1 before Dec 2023, if MT5 has it) would help.

Tries count: 120 before this test; this test makes it 152.
If none pass: log it as failed, no extra variations.

## Data
Build period Dec 2023 to Dec 2025 only. 2026 bars are cut before anything is built.
