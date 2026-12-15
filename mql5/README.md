# mql5/

The MetaTrader 5 bot code (roadmap step 8).

**Now:** `Experts/TradingBot/US500_Skeleton.mq5`, a DEMO-ONLY walking-skeleton bot with the full
risk guard and a placeholder strategy that has **no tested edge**. Setup, brake tests and known
gaps: [`docs/skeleton-bot.md`](../docs/skeleton-bot.md).

```
mql5/
  Experts/TradingBot/        the bot files you attach to a chart (one .mq5 per market)
  Scripts/TradingBot/        TB_SelfTest.mq5: checks the maths, never trades
  Include/TradingBot/
    Core/                    shared by every market: risk sizing, hard stops, daily/weekly
                             caps, kill switch, order sending, logging
    Guard/                   portfolio guard: limits across all markets together
                             (1% daily cap total, max 2 open trades, BTC+US500 count as one)
    Strategies/              one file per strategy, e.g. US500_ORB_Placeholder.mqh. Only decides
                             WHEN to buy or sell. Never sizes trades or skips the Core checks.
```

Rule: a strategy can only ask the Core to open a trade. The Core and Guard can always say no.

## Copying into MT5

The folders here mirror MT5's own `MQL5` folder, so copy them across like for like:

1. In MT5: **File > Open Data Folder**, then open `MQL5`.
2. Copy `mql5/Experts/TradingBot` into `MQL5/Experts/`.
3. Copy `mql5/Include/TradingBot` into `MQL5/Include/`, and `mql5/Scripts/TradingBot` into `MQL5/Scripts/`.
4. In MetaEditor, open the `.mq5` file and press **F7** (Compile).
5. Settings files from `config/profiles/` go into `MQL5/Profiles/Tester/` for the Strategy
   Tester, or load them from the bot's **Inputs** tab with **Load**.

Edit the copies in this repo, not the ones inside MT5, then copy again. That way git
always has the latest version.
