# US500 skeleton bot (roadmap step 8, first version)

**In plain English:** this is the bot's skeleton: the safety brakes, the order handling and
the diary, with a dummy strategy plugged in so we can watch everything work on the demo
account. Think of a new car on a test track with a crash-test dummy at the wheel. We're
checking the brakes, the seatbelts and the dashboard, not trying to win a race.

> **DEMO ONLY.** The bot checks the account type when it starts and refuses to run on a
> live account. The strategy inside (30-minute opening range breakout) **failed its
> backtest** and has **no tested edge**. Expect it to lose a little over time.

## What's in it

| Part | File | Job |
|---|---|---|
| Bot | `mql5/Experts/TradingBot/US500_Skeleton.mq5` | Inputs and strategy choice; the file you attach to a chart |
| Bot loop | `Include/TradingBot/Core/BotEngine.mqh` | Shared by every market: demo lock, brakes, trailing stop, guard, orders, logs |
| Time | `Include/TradingBot/Core/TimeUtils.mqh` | Works out New York time and US daylight saving itself (Exness server = UTC all year) |
| Sizing | `Core/RiskSizer.mqh` | Turns 0.25% risk into a lot size. Rounds down; refuses if even the smallest lot is too big |
| Orders | `Core/OrderManager.mqh` | Every order carries its stop-loss. If a stop is ever missing, it sets one or closes the trade |
| Spread | `Core/SpreadFilter.mqh` | "Normal" spread per hour from the last 20 days; skips if now is over 1.5x |
| News | `Core/NewsFilter.mqh` | MT5's economic calendar: no new trades 15 min either side of high-impact USD news |
| Diary | `Core/Logger.mqh` | Writes every guard decision and every trade to CSV files |
| Market facts | `Core/MarketProfile.mqh` | US500 symbol names, session times, news currency |
| Referee | `Guard/PortfolioGuard.mqh` | All the risk rules, counted across every market on the account |
| Strategy plug | `Strategies/StrategyBase.mqh` | What every strategy must provide. Strategies can only ask; the guard decides |
| Placeholder | `Strategies/US500_ORB_Placeholder.mqh` | 30-min box from 09:30 NY, trade the first break, stop at the other side, out at 12:00 NY |
| Drill | `Strategies/Drill.mqh` | Not a strategy: one small test trade a day, closed after 10 min, to test the pipes quickly |
| Self-test | `mql5/Scripts/TradingBot/TB_SelfTest.mq5` | Checks the maths (DST, sizing, caps). Never trades |
| Settings | `config/profiles/US500_risk.set` | The confirmed risk values, loadable in the bot's Inputs tab |

## The rules the guard enforces (from the project doc, step 1)

| Rule | What the bot does |
|---|---|
| 0.25% risk per trade | Lot size from the stop distance; refuses a trade that would risk more |
| Hard stop on every order | Stop is sent in the same order; missing stop = set it or close the trade |
| 1% daily loss cap (all markets) | Blocks a trade if loss so far + risk still open + this trade would pass 1%. Closes everything if 1% is actually hit |
| 3% weekly cap | Same, per week (Monday 00:00 UTC) |
| 12% kill switch | Equity 12% below its high point: closes everything, stays off until you reset it by hand |
| 4 losses in a row | No new trades for the rest of the day |
| 1 per market, 2 total, BTC+US500 count as one | Counts every open position on the account |
| 3 new trades a day per market | Counted from today's deal history |
| 3x exposure, 1:100 leverage | Refuses to trade if the account leverage is above 1:100 |
| Spread over 1.5x normal | Skips |
| Rollover ±30 min | Flat from 30 min before until 30 min after (21:00 UTC in US summer, 22:00 in winter). Input `InpRolloverFlatten` = true for US500 |
| Weekend | Flat by Friday 19:00 UTC (21:00 SA time) |
| News ±15 min | No new trades around high-impact USD events (all of them, not just CPI/jobs/Fed: stricter on purpose) |
| First 15 min after US open | No new trades 09:30 to 09:45 NY |

Loss caps are rebuilt from the account's deal history every time, so restarting MT5 does not
reset them. The kill switch and the streak pause are saved as MT5 global variables
(`TB_KillSwitch`, `TB_PeakEquity`, `TB_StreakPauseDay`), shared by every TradingBot bot in
the terminal.

## Set it up (DEMO account only)

1. In MT5 make sure you are logged into the **Exness demo** account (File > Login to Trade Account).
2. **File > Open Data Folder**, open `MQL5`.
3. Copy from this repo, like for like:
   - `mql5/Experts/TradingBot` into `MQL5/Experts/`
   - `mql5/Include/TradingBot` into `MQL5/Include/`
   - `mql5/Scripts/TradingBot` into `MQL5/Scripts/`
4. Open **MetaEditor** (F4 in MT5). Open `Scripts/TradingBot/TB_SelfTest.mq5`, press **F7**.
   Then open `Experts/TradingBot/US500_Skeleton.mq5`, press **F7**. Both should say
   `0 errors`. Warnings are OK. If there are errors, copy the Errors tab and send it to Claude.
