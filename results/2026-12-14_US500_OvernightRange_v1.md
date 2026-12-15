# US500 overnight range test v1: FAIL, 0 of 24 settings pass

Run 2026-12-14 on Dec 2023 to Dec 2025 only (507 full sessions, 307 days with a first test). 2026 was not loaded.
Third test under the fixed pass bar. Plan: results/plans/2026-12-14_US500_OvernightRange_v1_plan.md (committed before the run).
Full data: results/runs/2026-12-14_US500_OvernightRange_v1.json. Script: backtests/us500_overnight_range_backtest.py.

## Headline
- 0 of 24 passed. 21 of 24 lost money after costs. Best profit factor 1.07.
- Fade (bet the level holds): 11 of 12 lost money; with 1R targets it beat only 3-8% of random entries. The overnight high/low did not act as a wall.
- Break (bet it goes through): closer to break-even (PF 0.76-1.07); best was break, confirm, stop 0.1 ATR, no target:
  157 trades, +9.3R, but 2025 only +0.2R, worst drop 15.6R, beat 56% of random entries.
- Same pattern as before: one year good, the other bad (fade/touch/0.1/no target: 2024 +60.6R, 2025 -60.0R).

## Table (sorted by PF)
| Setting | Trades | PF | Total R | Worst DD (R) | 2024 R | 2025 R | Beats random | PF 2x costs |
|---|---|---|---|---|---|---|---|---|
| break, confirm, stop 0.1 ATR, no target, out 15:59 | 157 | 1.07 | +9.3 | 15.6 | +9.1 | +0.2 | 56.0% | 0.92 |
| break, confirm, stop 0.1 ATR, target 2R | 157 | 1.02 | +1.7 | 13.5 | -2.8 | +4.5 | 90.0% | 0.81 |
| fade, touch, stop 0.1 ATR, no target, out 15:59 | 307 | 1.00 | +0.6 | 80.6 | +60.6 | -60.0 | 56.5% | 0.88 |
| break, touch, stop 0.2 ATR, target 1R | 307 | 0.99 | -1.0 | 15.0 | -4.9 | +3.8 | 87.0% | 0.85 |
| break, touch, stop 0.1 ATR, no target, out 15:59 | 307 | 0.95 | -13.0 | 33.6 | -1.3 | -11.7 | 47.5% | 0.80 |
| break, touch, stop 0.1 ATR, target 2R | 307 | 0.95 | -11.0 | 22.8 | -3.0 | -8.0 | 84.5% | 0.75 |
| break, confirm, stop 0.1 ATR, target 1R | 157 | 0.93 | -5.9 | 11.6 | +1.6 | -7.5 | 91.0% | 0.73 |
| break, confirm, stop 0.2 ATR, target 2R | 157 | 0.92 | -8.7 | 16.6 | -4.3 | -4.5 | 48.0% | 0.83 |
| break, confirm, stop 0.2 ATR, target 1R | 157 | 0.91 | -6.8 | 16.1 | -5.9 | -0.9 | 62.5% | 0.79 |
| fade, confirm, stop 0.1 ATR, no target, out 15:59 | 149 | 0.91 | -12.6 | 44.8 | +17.9 | -30.5 | 54.5% | 0.79 |
| break, touch, stop 0.2 ATR, target 2R | 307 | 0.90 | -20.8 | 33.5 | -14.0 | -6.8 | 48.5% | 0.82 |
| break, confirm, stop 0.2 ATR, no target, out 15:59 | 157 | 0.90 | -11.7 | 15.3 | -5.9 | -5.8 | 22.5% | 0.81 |
| break, touch, stop 0.2 ATR, no target, out 15:59 | 307 | 0.87 | -30.2 | 41.1 | -15.0 | -15.2 | 20.5% | 0.79 |
| fade, touch, stop 0.2 ATR, no target, out 15:59 | 307 | 0.82 | -43.3 | 63.7 | +13.9 | -57.1 | 15.0% | 0.75 |
| fade, confirm, stop 0.1 ATR, target 2R | 149 | 0.77 | -26.9 | 29.5 | -5.5 | -21.4 | 28.0% | 0.65 |
| fade, touch, stop 0.1 ATR, target 2R | 307 | 0.76 | -55.9 | 57.4 | -19.2 | -36.7 | 25.0% | 0.64 |
| break, touch, stop 0.1 ATR, target 1R | 307 | 0.76 | -42.2 | 44.4 | -23.6 | -18.6 | 57.0% | 0.57 |
| fade, confirm, stop 0.2 ATR, no target, out 15:59 | 149 | 0.71 | -33.8 | 38.3 | -7.6 | -26.2 | 19.5% | 0.65 |
| fade, confirm, stop 0.2 ATR, target 2R | 149 | 0.70 | -32.5 | 37.1 | -11.7 | -20.8 | 12.0% | 0.64 |
| fade, touch, stop 0.2 ATR, target 1R | 307 | 0.70 | -54.5 | 59.7 | -19.8 | -34.6 | 4.0% | 0.61 |
| fade, touch, stop 0.2 ATR, target 2R | 307 | 0.68 | -70.1 | 76.3 | -21.5 | -48.7 | 2.0% | 0.62 |
| fade, confirm, stop 0.2 ATR, target 1R | 149 | 0.65 | -31.4 | 34.9 | -13.0 | -18.4 | 4.0% | 0.56 |
| fade, touch, stop 0.1 ATR, target 1R | 307 | 0.61 | -76.6 | 81.6 | -37.8 | -38.8 | 3.0% | 0.48 |
| fade, confirm, stop 0.1 ATR, target 1R | 149 | 0.59 | -39.2 | 41.9 | -9.9 | -29.3 | 8.0% | 0.46 |

## Traps checked
- Look-ahead: overnight high/low use bars up to 9:29 only; ATR from previous sessions; confirm entries at the next bar's open.
- Fills: resting orders fill at the level or the bar open; stop orders pay slippage; stop wins ties; stop only on the entry bar.
- 2026: raw bars from 2026 (NY time) are cut before the overnight levels are built.
- Costs: 0.60 spread + 0.10 slippage; 2024's real spread was ~1.66, so 2024 is if anything flattered.
- Tries: 24 here; 120 logged settings in total.

## Decision
Logged as failed. No extra variations. Next: review why five US500 intraday ideas failed.
