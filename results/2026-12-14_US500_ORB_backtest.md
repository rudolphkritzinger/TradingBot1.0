# US500 opening range breakout: first formal test (24 settings)

**Result: FAIL.** None of the 24 planned settings passed the bar on Dec 2023 to Dec 2025.
The best one (30-minute box, no target, stop at the other side) reached profit factor 1.16
and only just made money in 2025 (+1.0R). The 5- and 15-minute boxes lost money in 2024 at every
setting. Per the plan, we log this and move on to the gap fade instead of adding variations.
2026 was not used.

Run on 2026-12-14 with `backtests/us500_orb_backtest.py`. Full numbers and every trade are in
`2026-12-14_US500_ORB_backtest.json`.

## 1. Pass bar (written before the test, approved by Rudolph 2026-12-14)

- Profit factor 1.2 or more after costs (winnings divided by losses).
- 150 or more trades.
- Profitable in 2024 and in 2025, each on its own.
- Worst drawdown 15R or less (1R = the amount risked on one trade, 0.25% of the account).
- Better than 95% of 200 random-entry runs (same days, coin-flip side, random entry minute 9:45 to 11:30,
  same stop size, target and exit).
- Later, once only, on frozen settings: 2026 profitable with profit factor 1.1 or more. **Not run.**

## 2. Data and costs

- Exness `US500m` M1, `US500m_M1_202312140000_202612141141.csv` (server clock UTC, converted to New York time).
- In-sample: 2023-12-14 to 2025-12-31, 507 full sessions (US holidays and half days removed).
- Spread 0.60 points per trade, slippage 0.10 points on entry, stop and time exit. Targets fill exactly.
  A 2x cost column is shown for information (stress testing is step 7).
- No swap: every trade closes by 12:00 New York.
- Fixed rules: no entry before 9:45 or after 11:30 New York, exit at 12:00, skip box under 0.5x or over 2x the
  previous 20 days' median box (GUESS), skip the first Friday of each month for the jobs report (GUESS).
- Cautious fills: when a 1-minute bar touches the stop, the stop counts first.

## 3. Numbers (sorted by profit factor)

| Box | Target | Stop | Trades | Win | PF | Total R | Worst drop R | 2024 R | 2025 R | Beats random | PF at 2x cost | Checks passed |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 30 min | time exit | other side | 401 | 50% | 1.16 | +23.4 | 11.4 | +25.2 | +1.0 | 97.5% | 1.01 | 5/6 |
| 30 min | time exit | middle | 401 | 38% | 1.09 | +23.3 | 22.3 | +24.9 | +3.0 | 94.5% | 0.93 | 3/6 |
| 30 min | 2.0R | other side | 401 | 50% | 1.06 | +9.4 | 10.7 | +19.4 | -7.1 | 95.5% | 0.93 | 4/6 |
| 30 min | 1.5R | other side | 401 | 51% | 1.01 | +2.1 | 11.1 | +11.1 | -6.2 | 94.5% | 0.89 | 3/6 |
| 30 min | 1.0R | other side | 401 | 53% | 1.01 | +0.8 | 12.4 | +10.0 | -6.9 | 93.5% | 0.88 | 3/6 |
| 30 min | 1.0R | middle | 401 | 53% | 0.97 | -6.3 | 17.7 | -3.8 | -4.3 | 96.0% | 0.79 | 2/6 |
| 30 min | 2.0R | middle | 401 | 41% | 0.96 | -8.6 | 22.9 | +0.6 | -5.5 | 90.5% | 0.80 | 2/6 |
| 15 min | time exit | middle | 424 | 27% | 0.96 | -13.2 | 58.7 | -28.2 | +23.3 | 89.5% | 0.82 | 2/6 |
| 15 min | 1.5R | other side | 424 | 45% | 0.95 | -11.4 | 44.7 | -22.0 | +14.7 | 84.5% | 0.85 | 2/6 |
| 15 min | time exit | other side | 424 | 41% | 0.94 | -13.2 | 47.2 | -27.4 | +18.3 | 74.5% | 0.84 | 2/6 |
| 30 min | 1.5R | middle | 401 | 44% | 0.94 | -14.7 | 25.3 | -4.7 | -6.8 | 90.0% | 0.79 | 1/6 |
| 15 min | 2.0R | other side | 424 | 42% | 0.93 | -15.2 | 45.8 | -22.2 | +11.1 | 80.5% | 0.84 | 2/6 |
| 5 min | time exit | other side | 438 | 35% | 0.93 | -19.8 | 50.1 | -26.2 | +9.1 | 69.0% | 0.82 | 2/6 |
| 15 min | 1.0R | other side | 424 | 51% | 0.90 | -20.4 | 39.3 | -23.0 | +5.8 | 75.5% | 0.76 | 2/6 |
| 15 min | 2.0R | middle | 424 | 36% | 0.90 | -30.5 | 49.7 | -23.6 | -0.1 | 88.5% | 0.76 | 1/6 |
| 5 min | time exit | middle | 438 | 24% | 0.88 | -42.9 | 82.5 | -61.4 | +25.1 | 69.0% | 0.74 | 2/6 |
| 15 min | 1.5R | middle | 424 | 41% | 0.84 | -44.6 | 56.0 | -37.1 | +0.4 | 71.5% | 0.70 | 2/6 |
| 5 min | 2.0R | other side | 438 | 37% | 0.84 | -45.5 | 50.3 | -32.5 | -10.2 | 49.0% | 0.74 | 1/6 |
| 5 min | 1.5R | other side | 438 | 41% | 0.82 | -48.3 | 52.2 | -34.8 | -12.2 | 48.0% | 0.72 | 1/6 |
| 5 min | 1.0R | other side | 438 | 48% | 0.77 | -55.0 | 58.5 | -38.7 | -13.8 | 31.0% | 0.66 | 1/6 |
| 5 min | 2.0R | middle | 438 | 33% | 0.77 | -76.1 | 78.1 | -60.8 | -9.4 | 63.0% | 0.63 | 1/6 |
| 15 min | 1.0R | middle | 424 | 48% | 0.73 | -66.2 | 68.3 | -42.2 | -19.1 | 33.5% | 0.58 | 1/6 |
| 5 min | 1.5R | middle | 438 | 39% | 0.73 | -82.0 | 82.4 | -63.8 | -12.8 | 53.0% | 0.58 | 1/6 |
| 5 min | 1.0R | middle | 438 | 45% | 0.63 | -99.9 | 100.9 | -61.9 | -31.1 | 28.5% | 0.48 | 1/6 |

## 4. What it means and what's next

- **No setting passes**, so the opening range breakout v1 is rejected.
- A pattern is visible: longer boxes (30 minutes) do better than short ones, and three 30-minute settings beat
  95% of random entries. But the edge is too small to survive costs reliably (PF 1.16 at best, about 1.0 at
  2x costs), and nearly all of the profit came in 2024.
- Tuning further (40 to 60-minute boxes, later exits) would be fitting the rules to this data. That's
  the overfitting trap, so it's not done here.
- **Next:** gap fade on US500, as agreed in the plan.

## 5. Checks on this test

- An independent engine (the browser Strategy stress tester, `research/strategy-tester/engine.js`)
  gives identical trades, R values and random-baseline results on all 24 settings.
- Tries used: exactly the 24 planned settings.
- 2026: not traded by this script. Note: during the stress tester build, Claude ran one 2026 check on a
  30-minute box (PF 0.97). It is disclosed in the project doc. Whether 2026 still counts as clean is
  Rudolph's call.
