# Team C demo bot (Bitcoin + ETH, H4), demo only

**In plain English:** the Bitcoin rules and the ETH rules play as a team on one practice account. If the account has a bad day, one referee stops both.

> **DEMO ONLY.** It refuses to start on a live account, on the Bitcoin bot's demo account (492047911), and on any account where another
> TradingBot bot has traded. The strategy settings are frozen. Changing one makes it a new test.

## What it is for
It repeats the trades of the two bots that already have their own demos. So it tests **the shared brakes**, not a new edge. That is the setup real money would need.
Left out of team C: the funding fees (Exness has none) and index dips ([failed its test](../results/2026-12-26_TeamC_bot_checks.md)).

## The limits

| Limit | Value | Counts |
|---|---|---|
| Risk per trade | 0.25% | each trade |
| Daily loss cap | 1%, closes everything | whole account |
| Weekly loss cap | 3%, closes everything | whole account |
| Kill switch | 12% below the highest point, stays off until restarted by hand | whole account |
| Losing streak | 4 losses in a row: pause until tomorrow | each coin |
| New trades a day | 3 | each coin |
| Open trades | 1 per coin, 2 in total | |

**One difference from the step 1 rules:** there, Bitcoin and ETH count as one trade. Here both may be open, because allowing only one cuts the simulated growth from 10.5% to 6.5% a year
([brakes test](../results/2026-12-26_TeamC_bot_checks.md)). Both together can lose at most about 0.5% if they stop out at the same time, plus slippage.

**Switches:** `InpRunBTC` and `InpRunETH` turn a coin on or off. Before switching a coin off, let its trade close: a coin that is off is no longer managed, only its last stop stays at the broker.

## Set it up
Only after the code is approved. About 45 minutes, on the same PC. Leave the other two MT5s alone.

1. **New demo account** in the Exness Personal Area: MT5, Standard, Demo, **$25,000**, leverage **1:100**, swap-free if offered.
2. **Third MT5:** run the installer, click **Settings** first, and change the folder to `C:\MT5-TEAMC`. Log in with the new account and check the number in the title bar.
3. File > **Open Data Folder** > `MQL5`. Copy in `Experts/TradingBot`, `Include/TradingBot` and `Scripts/TradingBot` from the repo's `mql5/` folder, and `config/profiles/TeamC.set` into `Presets`.
4. Press **F4**, open `Experts/TradingBot/TeamC_H4.mq5` and press **F7**. Then the same for `Scripts/TradingBot/TB_SelfTest.mq5`. You want **0 errors**.
5. Market Watch: show **BTCUSDm** and **ETHUSDm**. Drag **TB_SelfTest** onto a chart. It should end with `0 failed`.
6. Open **one BTCUSDm, H4** chart, turn on **Algo Trading**, and drag **TeamC_H4** onto it. **Load** `TeamC.set`. One chart is enough: it trades both coins. Never attach it twice.

### Brake drills
Change the input, click OK, and read the Experts tab. Avoid 23:30 to 00:30 SA time (22:30 to 23:30 in the US summer).

| # | Change | What you should see |
|---|---|---|
| 1 Leverage | `InpMode` = Plumbing drill, `InpMaxLeverage` = 50 | `GUARD BLOCK account leverage`, for both coins. No trade |
| 2 Plumbing | `InpMaxLeverage` = 100 | Two small buys, one per coin, each **with a stop-loss**. Both close after 10 minutes |
| 3 Shared daily cap | `InpDrillHoldMin` = 30. The drill buys once a day per coin, but a restart lets it buy again. When both are open: `InpDailyLossCapPct` = 0.01 | `daily loss cap hit`, **both** trades closed |
| 4 Shared kill switch | `InpDailyLossCapPct` = 1.0, wait for two new buys, then `InpKillSwitchDDPct` = 0.01 | `KILL SWITCH`, **both** trades closed |

### Start the real thing
Remove the bot from the chart. Press **F3** and delete `TB_KillSwitch` and `TB_PeakEquity`. Attach it again, **Load** `TeamC.set`, change nothing. The Experts tab should show two start blocks, one per coin, with
`risk 0.25%, day cap 1.0%, week cap 3.0%, kill 12.0%`.

**Logs:** `MQL5/Files/TradingBot/BTCUSDm_2612310_*.csv` and `ETHUSDm_2612320_*.csv`.

## Demo pass bar (written before the first trade)
This bot is judged on the machinery only. Its profits are the same bet as the other two demos, so they are **never counted as extra proof**.

**Passes after 8 weeks and at least 10 trades when all are true:**
1. No crash or unexplained stop. Brakes remembered after a restart.
2. It took the same trades as the Bitcoin and ETH bots (same 4-hour bar, same side). Every difference has a logged reason.
3. Every trade had a stop from the first second, and never risked above 0.25% plus rounding.
4. The four drills above worked on both coins.

**Stop and find out why** if any of these fails, or if the account falls more than 8.6% from its highest point. In the simulation, 95% of three-year runs stayed above that line ([numbers](../results/2026-12-26_TeamC_guard.json)).

## Known gaps
- Not compiled in MetaEditor yet. The code was run through a stand-in, which is not the same compiler, so the first F7 may show small errors.
- The ETHUSDm contract size and smallest trade are not confirmed. The bot reads them from MT5, and skips a trade if the smallest size risks too much.
- It can't stop you from later attaching the Bitcoin or ETH bot to its account. Don't.

## If this ran 10-100x bigger
Bitcoin and ETH often hit their stops in the same minutes. Fills get worse first, and then the daily cap is overshot.