5. Back in MT5, drag **TB_SelfTest** (Navigator > Scripts > TradingBot) onto any chart.
   The **Experts** tab (bottom panel, Toolbox) should end with `N passed, 0 failed`.
6. In the Exness Personal Area, set the demo account's leverage to **1:100**. The bot refuses
   to trade above that.
7. Open a **US500m, M1** chart. Drag **US500_Skeleton** onto it.
   - **Common** tab: tick *Allow Algo Trading*.
   - **Inputs** tab: click **Load**, pick `US500_risk.set` (copy it from `config/profiles/`
     to `MQL5/Profiles/Tester/` first, or browse to the repo folder).
   - Click OK. Turn on the **Algo Trading** button in the MT5 toolbar.
8. The **Experts** tab should show `START INFO TradingBot 0.2.2 on US500m [US500] (DEMO account)`
   and a guard status line. If you see `NOT A DEMO ACCOUNT`, it refused to run: good, that's the lock.
9. Leave MT5 running. The ORB placeholder can only trade between 10:00 and 11:30 New York
   (17:00 to 18:30 SA time in winter, 16:00 to 17:30 in summer).

**Logs** are in `MQL5/Files/TradingBot/` (File > Open Data Folder):
`US500m_2612500_events.csv` (every decision) and `US500m_2612500_trades.csv` (every deal,
with the money risked and the result in R).

## Test the brakes before trusting it (demo only)

The project doc says: test every kill switch trigger on demo before any strategy runs.
Use the **Drill** strategy (Inputs: `InpStrategy` = *Plumbing drill*) so you don't have to wait
for 10:00 New York. Each test: change one input, attach, watch the Experts tab, then put it back.

| Test | Change | What you should see |
|---|---|---|
| Drill trade | `InpStrategy` = drill, during US hours | `GUARD ALLOW`, `ORDER DONE ... stop ...`, a trade in the trades log, closed after 10 min |
| Hard stop | During the drill trade, look at the trade in MT5 | It has a stop-loss (red dashed line) |
| Daily cap | While the drill trade is open, change `InpDailyLossCapPct` to 0.01 | `GUARD FLAT daily loss cap hit` once it's slightly negative, trade closed |
| Kill switch | While a drill trade is open, change `InpKillSwitchDDPct` to 0.01 | `KILL SWITCH ...`, trade closed, no new trades even after you restore 12 |
| Kill reset | MT5: **Tools > Global Variables (F3)**, delete `TB_KillSwitch` **and** `TB_PeakEquity` | Next start logs a clean guard status |
| Spread filter | `InpMaxSpreadMult` = 0.1 | `GUARD BLOCK spread ... > 0.1x normal` |
| Leverage | `InpMaxLeverage` = 1 | `GUARD BLOCK account leverage ...` |
| Rollover | Attach between 21:30 and 22:30 UTC (winter) | `GUARD FLAT rollover window` |

Change a running bot's inputs with a double-click on its name in the chart's top-right
corner (or right-click the chart > Expert list). Its open trade stays and the bot picks it up again.
Put every value back (reload `US500_risk.set`) after the drill.

The demo lock is **not** on this list on purpose: testing it means attaching the bot to the
live account, which the project rules keep off-limits until step 10. The self-test script
prints `account is DEMO (bot will run)` or `NOT demo (bot will refuse to start)` instead.

## Known gaps (on purpose, for a skeleton)

- **Not compiled yet.** It was written without access to MetaEditor. The first F7 may show a
  few small errors; send them over and they'll be fixed.
- **Step 8's "done when"** (the MQL5 bot makes the same trades as the Python test) is not
  checked yet. The trades log columns are ready for that comparison.
- **News filter is off in the Strategy Tester.** MT5's calendar only works live/demo. The log
  says so once per test.
- **US holidays:** detected from MT5's calendar on demo; in the Strategy Tester the bot can't
  tell, so it may trade a holiday the Python backtest skipped.
- **Entries are market orders on the first tick through the box.** The backtest assumed a
  stop order at the box edge. Fills will differ by a little slippage.
- **"Normal spread"** comes from the M1 bars' spread field, which on Exness is a stepped
  broker setting (see `docs/data-log.md`). Good enough to catch blow-outs.
- **Manual trades count** towards the open-trade limits (safer), so a manual demo trade on
  US500m blocks the bot.

## If this ran 10-100x bigger

- **Lot size first:** at 100x the account, 0.25% risk means much bigger orders; spread and
  slippage at the open bite before anything else. Check the order book depth then.
- **One bot per chart** works for 3 markets. With many markets or strategies, the per-tick
  history scans in the guard get slow; move to one shared guard process.
- **Global variables** are per MT5 terminal. Bots in two terminals (or on a VPS plus PC)
  won't see each other's limits.
