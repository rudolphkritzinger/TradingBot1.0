# BTC trend breakout bot (H4, v1b), demo only

**In plain English:** this bot waits for Bitcoin to break out of its range over the last few days, in the
same direction as the longer trend. It rides the move with a safety net that only ever moves up behind the
price. Most trades are small losses and a few are big wins, like a fisherman who loses lots of bait to land
the occasional big fish. It is the first idea that passed the 2026 hold-out check. It still has to prove itself
on the demo account first.

> **DEMO ONLY.** The bot checks the account type at start and refuses to run on a live account.
> Settings are **frozen** from the v1b backtest. Changing them makes it a new test (back to step 6).

## The rules (same as `backtests/niche_ideas_v1.py`, setting n20_k4_sma200)

| Part | Rule |
|---|---|
| Bars | 4-hour (H4), opening at 00/04/08/12/16/20 UTC (Exness server time is UTC) |
| Direction | Longs only if the last completed close is above the 200-bar average; shorts only if below |
| Entry | Buy when the price passes the highest high of the previous 20 bars; sell when it passes the lowest low |
| No entry | In the 20:00 UTC bar (rollover); in the bar where the last trade closed; while a trade is open |
| First stop | 2 x ATR from the fill (ATR = average 4-hour range over the previous 20 bars) |
| Trailing stop | After each 4-hour bar closes: best price since entry minus 4 x ATR. It only ever tightens |
| Exit | Only the stop. No target, no time limit, held over weekends |
| Risk | 0.25% of the account on the first stop, plus every guard rule from step 1. Bigger sizes: [risk profiles](btc-risk-profiles.md) |

**What to expect (backtest, 2018 to 2025):** about 50 to 60 trades a year, about 1 in 3 wins, average win about
+2.6R, average loss about -0.9R. **Long losing streaks are normal:** 4 or more losses in a row happened 27 times in 8 years, and the longest
ran to 10. Each time the 4th loss lands, the guard pauses new trades for the rest of that day. It lost money in 2022.
The 2026 hold-out made +8.2R on 62 trades (profit factor 1.21).

## Does the MT5 bot match the backtest?

`backtests/btc_trend_mql5_check.py` replays the MQL5 rules minute by minute. With the backtest's shortcut copied,
it takes the same **427 of 427** trades. The details are in `results/2026-12-15_BTC_TrendH4_mql5_check.md`.
Live, it skips about 5% of the backtest's trades, which were fake early stop-outs in the backtest. Once the
bot has run on demo, the same script can check its real trades log:

```
python backtests/btc_trend_mql5_check.py --data <folder with the BTC M1 csv> --mt5-log BTCUSDm_2612100_trades.csv
```

## Set it up (DEMO account only)

1. In MT5, log in to the **Exness demo** account.
2. Copy the repo's `mql5/` folders into MT5's `MQL5` folder (File > Open Data Folder):
   `Experts/TradingBot`, `Include/TradingBot`, `Scripts/TradingBot`. Overwrite the old copies. The shared
   core changed in this version.
3. In MetaEditor (F4), open `Experts/TradingBot/BTC_TrendH4.mq5` and press **F7**. Recompile
   `US500_Skeleton.mq5` and `TB_SelfTest.mq5` as well. You want `0 errors` on all three. **Send me any errors.**
4. Run **TB_SelfTest** on any chart. It should end with `0 failed`.
5. Check the demo balance. At 0.25% risk, the smallest BTC trade (0.01 BTC) needs about **$8,000** of equity
   at today's volatility. Over the last 90 days that ranged from $4,000 to $23,000 (the stop is 2 x ATR; ATR was
   $500 to $2,900 with BTC near $45,500). With too little, the bot logs `sizing: smallest lot ... would risk more
   than allowed` and skips the trade. It never rounds the size up.
6. Check the demo leverage is **1:100** (Exness Personal Area).
7. Open a **BTCUSDm** chart (H4 is easiest to watch). Drag **BTC_TrendH4** onto it. Tick *Allow Algo Trading*.
   On the Inputs tab click **Load** and pick `config/profiles/BTC_trend.set`. Click OK, and make sure
   the **Algo Trading** button is on.
8. The Experts tab should show `START INFO TradingBot 0.2.1 on BTCUSDm [BTC] (DEMO account)`. Then, at each new
   4-hour bar, it shows a line with the 20-bar high and low, ATR, average, and which side is allowed.
9. Leave MT5 running all week. BTC trades 24/7, so the bot needs the PC (or a VPS) on to manage its trailing stop.
   If MT5 is off, the stop already placed with the broker still protects the trade, but it isn't tightened.

**Logs:** `MQL5/Files/TradingBot/BTCUSDm_2612100_events.csv` and `..._trades.csv`.

**Running both bots:** the US500 bot and the BTC bot can run in the same MT5 at the same time. The guard counts
BTC and US500 as one trade, so only one of them can hold a position at a time.

## Decided (Rudolph, 20 Dec 2026): hold BTC trades through the daily rollover

The confirmed rule says "no trades open from 30 min before to 30 min after the rollover". This strategy holds
trades for days, and the backtest kept them open through rollover, with the swap counted as a cost.
`BTC_trend.set` therefore uses `InpRolloverFlatten=false`, which means no **new** trades in that window but open
trades stay. Setting it to `true` closes every BTC trade each evening, and then it is no longer the strategy that
was tested.

## Known gaps

- **Not compiled here** (no MetaEditor in the cloud). The first F7 may show small errors.
- The news filter doesn't work in the MT5 Strategy Tester (live calendar only).
- The bot doesn't know the exact Exness weekend maintenance windows. Orders sent then are rejected, and it
  tries again while the breakout still holds within that 4-hour bar.

## If this ran 10-100x bigger

- **Swap first:** longs pay about 10.47 USD per BTC per night, and three times that on Friday. At 100x size,
  long holds of several weeks become a real cost line. Watch the swap column in the trades log.
- **Slippage on breakouts:** everyone's stop orders sit at the same 20-bar highs. Bigger orders fill worse
  exactly when the bot buys.
- **One terminal:** the guard's shared limits only work while all bots run in the same MT5 terminal.
