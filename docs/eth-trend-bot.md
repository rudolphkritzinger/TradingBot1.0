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

About an hour, on the PC that runs the Bitcoin bot. **Leave the Bitcoin bot's MT5 alone the whole time:** don't log it in to another account,
copy files into it or recompile there.

### Part 1: second account and second MT5

1. **New demo account.** Exness Personal Area > Open new account > MT5, Standard, **Demo**. Balance **$25,000**, leverage **1:100**. Pick
   swap-free if it's offered. Write down the account number, server and password.
2. **Second MT5.** Run the Exness MT5 installer. On the first screen click **Settings** and change the folder to `C:\MT5-ETH`. Without that, it
   installs over the Bitcoin bot's MT5.
3. Open `C:\MT5-ETH\terminal64.exe`. File > **Login to Trade Account** with the **new** account. Check the number in the title bar: it must **not** be 492047911.

### Part 2: the bot's files

4. In the **new** MT5: File > **Open Data Folder**, then open `MQL5`. If `Experts` already holds a `TradingBot` folder, stop: that's the Bitcoin bot's folder.
5. Copy in `Experts/TradingBot`, `Include/TradingBot` and `Scripts/TradingBot` from the repo's `mql5/` folder, and `config/profiles/ETH_trend.set` into `Presets`.
   (Claude can give you one zip with exactly these files, in the right folders.)
6. In the new MT5 press **F4** (MetaEditor). Open `Experts/TradingBot/ETH_TrendH4.mq5` and press **F7**. Do the same for
   `Scripts/TradingBot/TB_SelfTest.mq5`. You want **0 errors** on both. A warning about the version number is harmless.

### Part 3: checks before it trades

7. In Market Watch (Ctrl+M), right-click > Symbols, find **ETHUSDm** and show it. Right-click it > **Specification** and take a **screenshot**: contract
   size, digits, smallest trade, spread, swap. If *Digits* isn't 2, stop and tell Claude.
8. Navigator (Ctrl+N) > Scripts > TradingBot: right-click, Refresh, then drag **TB_SelfTest** onto a chart. The Experts tab should end with **`57 passed, 0 failed`**
   and say `account is DEMO` and `leverage 1:100`.

### Part 4: brake drills

Open an **ETHUSDm, H4** chart. Turn on the **Algo Trading** button. Drag **ETH_TrendH4** onto the chart. *Common* tab: tick **Allow Algo Trading**. *Inputs* tab: **Load** `ETH_trend.set`,
then make the first change below and click OK. For the next ones, click the chart, press **F7**, change the value and click OK. Avoid 23:30 to 00:30 SA time
(22:30 to 23:30 in the US summer), when the bot opens nothing.

| # | Change | What the Experts tab should show |
|---|---|---|
| 1 Leverage | `InpStrategy` = Plumbing drill, `InpMaxLeverage` = 50 | `GUARD BLOCK account leverage 1:100 is above 1:50`. No trade |
| 2 Plumbing | `InpMaxLeverage` = 100 | `ORDER DONE`, a small buy **with a stop-loss**. Let it close by itself after 10 minutes |
| 3 Daily cap | `InpDrillHoldMin` = 30 and wait for a new buy. Then `InpDailyLossCapPct` = 0.01 | `daily loss cap hit`, trade closed |
| 4 Kill switch | `InpDailyLossCapPct` = 1.0 and wait for a new buy. Then `InpKillSwitchDDPct` = 0.01 | `KILL SWITCH`, trade closed |

In 3 and 4 the trade closes once it is a few dollars down, often straight away because of the spread. If a buy doesn't come within two minutes, read the `GUARD BLOCK` line: it says why.
The news pause runs the same code as on the Bitcoin bot, where it was drilled on 22 December. If a news event comes by, note the `news pause` line.

### Part 5: start the real strategy

9. Right-click the chart > Expert Advisors > **Remove**.
10. Press **F3** (Global Variables) and delete **`TB_KillSwitch`** and **`TB_PeakEquity`**. Without this the bot stays off.
11. Drag **ETH_TrendH4** onto the chart again, tick **Allow Algo Trading**, **Load** `ETH_trend.set` and click OK **without changing anything**.
12. The Experts tab should show:
    - `TradingBot 0.2.3 on ETHUSDm [ETH] (DEMO account)`
    - `strategy: ETH trend breakout H4` (`tested edge: NO` is expected)
    - `risk 0.25%, day cap 1.0%, week cap 3.0%, kill 12.0%`
    - `drop from peak 0.00%`
13. Keep both MT5s open and the PC awake. The drills use up the 3 new trades a day, so the first real trade can come from 02:00 SA time the next day. Real trades are
    rare, about one a week.

**Send Claude:** the Specification screenshot and a screenshot of the Experts tab after the drills and after the start.

**Logs:** `MQL5/Files/TradingBot/ETHUSDm_2612200_events.csv` and `..._trades.csv` in the new MT5's data folder.

## Checking the demo trades

Export ETHUSDm 1-minute bars from MT5 and run:

```
python backtests/eth_trend_demo_prep.py --exness <ETHUSDm M1 csv> --mt5-log ETHUSDm_2612200_trades.csv
```

## Known gaps

- Not compiled yet: there is no MetaEditor in the cloud, so the first F7 may show small errors.
- The ETHUSDm contract size and smallest trade are not confirmed. The bot reads them from MT5, and skips a trade if the smallest size risks too much.
- `InpMaxSlippagePoints` assumes a point is 0.01. Check the digits in the screenshot from step 7.

## If this ran 10-100x bigger

Bitcoin and ETH often stop out together, and each account only sees its own losses. With real money both would need one shared daily cap.
