# mql5/

The MetaTrader 5 bot code (roadmap step 8).

**Now (all DEMO ONLY, all refuse live accounts):**
- `Experts/TradingBot/BTC_TrendH4.mq5`: BTC 4-hour trend breakout (v1b, passed the 2026 hold-out).
  See [`docs/btc-trend-bot.md`](../docs/btc-trend-bot.md).
- `Experts/TradingBot/ETH_TrendH4.mq5`: the same rules on Ethereum, on its own demo account in its own MT5.
  See [`docs/eth-trend-bot.md`](../docs/eth-trend-bot.md).
- `Experts/TradingBot/TeamC_H4.mq5`: both of these on one demo account, with one shared set of brakes.
  See [`docs/team-c-bot.md`](../docs/team-c-bot.md).
- `Experts/TradingBot/US500_Skeleton.mq5`: walking skeleton with a placeholder strategy that has **no tested
  edge**. See [`docs/skeleton-bot.md`](../docs/skeleton-bot.md).

All use the same core: `Include/TradingBot/Core/BotEngine.mqh` runs the loop (demo lock, brakes,
trailing stop, guard, orders, logs). Each `.mq5` only sets its inputs and picks its strategy.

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
