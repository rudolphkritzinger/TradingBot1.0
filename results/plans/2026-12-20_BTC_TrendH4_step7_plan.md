# BTC trend breakout H4: step 7 stress tests, walk-forward and Monte Carlo (plan, written before the run)

Written 2026-12-20 12:45 UTC, committed before the run. Rudolph (2026-12-20 12:38 UTC): "OK PR9, 1 - 3 as suggested"
(choice 2 = run walk-forward and Monte Carlo now). Pass bar shown to Rudolph before the run (coordinator, 12:37 UTC).

**In plain words:** walk-forward asks "if we had picked the settings blind, using only older years, would the
next year still have made money?" Monte Carlo shuffles the bot's past trades thousands of times to see how bad a
losing stretch could get by bad luck alone.

## Data and what is NOT touched
- Trades only, no new price runs: `results/runs/2026-12-15_BTC_TRENDH4_v1b.json` (18 settings, Feb 2018 to Dec 2025,
  real BTCUSDm swap, spread and slippage as in the v1b plan). Each setting's trades come from one pass over the whole
  history with indicators that only use past bars, so cutting its trade list by year gives the same trades as
  re-running that year alone.
- **2026 is not used.** The hold-out was used once (2026-12-15) and stays closed.
- No new settings: the walk-forward picks from the same 18 already tried. This is a re-check, not new tries
  (tries count stays 285).

## 1. Walk-forward
- Main design: rolling 3-year training window, test on the next unseen year. Train 2018-2020 → test 2021,
  2019-2021 → 2022, 2020-2022 → 2023, 2021-2023 → 2024, 2022-2024 → 2025. 5 unseen years.
- Pick rule (fixed now): in the training window, the setting with the highest profit factor among settings with at
  least 30 training trades. Ties: more total R.
- Out-of-sample (OOS) result = the picked setting's trades in the test year. The 5 test years are joined into one
  OOS trade list.
- Reported only, not graded (to show the result does not hinge on one design choice): pick by total R instead of PF;
  2-year rolling window (test 2020-2025); expanding window (train from 2018, test 2021-2025).

**Pass bar (walk-forward):** at least 3 of the 5 unseen years profitable, AND the joined OOS profit factor >= 1.2.

## 2. Monte Carlo
- Trades: the frozen setting `n20_k4_sma200`, its 427 in-sample trades (R after costs).
- Account: 0.25% risk per trade, compounded (equity x (1 + 0.0025 x R) after each trade). Drawdown measured in %
  from the highest equity so far, as the bot's 12% kill switch does (TB_PeakEquity).
- Two kinds of runs, 10,000 each, seed 7:
  a. Shuffle: same 427 trades in random order.
  b. Bootstrap: 427 trades drawn at random with replacement (some trades twice, some not at all), so the total
     result also varies.
- Reported: worst drop percentiles (50th, 90th, 95th, 99th), longest losing streak percentiles, share of runs where
  the 12% kill switch would fire, average number of 4-loss pauses per run and per year. Also the real order.
- Reported only, not graded: same at 0.5% and 1% risk; and a "weaker edge" run where every trade is cut by the same
  amount so the average trade equals 2026's hold-out average (+8.2R / 62 trades), in case the future looks like 2026.

**Pass bar (Monte Carlo):** the 95th-percentile worst drop stays under 12% at 0.25% risk, in both the shuffle and the
bootstrap runs.

## Traps and limits (written before the run)
- The 18-setting grid was chosen by us, and the frozen setting was picked after seeing all of 2018-2025. Walk-forward
  only tests whether the *pick* travels; it can't undo that we chose the grid.
- Monte Carlo treats trades as independent. Real trend trades bunch up (good and bad), so real streaks can be
  longer than shuffles suggest. Bootstrap from in-sample trades is also optimistic: they are the best of 18 settings.
- 5 unseen years is a small sample; one bad year swings the result.
