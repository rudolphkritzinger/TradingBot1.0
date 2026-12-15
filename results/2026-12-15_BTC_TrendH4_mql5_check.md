# BTC trend H4: does the MQL5 bot follow the backtest's rules? (step 8 check)

Run on 2026-12-15 with `backtests/btc_trend_mql5_check.py` on `BTCUSDm_M1_201802091000_202612151232.csv`.
Frozen setting n20_k4_sma200. This compares trade entries only (same 4-hour bar, same side). It does not test
the risk guard, which can skip trades the backtest takes (see below).

**Result: the logic matches.** With the backtest's shortcut copied, the replay of the MQL5 rules takes the same
427 of 427 trades. Without the shortcut, the bot takes 404 of them and no others. The 23 missing trades come from one
backtest shortcut: in the entry bar, it counts the stop as hit if the bar's low (or high) reached the stop at any
time in that bar, even **before** the entry. A live bot can't be stopped out by prices from before it entered.
So in the backtest those trades are stopped early, and it re-enters a bar or two later.

| Period | Backtest | MQL5 rules replayed |
|---|---|---|
| Feb 2018 to Dec 2025 | 427 trades, PF 1.61, +149.3R | 404 trades, PF 1.86, +187.5R |
| 2026 hold-out | 62 trades, PF 1.21, +8.2R | 59 trades, PF 1.34, +12.6R |

**Don't read the better numbers as a better strategy.** The backtest is cautious on purpose. The replay fills
on 1-minute bars and leaves out what live trading adds: real slippage, ask-side fills, sell stops that trigger on
the ask, and the guard's skips. The demo forward test (step 9) gives the real answer. The settings stay frozen.

Expected live differences from the backtest (all by design):
- The guard skips or delays entries during the news pause (±15 min, high-impact USD news), when the spread is
  more than 1.5x normal, after 4 losses in a row (for the rest of the day), and when a loss cap is reached.
- Buys fill at the ask when the bid passes the 20-bar high. The backtest fills at the high and adds the spread
  as a cost.
- Exness weekend maintenance can reject orders. The bot keeps trying while the break holds in that bar.

## Raw output

```
== In-sample (to Dec 2025): backtest vs MQL5 logic replay
Python backtest trades: 427   MQL5-logic trades: 404   same bar and side: 404 (94.6% of backtest)
  only in backtest: 23
    2019-02-06 12:00 UTC  SELL
    2019-03-05 16:00 UTC  BUY
    2019-03-09 04:00 UTC  BUY
    2019-08-29 00:00 UTC  SELL
    2019-09-09 04:00 UTC  SELL
    2020-02-11 16:00 UTC  BUY
    2020-07-27 04:00 UTC  BUY
    2020-10-08 16:00 UTC  BUY
    2022-05-05 16:00 UTC  SELL
    2022-07-28 00:00 UTC  BUY
    2022-11-05 00:00 UTC  BUY
    2023-02-13 16:00 UTC  SELL
    2023-08-01 12:00 UTC  SELL
    2023-08-07 16:00 UTC  SELL
    2023-09-19 12:00 UTC  BUY
  only in MQL5 logic: 0
  backtest: 427 trades, PF 1.61, total +149.3R, win 35% | MQL5 logic: 404 trades, PF 1.86, total +187.5R, win 38%

== Same, with the backtest's cautious entry-bar stop copied (checks the rest of the logic)
Python backtest trades: 427   MQL5-logic trades: 427   same bar and side: 427 (100.0% of backtest)
  only in backtest: 0
  only in MQL5 logic: 0

== 2026 hold-out: backtest vs MQL5 logic replay
Python backtest trades: 62   MQL5-logic trades: 59   same bar and side: 59 (95.2% of backtest)
  only in backtest: 3
    2026-01-02 16:00 UTC  BUY
    2026-11-06 12:00 UTC  SELL
    2026-12-15 04:00 UTC  SELL
  only in MQL5 logic: 0
  backtest: 62 trades, PF 1.21, total +8.2R, win 23% | MQL5 logic: 59 trades, PF 1.34, total +12.6R, win 24%
```
