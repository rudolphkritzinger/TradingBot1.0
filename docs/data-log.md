# Data log

One line per data file you export. This lets anyone redo a test with the same data.

| Date exported | File name | Symbol | Timeframe | From | To | Source | Notes |
|---|---|---|---|---|---|---|---|
| 2026-12-23 | us500-minute/SPX500_Oanda_M1_2005-2015.csv.gz | SPX500 (Oanda CFD) | M1 | 2005-01 | 2015-12 | [FutureSharks/financial-data](https://github.com/FutureSharks/financial-data) (free; runs to May 2020) | Clock is UTC. Quiet minutes are missing. Gaps match SPY at 0.99 from 2009, 0.91 to 0.96 before ([check](../results/2026-12-23_US500_GapFade_v2.md)) |
| 2026-12-23 | us500-minute/SPY_Alpaca_M1_2016-2025_adjusted.csv.gz | SPY (US fund) | M1 | 2016-01 | 2025-12 | Alpaca, free plan | Clock is UTC. Adjusted for dividends. 4:00 to 20:00 New York only. Leave out half days: after-hours trading hides them |
| 2026-12-24 | not stored, download again (258 monthly files) | WTICOUSD (Oanda CFD) | M1 | 2004-10 | 2025-12, and Oct to 10 Dec 2026 | [bunqi, Hugging Face](https://huggingface.co/datasets/bunqi/OANDA_WTICOUSD_West-Texas-Oil) (free) | Clock is UTC. Matches FutureSharks exactly in three months compared. Thin before 2007 ([test](../results/2026-12-24_Pattern_round1.md)) |
| 2026-12-24 | not stored, download again (255 monthly files) | USDJPY (Oanda) | M1 | 2004-10 | 2025-12 | [bunqi, Hugging Face](https://huggingface.co/datasets/bunqi/OANDA_USDJPY_USDJPY) (free) | Clock is UTC. Minutes start in 2005 |
| 2026-12-24 | not stored, download again (monthly zips) | USDJPYm, and Pro, Raw, Zero samples (Exness) | ticks, bid and ask | 2022-01 | 2025-12, and Oct to Nov 2026 (spread only) | [Exness tick history](https://www.exness.com/tick-history/) (free) | Clock is UTC. Files at ticks.ex2archive.com ([spread check](../results/2026-12-24_Tokyo_real_costs.md)) |
| 2026-12-24 | not stored, download again (238 monthly files) | XAUUSD (Oanda) | M1 | 2006-03 | 2025-12 | [bunqi, Hugging Face](https://huggingface.co/datasets/bunqi/OANDA_XAUUSD_Gold) (free) | Clock is UTC. Its moves match the Exness export on 2017 to 2025 ([test](../results/2026-12-24_Gold_round1.md)) |
| 2026-12-25 | transfer-h4/h4_bars_209_markets.tar (project files) | 58 Oanda markets plus gold, 10 coins, 140 US stocks | 4-hour bars | 2003 on; stocks 2016 on | 2025-12 | [bunqi, Hugging Face](https://huggingface.co/bunqi), Binance archive, Alpaca | Clock is UTC. Stocks in New York hours only. AA, DD, DOW and UTX have broken prices around company splits ([test](../results/2026-12-25_Transfer_v1.md)) |
