# US500 first 30 min predicts last 30 min v1: FAIL, 0 of 24 settings pass

Run 2026-12-14 on Dec 2023 to Dec 2025 only (507 full sessions). 2026 was not loaded.
First test under the fixed pass bar. Plan: results/plans/2026-12-14_US500_LastHalfHour_v1_plan.md (committed before the run).
Full data: results/runs/2026-12-14_US500_LastHalfHour_v1.json. Script: backtests/us500_last_half_hour_backtest.py.

## Headline
- 0 of 24 passed. 20 of 24 lost money after costs. Best profit factor 1.08, on only 64 trades.
- Before any costs, the signal picked the direction of the 15:30-15:59 move on 51.2% (prev close to 10:00),
  50.9% (9:30 open to 10:00) and 52.5% (15:00-15:30) of days. That is a coin flip.
  Average gain in the signal's direction: -0.12 / -0.01 / +0.12 points, against 0.80 points of costs per trade.
- No setting beat 95% of random-direction runs; the best beat 81.5%.
- The published effect (1993-2013 SPY) does not show up on the Exness US500 CFD in 2024-25.

## Table (sorted by PF)
| Setting | Trades | PF | Total R | Worst DD (R) | 2024 R | 2025 R | Beats random | PF 2x costs |
|---|---|---|---|---|---|---|---|---|
| prev close to 10:00 + 15:00-15:30 agree, big moves only, stop 0.1 ATR | 64 | 1.08 | +3.5 | 11.6 | -2.0 | +5.5 | 80.0% | 0.84 |
| prev close to 10:00 + 15:00-15:30 agree, big moves only, stop 0.2 ATR | 64 | 1.03 | +0.7 | 7.5 | +0.8 | -0.1 | 67.0% | 0.87 |
| prev close to 10:00 + 15:00-15:30 agree, any move, stop 0.3 ATR | 248 | 1.03 | +1.7 | 8.9 | +2.7 | -1.0 | 67.5% | 0.85 |
| prev close to 10:00 + 15:00-15:30 agree, big moves only, stop 0.3 ATR | 64 | 1.00 | +0.1 | 4.6 | +0.6 | -0.5 | 56.0% | 0.85 |
| prev close to 10:00 + 15:00-15:30 agree, any move, stop 0.1 ATR | 248 | 0.97 | -4.8 | 33.0 | +5.8 | -10.6 | 57.5% | 0.76 |
| prev close to 10:00, big moves only, stop 0.1 ATR | 222 | 0.95 | -6.6 | 40.5 | -15.9 | +9.2 | 81.5% | 0.75 |
| prev close to 10:00, big moves only, stop 0.2 ATR | 222 | 0.95 | -4.4 | 19.0 | -3.4 | -0.9 | 81.5% | 0.78 |
| prev close to 10:00 + 15:00-15:30 agree, any move, stop 0.2 ATR | 248 | 0.92 | -7.1 | 23.8 | -1.9 | -5.2 | 54.0% | 0.76 |
| prev close to 10:00, any move, stop 0.3 ATR | 467 | 0.92 | -9.5 | 16.9 | -0.0 | -9.5 | 58.0% | 0.76 |
| 15:00-15:30 only, any move, stop 0.3 ATR | 486 | 0.92 | -10.8 | 18.2 | -5.3 | -5.5 | 59.0% | 0.75 |
| 15:00-15:30 only, big moves only, stop 0.3 ATR | 237 | 0.91 | -6.6 | 16.5 | +0.7 | -7.3 | 45.0% | 0.78 |
| prev close to 10:00, any move, stop 0.2 ATR | 467 | 0.90 | -16.6 | 29.4 | -3.7 | -12.9 | 61.0% | 0.74 |
| 15:00-15:30 only, any move, stop 0.1 ATR | 486 | 0.88 | -36.1 | 49.5 | -10.3 | -25.7 | 61.0% | 0.70 |
| prev close to 10:00, any move, stop 0.1 ATR | 467 | 0.88 | -36.8 | 66.3 | -2.8 | -34.0 | 59.0% | 0.69 |
| prev close to 10:00, big moves only, stop 0.3 ATR | 222 | 0.87 | -7.9 | 16.6 | -5.5 | -2.4 | 49.5% | 0.72 |
| 9:30 open to 10:00, any move, stop 0.1 ATR | 487 | 0.85 | -47.9 | 47.9 | -21.0 | -27.0 | 46.0% | 0.66 |
| 9:30 open to 10:00, any move, stop 0.3 ATR | 487 | 0.83 | -21.9 | 22.2 | -13.9 | -8.1 | 36.0% | 0.68 |
| 15:00-15:30 only, any move, stop 0.2 ATR | 486 | 0.82 | -33.7 | 43.0 | -18.5 | -15.2 | 41.5% | 0.67 |
| 9:30 open to 10:00, any move, stop 0.2 ATR | 487 | 0.81 | -36.0 | 36.4 | -17.7 | -18.3 | 33.5% | 0.66 |
| 9:30 open to 10:00, big moves only, stop 0.1 ATR | 236 | 0.79 | -33.5 | 36.4 | -23.9 | -9.6 | 29.5% | 0.63 |
| 9:30 open to 10:00, big moves only, stop 0.2 ATR | 236 | 0.77 | -22.7 | 24.4 | -18.6 | -4.1 | 24.0% | 0.64 |
| 9:30 open to 10:00, big moves only, stop 0.3 ATR | 236 | 0.77 | -16.4 | 17.1 | -13.3 | -3.0 | 15.0% | 0.64 |
| 15:00-15:30 only, big moves only, stop 0.1 ATR | 237 | 0.76 | -43.5 | 61.5 | -8.6 | -35.0 | 24.0% | 0.61 |
| 15:00-15:30 only, big moves only, stop 0.2 ATR | 237 | 0.74 | -30.2 | 39.1 | -12.3 | -17.9 | 19.5% | 0.62 |

## Traps checked
- Look-ahead: every signal is known by 15:30 (10:00 price, 15:00 and 15:30 closes, prev close, ATR and medians from past days only); entry at the 15:30 bar's open.
- Close timing: exit at the 15:58 bar close because Exness has no 15:59 bar on 60 of 507 days. Flat 61+ minutes before rollover in both daylight-saving states.
- Costs: 0.60 spread + 0.10 slippage per side; 2024's real broker spread was ~1.66, so 2024 is if anything flattered.
- Tries: 24 here; 72 logged settings in total (24 ORB + 24 gap fade + 24 here), plus slider tries on the stress tester page.
- Hold-out: 2026 not used.

## Decision
Logged as failed. No extra variations (flipping the direction or adding filters now would be fitting to noise).
