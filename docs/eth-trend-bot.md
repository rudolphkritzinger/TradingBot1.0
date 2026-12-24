# ETH trend breakout bot (H4), demo only

**In plain English:** the Bitcoin bot's twin, trading Ethereum. Same rules, same safety brakes, but its own practice account, so
neither can trip the other's brakes. We run it to collect fresh evidence faster, not because ETH is proven.

> **DEMO ONLY.** It refuses to start on a live account, and on the Bitcoin bot's demo account (492047911).
> The settings are frozen. Changing one makes it a new test.

## What is the same, and what is not

The rules are in [btc-trend-bot.md](btc-trend-bot.md). The ETH bot runs the same strategy code (`ETH_TrendH4.mqh` only changes the names in the
log). These settings differ from `BTC_trend.set`:

| Setting | Bitcoin | ETH | Why |
|---|---|---|---|
| Bot ID (`InpMagic`) | 2612100 | 2612200 | So trades can't be mixed up |
| `InpBitcoinBotAccount` | - | 492047911 | The account it refuses to run on |
| Counts as one trade | BTC, US500 | BTC, US500, ETH | ETH and Bitcoin move together |
| Max slippage | 2,000 points ($20) | 100 points ($1) | About 0.05% of the price on both |
| Drill stop | $300 | $15 | Sized for ETH's price |

What to expect, the demo pass bar and what is still open: [demo preparation](../results/2026-12-24_ETH_TrendH4_demo_prep.md).

## Set it up

The Bitcoin bot keeps running in its own MT5 the whole time. **Don't log that MT5 into another account, copy files into it or recompile there.**

1. **New demo account:** in the Exness Personal Area, open a second MT5 demo (Standard), $25,000, leverage **1:100**.
2. **Second MT5:** install Exness MT5 again into a different folder, for example `C:\MT5-ETH`. Log that one in to the new account.
3. In the **new** MT5: File > Open Data Folder > `MQL5`. Check the folder is not the Bitcoin one: it has no `TradingBot` folder yet. Copy the repo's
   `mql5/` folders in (`Experts/TradingBot`, `Include/TradingBot`, `Scripts/TradingBot`).
4. In MetaEditor (F4 from the new MT5), compile `ETH_TrendH4.mq5` and `TB_SelfTest.mq5` with **F7**. You want `0 errors`.
5. Show **ETHUSDm** in Market Watch, right-click > Specification, and take a **screenshot**: contract size, smallest trade, digits, spread, swap.
6. Run **TB_SelfTest** on any chart. It should end with `47 passed, 0 failed`.
7. Drag **ETH_TrendH4** onto an ETHUSDm H4 chart. Tick *Allow Algo Trading*. Inputs > Load > `ETH_trend.set`.
8. **Brake drills first** (`InpStrategy` = drill), as for Bitcoin in [demo_start.md](../results/2026-12-22_BTC_TrendH4_demo_start.md): plumbing, news pause,
   daily cap, kill switch. Then delete `TB_KillSwitch` and `TB_PeakEquity` (F3), and attach again with the real settings.
9. The Experts tab should show `TradingBot 0.2.0 on ETHUSDm [ETH] (DEMO account)` and `strategy: ETH trend breakout H4`.

**Logs:** `MQL5/Files/TradingBot/ETHUSDm_2612200_events.csv` and `..._trades.csv` in the new MT5's data folder.

## Checking the demo trades

Export ETHUSDm 1-minute bars from MT5 and run:

```
python backtests/eth_trend_demo_prep.py --exness <ETHUSDm M1 csv> --mt5-log ETHUSDm_2612200_trades.csv
```

## Known gaps

- Not compiled yet: there is no MetaEditor in the cloud, so the first F7 may show small errors.
- The ETHUSDm contract size and smallest trade are not confirmed. The bot reads them from MT5, and skips a trade if the smallest size risks too much.
- `InpMaxSlippagePoints` assumes a point is 0.01. Check the digits in the screenshot from step 5.

## If this ran 10-100x bigger

Bitcoin and ETH often stop out together, and each account only sees its own losses. With real money both would need one shared daily cap.
