# US500 ideas 1-4 with multi-day holds v1: FAIL, 0 of 32 settings pass

Run 2026-12-15 on Dec 2023 to Dec 2025 only. 2026 was not loaded.
Plan: results/plans/2026-12-15_US500_MultiDayHolds_v1_plan.md (committed before the run, 43eb58c).
Full data: results/runs/2026-12-15_US500_MultiDayHolds_v1.json. Script: backtests/us500_multiday_holds_backtest.py.

## Headline
- 0 of 32 passed. 22 of 32 lost money after spread, slippage and the swap ESTIMATE (0.02% of price per night).
- No setting beat 95% of random directions (best 92%). US500 buy and hold over the period: +43.7%.
- Original intraday stops are far too tight for multi-day holds: all 16 lost money except two gap fade settings.
- Only lead: gap fade with the 1.0 ATR stop got better with longer holds (PF 1.15 / 1.21 / 1.32 / 1.42 for 1/2/3/5 days),
  but on 101-175 trades, 2025 flat or negative in two of four, beat only 88-92% of random, and the 3-day and 2-day versions made less
  than the same trades taken always long. With 152 tries logged, this is the kind of result luck produces.
- Opening drive pullback and first-30-min signals lost at every hold length.

## Table (sorted by PF)
| Setting | Trades | PF | PF before costs | Total R | Always-long R | Worst DD (R) | 2024 R | 2025 R | Beats random |
|---|---|---|---|---|---|---|---|---|---|
| Gap fade, hold 5 days, 1.0 ATR stop | 101 | 1.42 | 1.61 | +22.2 | +21.6 | 9.9 | +16.5 | +5.8 | 90.0% |
| Gap fade, hold 3 days, 1.0 ATR stop | 125 | 1.32 | 1.47 | +18.5 | +20.1 | 12.0 | +17.9 | +0.6 | 91.0% |
| Gap fade, hold 2 days, 1.0 ATR stop | 144 | 1.21 | 1.33 | +13.5 | +19.0 | 15.5 | +14.2 | -0.7 | 88.0% |
| Gap fade, hold 1 day, 1.0 ATR stop | 175 | 1.15 | 1.25 | +9.0 | +0.6 | 12.8 | -1.6 | +10.7 | 92.0% |
| Opening range breakout, hold 5 days, 1.0 ATR stop | 106 | 1.11 | 1.29 | +7.0 | +14.4 | 12.9 | +12.2 | -5.1 | 83.0% |
| Gap fade, hold 2 days, original stop | 144 | 1.10 | 1.53 | +16.8 | -35.8 | 51.5 | +9.5 | +7.3 | 74.5% |
| Opening range breakout, hold 3 days, 1.0 ATR stop | 156 | 1.06 | 1.20 | +4.2 | +9.2 | 13.0 | +7.6 | -3.4 | 72.5% |
| First 30 min predicts last 30, hold 2 days, 1.0 ATR stop | 182 | 1.06 | 1.19 | +4.2 | +7.8 | 12.8 | -0.7 | +5.0 | 78.0% |
| Gap fade, hold 5 days, original stop | 101 | 1.05 | 1.74 | +6.4 | -49.7 | 41.5 | +2.0 | +4.5 | 83.0% |
| Opening range breakout, hold 2 days, 1.0 ATR stop | 188 | 1.01 | 1.11 | +0.8 | +12.1 | 10.8 | +3.6 | -2.7 | 53.5% |
| Opening drive pullback, hold 5 days, 1.0 ATR stop | 96 | 0.96 | 1.09 | -2.4 | +8.7 | 14.8 | -10.5 | +8.1 | 60.5% |
| First 30 min predicts last 30, hold 2 days, original stop | 182 | 0.94 | 1.21 | -11.1 | -25.2 | 45.9 | -26.5 | +15.3 | 60.5% |
| Gap fade, hold 1 day, original stop | 175 | 0.92 | 1.18 | -13.9 | -70.0 | 43.9 | -13.6 | -0.3 | 82.5% |
| Opening range breakout, hold 2 days, original stop | 188 | 0.88 | 1.09 | -21.9 | -65.0 | 50.2 | -22.5 | +0.7 | 80.5% |
| First 30 min predicts last 30, hold 3 days, 1.0 ATR stop | 103 | 0.88 | 1.01 | -7.0 | +7.2 | 14.0 | -8.6 | +1.7 | 43.0% |
| First 30 min predicts last 30, hold 5 days, 1.0 ATR stop | 103 | 0.86 | 1.02 | -8.0 | +11.8 | 12.5 | -7.0 | -1.0 | 46.5% |
| Opening range breakout, hold 3 days, original stop | 156 | 0.86 | 1.13 | -21.8 | -66.8 | 36.6 | -6.3 | -15.5 | 81.5% |
| Opening drive pullback, hold 3 days, 1.0 ATR stop | 109 | 0.85 | 0.96 | -8.4 | +5.3 | 15.9 | -12.9 | +4.5 | 36.0% |
| Gap fade, hold 3 days, original stop | 125 | 0.83 | 1.26 | -25.3 | -57.0 | 40.2 | -19.8 | -5.5 | 75.5% |
| Opening range breakout, hold 5 days, original stop | 106 | 0.81 | 1.19 | -24.5 | -65.5 | 43.2 | +1.1 | -25.6 | 84.5% |
| Opening drive pullback, hold 1 day, 1.0 ATR stop | 165 | 0.76 | 0.83 | -15.8 | +9.2 | 22.6 | -18.8 | +3.0 | 9.0% |
| First 30 min predicts last 30, hold 1 day, 1.0 ATR stop | 193 | 0.75 | 0.83 | -17.2 | +1.3 | 18.2 | -8.2 | -9.0 | 19.5% |
| Opening drive pullback, hold 2 days, original stop | 132 | 0.74 | 1.02 | -39.2 | -9.8 | 64.2 | -45.9 | +6.8 | 21.0% |
| First 30 min predicts last 30, hold 5 days, original stop | 103 | 0.73 | 1.12 | -34.6 | -20.2 | 55.6 | -47.3 | +12.7 | 60.0% |
| First 30 min predicts last 30, hold 3 days, original stop | 103 | 0.73 | 1.04 | -33.3 | -18.1 | 59.1 | -51.3 | +17.9 | 42.0% |
| Opening drive pullback, hold 1 day, original stop | 165 | 0.71 | 0.90 | -50.0 | +9.8 | 63.6 | -45.7 | -4.3 | 5.0% |
| Opening drive pullback, hold 2 days, 1.0 ATR stop | 132 | 0.70 | 0.78 | -18.8 | +1.2 | 22.3 | -19.2 | +0.4 | 7.0% |
| Opening range breakout, hold 1 day, original stop | 247 | 0.69 | 0.82 | -65.7 | -96.0 | 71.3 | -41.9 | -23.8 | 36.5% |
| Opening drive pullback, hold 3 days, original stop | 109 | 0.68 | 1.02 | -44.1 | -15.0 | 64.6 | -59.9 | +15.8 | 33.5% |
| Opening range breakout, hold 1 day, 1.0 ATR stop | 247 | 0.68 | 0.74 | -30.3 | -5.5 | 33.8 | -22.5 | -7.8 | 8.5% |
| Opening drive pullback, hold 5 days, original stop | 96 | 0.65 | 1.04 | -46.6 | +3.4 | 68.9 | -64.2 | +17.6 | 34.0% |
| First 30 min predicts last 30, hold 1 day, original stop | 193 | 0.58 | 0.72 | -75.8 | -52.3 | 77.7 | -58.5 | -17.3 | 33.0% |

## Traps checked
- Drift: every setting compared with the same trades taken always long, and with random directions.
- Stops: walked through every overnight 1-minute bar, not just session bars.
- Weekend and holidays: forced exit by Friday 19:00 UTC and before holidays/half days; no triple swap possible.
- Swap: ESTIMATE until Rudolph reads Swap long / Swap short for US500m in MT5. Double costs and swap reported per setting in the JSON (pf_cost_2x).
- Entries fixed at each idea's middle setting by rule, not picked from the failed results.
- Tries: 32 here; 152 logged in total. 2026 not used.

## Decision
Logged as failed. No extra variations. The gap fade multi-day lead can only be checked honestly on data it has never seen.
