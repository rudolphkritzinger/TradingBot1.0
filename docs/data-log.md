# Data log

One line per data file you export. This lets anyone redo a test with the same data.

| Date exported | File name | Symbol | Timeframe | From | To | Source | Notes |
|---|---|---|---|---|---|---|---|
| 2026-12-23 | us500-minute/SPX500_Oanda_M1_2005-2015.csv.gz | SPX500 (Oanda CFD) | M1 | 2005-01 | 2015-12 | [FutureSharks/financial-data](https://github.com/FutureSharks/financial-data) (free; runs to May 2020) | Clock is UTC. Quiet minutes are missing. Gaps match SPY at 0.99 from 2009, 0.91 to 0.96 before ([check](../results/2026-12-23_US500_GapFade_v2.md)) |
| 2026-12-23 | us500-minute/SPY_Alpaca_M1_2016-2025_adjusted.csv.gz | SPY (US fund) | M1 | 2016-01 | 2025-12 | Alpaca, free plan | Clock is UTC. Adjusted for dividends. 4:00 to 20:00 New York only. Leave out half days: after-hours trading hides them |
