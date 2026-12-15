# US500 "first 30 minutes predicts the last 30 minutes" v1: plan (written before any results)

Written 2026-12-14, committed before the backtest was run. Rudolph asked for the next test with
"switch to a fixed bar for each test for now. Then, do the next test please." This is the first
test under the fixed pass bar.

## Hypothesis
Published research (Gao, Han, Li and Zhou, "Market intraday momentum", J. Financial Economics 2018)
found that the S&P 500's move from the previous close to 10:00 New York predicts the direction of
the 15:30-16:00 move, and that the 15:00-15:30 move adds to it. If that still holds on the Exness
US500 CFD in 2024-25, trading the last 30 minutes in that direction pays more than it costs.

What would prove it wrong: the direction of the last 30 minutes is no better than a coin flip
(fails the random-entry check), or the edge is too small to cover spread and slippage.

Known caveats before we start: the effect was found on 1993-2013 data; later studies report it
is weaker and concentrated on volatile days. The last-30-minute move is small (median high-low
range 0.24 x ATR, about 12.7 points), so costs (0.80 points per trade) bite hard.

## Fixed rules (same for all 24)
- Times are New York; the bot must apply US daylight saving (broker clock is UTC all year).
- Entry: market order at the 15:30 bar's open. One trade per day, direction from the signal.
- Exit: close of the 15:58 bar (= 15:59:00). Exness often has no 15:59 bar (60 of 507 days in
  2024-25), so we never rely on it. Every trade is flat 61+ minutes before the broker rollover
  (16:00 NY = 20:00 UTC summer, 21:00 UTC winter; rollover 21:00 / 22:00 UTC), and flat before the weekend.
- Hard stop on every trade, fixed distance from entry in ATR (ATR = average 9:30-16:00 range of
  the previous 20 full sessions, past data only). No target: hold to 15:59 unless stopped.
- Previous close = close of the previous full session's 15:58 bar, used only if that session was
  the previous business day (else the "prev close" signals skip that day).
- Costs: 0.60 points spread per trade, 0.10 points slippage on entry, stop and time exit.
  Cautious fills: a bar that opens past the stop exits at its open; stop checked on the entry bar.
- 0.25% risk per trade (results in R, so size does not change them). US holidays and half days excluded.

## Grid: 24 settings (4 x 2 x 3)
| Rule | Options | Why |
|---|---|---|
| Signal | (1) prev close -> 10:00; (2) 9:30 open -> 10:00 (no overnight part); (3) prev close -> 10:00 AND 15:00 -> 15:30 agree (skip if not); (4) 15:00 -> 15:30 only | The paper's main signal, its no-overnight version, its strongest combination, and its second predictor alone |
| Size filter | none / only when the signal move(s) are bigger than their own median size over the previous 20 days | Later research says the effect lives on bigger-move days |
| Stop | 0.10 / 0.20 / 0.30 x ATR | Chosen from the last-30-min range only (no profits looked at): median range is 0.24 ATR |

## Pass bar (the fixed bar, same for every test from now on; all must be true)
1. Profit factor 1.2+ after costs
2. 150+ trades
3. Profitable in 2024 and in 2025, each on its own
4. Worst drawdown 15R or less
5. Better than 95% of 200 random-entry runs (same days, coin-flip direction, same 15:30 entry, same stop and exit)
6. Then, once only, on frozen settings: 2026 profitable with profit factor 1.1+ (logged in results/holdout_log.json), then the demo forward test.

Reported but not pass checks: profit factor with double spread and slippage; one-step neighbours.
Tries count: 48 before this test (24 ORB + 24 gap fade); this test makes it 72.

If none pass: log it as failed and do not add variations.

## Data
Build period Dec 2023 to Dec 2025 only. 2026 is cut off before the test sees any data.
