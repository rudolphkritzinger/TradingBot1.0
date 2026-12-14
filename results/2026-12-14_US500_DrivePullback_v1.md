# US500 opening drive pullback v1: FAIL, 0 of 24 settings pass

Run 2026-12-14 on Dec 2023 to Dec 2025 only (507 full sessions). 2026 was not loaded.
Second test under the fixed pass bar. Plan: results/plans/2026-12-14_US500_DrivePullback_v1_plan.md (committed before the run).
Full data: results/runs/2026-12-14_US500_DrivePullback_v1.json. Script: backtests/us500_drive_pullback_backtest.py.

## Headline
- 0 of 24 passed. 23 of 24 lost money after costs. Best profit factor 1.00 (104 trades, +0.2R).
- 15 of 24 settings did worse than the median random entry; deeper pullbacks (0.62) were worst, beating only 8-44% of random runs.
  Pullbacks after a strong drive on the US500 CFD tended to keep going rather than resume the drive.
- No setting reached 150 trades with the 0.20 ATR drive (fills 86-130), so those could not pass anyway.
- Consistent with the last-half-hour test: the 9:30-10:00 move carried no useful direction for later in the day in 2024-25.

## Table (sorted by PF)
| Setting | Trades | PF | Total R | Worst DD (R) | 2024 R | 2025 R | Beats random | PF 2x costs |
|---|---|---|---|---|---|---|---|---|
| drive 0.2 ATR, pullback 0.5, stop 0.15 ATR, no target, out 15:59 | 104 | 1.00 | +0.2 | 18.8 | +6.7 | -6.4 | 46.0% | 0.91 |
| drive 0.2 ATR, pullback 0.5, stop 0.15 ATR, target drive extreme, out 12:00 | 104 | 0.94 | -3.5 | 10.1 | +2.7 | -6.1 | 72.5% | 0.82 |
| drive 0.2 ATR, pullback 0.5, stop at 9:30 open, no target, out 15:59 | 104 | 0.93 | -5.1 | 20.5 | -1.3 | -3.8 | 36.0% | 0.85 |
| drive 0.2 ATR, pullback 0.33, stop 0.15 ATR, target drive extreme, out 12:00 | 130 | 0.93 | -4.4 | 15.3 | +3.2 | -7.6 | 76.5% | 0.79 |
| drive 0.1 ATR, pullback 0.5, stop 0.15 ATR, no target, out 15:59 | 219 | 0.90 | -17.4 | 42.0 | -16.8 | -0.6 | 37.0% | 0.81 |
| drive 0.2 ATR, pullback 0.33, stop at 9:30 open, no target, out 15:59 | 130 | 0.86 | -11.7 | 20.4 | -7.1 | -4.7 | 28.5% | 0.79 |
| drive 0.2 ATR, pullback 0.62, stop at 9:30 open, no target, out 15:59 | 86 | 0.85 | -11.3 | 23.7 | -5.7 | -5.6 | 27.5% | 0.77 |
| drive 0.2 ATR, pullback 0.5, stop at 9:30 open, target drive extreme, out 12:00 | 104 | 0.84 | -8.3 | 10.9 | -2.6 | -5.6 | 51.5% | 0.74 |
| drive 0.2 ATR, pullback 0.62, stop 0.15 ATR, no target, out 15:59 | 86 | 0.84 | -11.9 | 21.0 | -9.0 | -2.9 | 26.0% | 0.75 |
| drive 0.2 ATR, pullback 0.33, stop at 9:30 open, target drive extreme, out 12:00 | 130 | 0.83 | -8.0 | 11.6 | -1.3 | -6.6 | 44.5% | 0.71 |
| drive 0.2 ATR, pullback 0.62, stop at 9:30 open, target drive extreme, out 12:00 | 86 | 0.81 | -10.3 | 16.1 | -4.9 | -5.4 | 44.0% | 0.71 |
| drive 0.1 ATR, pullback 0.33, stop at 9:30 open, no target, out 15:59 | 253 | 0.81 | -36.7 | 53.8 | -43.5 | +6.8 | 25.5% | 0.73 |
| drive 0.1 ATR, pullback 0.5, stop 0.15 ATR, target drive extreme, out 12:00 | 219 | 0.81 | -23.7 | 24.5 | -17.9 | -5.9 | 39.5% | 0.69 |
| drive 0.1 ATR, pullback 0.5, stop at 9:30 open, no target, out 15:59 | 219 | 0.80 | -35.8 | 55.9 | -41.2 | +5.4 | 19.5% | 0.72 |
| drive 0.1 ATR, pullback 0.33, stop 0.15 ATR, target drive extreme, out 12:00 | 253 | 0.79 | -26.4 | 28.4 | -14.0 | -12.4 | 46.5% | 0.65 |
| drive 0.1 ATR, pullback 0.62, stop at 9:30 open, no target, out 15:59 | 194 | 0.76 | -43.2 | 60.9 | -30.0 | -13.2 | 11.0% | 0.67 |
| drive 0.1 ATR, pullback 0.33, stop 0.15 ATR, no target, out 15:59 | 253 | 0.75 | -53.5 | 67.7 | -37.5 | -16.0 | 16.5% | 0.67 |
| drive 0.2 ATR, pullback 0.62, stop 0.15 ATR, target drive extreme, out 12:00 | 86 | 0.74 | -14.6 | 20.3 | -9.9 | -4.7 | 27.0% | 0.65 |
| drive 0.1 ATR, pullback 0.33, stop at 9:30 open, target drive extreme, out 12:00 | 253 | 0.74 | -27.6 | 32.1 | -23.9 | -3.7 | 36.0% | 0.60 |
| drive 0.2 ATR, pullback 0.33, stop 0.15 ATR, no target, out 15:59 | 130 | 0.73 | -29.8 | 40.9 | -8.5 | -21.2 | 19.5% | 0.66 |
| drive 0.1 ATR, pullback 0.62, stop 0.15 ATR, no target, out 15:59 | 194 | 0.73 | -44.8 | 53.0 | -32.5 | -12.3 | 8.5% | 0.65 |
| drive 0.1 ATR, pullback 0.5, stop at 9:30 open, target drive extreme, out 12:00 | 219 | 0.72 | -35.6 | 36.5 | -33.8 | -1.9 | 21.0% | 0.60 |
| drive 0.1 ATR, pullback 0.62, stop at 9:30 open, target drive extreme, out 12:00 | 194 | 0.70 | -39.4 | 40.7 | -30.2 | -9.2 | 14.0% | 0.59 |
| drive 0.1 ATR, pullback 0.62, stop 0.15 ATR, target drive extreme, out 12:00 | 194 | 0.68 | -37.8 | 40.3 | -28.2 | -9.6 | 8.0% | 0.59 |

## Traps checked
- Look-ahead: drive, extreme and pullback level are fixed at 10:00 from bars already closed; ATR from previous sessions only.
- Fills: limit entries fill at the level or a better open; only the stop is checked on the fill bar; stop wins ties.
- Costs: 0.60 spread per trade + 0.10 slippage on stop and time exits; 2024's real spread was ~1.66, so 2024 is if anything flattered.
- News: 10:00 data releases are not filtered (no calendar); flagged in the plan. Irrelevant now since nothing passed.
- Tries: 24 here; 96 logged settings in total.
- Hold-out: 2026 not used.

## Decision
Logged as failed. No extra variations. Do not flip it into a "fade the drive" test on the same data: that would be choosing a rule after seeing the result.
