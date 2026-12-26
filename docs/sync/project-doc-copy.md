<!-- COPY of the project doc, for checking only. Never edit this file: change the doc, then run check_sync.py --doc. -->
# Algo trading bot: project doc (source of truth)

Dec 14, 2026 · @Rudolph Kritzinger

## Roadmap

A step is done only when its "done when" is true and written in the logs at the end. Each step has its own section below, in the same order.

Each strategy has its own track through these steps, so one strategy’s open steps don’t block another’s. Before a strategy starts a later step, Claude lists what is still open in its earlier steps and Rudolph confirms; an override and its reason go in the decision log. Current step per track: [STATUS.md](https://github.com/rudolphkritzinger/tradingbot1.0/blob/main/STATUS.md).

**You are here: step 9, Demo test** (BTC 4-hour trend bot, running on the Exness demo since 22 Dec 2026).

| # | Step | Done when (full list under each step) | Status |
| --- | --- | --- | --- |
| 1 | Ground rules | Rudolph confirms the risk limits | Done |
| 2 | Idea | One pattern written as a testable sentence | Done |
| 3 | Data | 2+ years of clean price data with real spreads | Done |
| 4 | Research | The pattern makes money after costs | Done |
| 5 | Strategy spec | Rules are clear enough that two people would build the same bot | Done |
| 6 | Backtest | Passes the bar on old data, then once on held-back data | Done |
| 7 | Stress test | Still works with higher costs and small rule changes | Done |
| 8 | Build | The MQL5 bot makes the same trades as the Python test | Done |
| **9** | **Demo test** | **Demo pass bar Part A and Part B pass** | **YOU ARE HERE** |
| 10 | Small live test | Live matches demo at the smallest size | Not started |

### To do now

- [x] Rudolph: OK PR 9 (the BTC bot code). Done 20 Dec
- [x] Rudolph: compile BTC\_TrendH4.mq5 in MetaEditor (F7) and send any errors. Done 20 Dec: 0 errors
- [x] Rudolph: run the TB\_SelfTest script (it should end with 0 failed). Done 20 Dec: 44 passed, 0 failed
- [x] Rudolph: run the brake drills on demo. Done 22 Dec: leverage guard, news pause, daily cap and kill switch all passed
- [x] Rudolph: attach the bot to a BTCUSDm chart on demo with BTC\_trend.set. Done 22 Dec, demo 492047911, $25,000, 1:100
- [x] Decided 20 Dec: BTC trades stay open through the daily rollover
- [x] Decided 20 Dec: live gate stays Part A + Part B green
- [x] Claude: run walk-forward and Monte Carlo for step 7 (done 20 Dec: both passed, PR 14)
- [ ] Rudolph: Keep MT5 running and the PC awake (sleep set to Never), so the bot can manage its trailing stop.
- [ ] Rudolph: Glance at the Experts tab daily; report any ERROR, FAIL or KILL line.
- [ ] Rudolph: Send the MT5 trades log for the Monday check-in.
- [x] Rudolph: Decide whether the picked ETH trend version gets one locked 2026 check. Done 23 Dec: approved, and it failed
- [x] Rudolph: Decide whether ETH joins the demo test with the Bitcoin bot’s rules. Done 24 Dec: yes, now, on its own demo account
- [x] Rudolph: Decide whether the VPIN breakout test runs once or gets parked. Done 23 Dec: parked
- [ ] Rudolph: Open a second Exness demo account for the ETH bot and install a second MT5 in its own folder.
- [x] Rudolph: Decide whether the team of five may open the 2026 prices once. Done 25 Dec: not yet, it stays flagged
- [x] Rudolph: Decide whether the near-miss team of round 6 may have its one check on 2023 to 2025. Done 25 Dec: yes, and it missed

### Other strategies

| Strategy | Where it is | Status | Next |
| --- | --- | --- | --- |
| ETH H4 trend bot | Step 8: code merged 24 Dec 2026, not compiled yet | In progress | Second demo account and MT5, compile, self-test, brake drills |
| Team C demo bot | Step 8: one Python bot on Bybit’s practice account; Bitcoin and ETH rules first, then their fees. The MT5 version is shelved. Index dips failed its full backtest on 26 Dec 2026 and is dropped | In progress | Rudolph checks that Bybit opens Bitcoin and ETH contracts for a South African account; then Claude writes the bot |
| VPIN Bitcoin breakout | Stopped at step 4: parked 23 Dec 2026, test written but not run | Parked | None |
| Trend breakout, improved version | Stopped at step 4: the best new version failed its 2026 check | Failed | ETH joins the demo test on its own demo account, with the Bitcoin bot’s rules (decided 24 Dec) |
| Adaptive idea: a defender next to the BTC trend bot, or holding Bitcoin in uptrends | Stopped at step 4: none of 24 defenders passed, and holding in uptrends gave less for its risk than the bot alone | Failed | None |
| Bot, hold or cash: a weekly chooser | Stopped at step 4: none of 14 versions passed on 25 Dec 2026, and the one near miss failed its exam on 2013 to March 2018 | Failed | None |
| US500 intraday and multi-day ideas | Stopped at step 4: no test passed the strict bar; opening range breakout failed its exam on 2005 to 2023 and is dropped; the gap fade and the noise band were each refined once and dropped | Failed | None |
| Gold ideas (trend, Asia hours, London breakout, into the weekend, Western hours) | Step 4: round run on 24 Dec 2026. Buying gold into the weekend scored 67 of 100, then failed on 1975 to 2006 (26 Dec). All five are dropped | Potential | None |
| Other niche ideas | Stopped at step 4: none passed | Failed | None. Bitcoin on Mondays was refined once and dropped (24 Dec) |
| Qullamaggie-style stock picker | Stopped at step 4: Test 1 failed on 23 Dec 2026 | In progress | Nothing. The picker had to pass Test 1 for the idea to continue |
| Pattern ideas (month end, Tokyo payday dollars, oil by weekday) | Step 4: first round run on 24 Dec 2026. Month end scored 60 or more of 100, then missed one line, good years, in other countries (26 Dec). Oil scored 0, Tokyo was refined once. All are dropped | Potential | None |
| Post-earnings drift | Step 2: idea only | Parked | Needs daily data for 20 to 30 Exness stocks |
| Stock trend | Stopped at step 4: none of 3 versions passed on 23 Dec 2026; a small-company fund made more | Failed | None |
| Trend following across many markets | Stopped at step 4: none of 6 versions passed on 23 Dec 2026; it has paid almost nothing since 2012 | Failed | None |
| Bitcoin bot’s rules on other markets | Stopped at step 4: none of 21 groups of markets passed on 25 Dec 2026 | Failed | None |
| Search round 1: seven bounce and time-of-day ideas | Stopped at step 4: 0 of 26 versions were locked on 25 Dec 2026. One is graded Potential but not worth a round, six are dropped | Failed | None |
| Team of five (Bitcoin bot, Nasdaq trend, bonds at month end, gold into the weekend, funding fees) | Step 4: found in search round 3 on 25 Dec 2026. It beat the Bitcoin bot and holding at the same worst drop, but on years most members had already seen | Potential | Flagged for 2026, only if no better team turns up |
| Three more teams (search round 4) | Step 4: three of seven locked teams passed on 2023 to 2025. All of them lean on the Bitcoin and ETH bots and need funding fees | Potential | Flagged behind the first team for 2026 |
| Trading around forced rebalancing (search round 30) | Step 4: 27 versions, refined once, none good enough on 1997 to 2014 | Drop | Nothing |
| Closed-end funds that sell too cheaply (search round 31) | Step 4: 15 versions, refined once, none good enough on July 2006 to 2016. Owning them all every January missed its one check on 2017 to 2025 | Drop | Nothing |
| Blank-cheque companies below their cash (search round 32) | Step 4: owning all of them did just as well, almost only in late 2020 | Drop | Nothing |
| Preferred shares that fall behind their twins (search round 33) | Step 4: they do catch up, but too weakly after costs | Drop | Nothing |
| One team of the near misses (search round 34) | Step 4: better together, but still below the bar | Drop | Nothing |
| Mispriced odds on a prediction market (search round 35) | Step 4: the odds were fair, so every version lost after costs | Drop | Nothing |
| Be the shop on a prediction market (search round 36) | Step 4: standing orders were filled mostly when they were wrong | Drop | Nothing |
| Funds with built-in leverage that bleed (search round 37) | Step 4: they lose value, but the borrowing fee takes most of the profit | Drop | Nothing |
| US companies that are suddenly busy, same day (search round 38) | Step 4: the moves go on a little, but costs are about three times larger | Drop | Nothing |
| Seasons in 48 futures markets (search round 39) | Step 4: good until 2014, gone on the check from 2015 to March 2024 | Drop | Nothing |
| Shares, unless the economy turns down too (search round 40) | Step 4: a little better than holding shares, far from the bar | Drop | Nothing |
| Good companies abroad against their markets (search round 41) | Step 4: independent of the stock market, but almost nothing to earn | Drop | Nothing |
| Selling insurance before big news (search round 62) | Stopped at step 4: nothing locked on 2010 to 2019, so 2020 to 2025 stays unopened | Drop | None |
| The Bitcoin bot’s signals with options (search round 61) | Stopped at step 4: nothing locked on 2018 to 2021, so option prices of 2022 to 2025 stay unopened | Drop | None |
| When companies may buy their own shares (search round 60) | Stopped at step 4: nothing locked on 1995 to 2014, so 2015 to 2025 stays unopened | Drop | None |
| Insurance for a held fund (search round 59) | Stopped at step 4: nothing locked on February 2010 to 2019, so 2020 to 2025 stays unopened | Drop | None |
| Bonds that others must sell (search round 58) | Stopped at step 4: nothing locked on September 2012 to 2019, so 2020 to 2025 stays unopened | Drop | None |
| ETH that pays a reward (search round 57) | Stopped at step 4: more income, but it missed the line on gain for the risk | Drop | None |
| Companies thrown out of an index (search round 56) | Stopped at step 4: nothing locked on July 2016 to 2020, so 2021 to 2025 stays unopened | Drop | None |
| Volume knob for the teams (search round 55) | Stopped at step 4: none of three knobs helped in both periods, so the teams stay as they are | Drop | None |
| Nasdaq fund with four earners beside it (search round 53) | Step 4: passed on years already seen. 72.3% a year in 2023 to 2025 against 45.1% with only the Bitcoin bot, with a similar worst drop. Not a fifth team yet | Potential | Paper race from 1 January 2027. A build needs Rudolph’s choice about a fund without a hard stop |
| Bet against young theme funds (search round 54) | Stopped at step 4: nothing locked on 2017 to 2020, so 2021 to 2025 stays unopened | Drop | None |
| Three ways to improve the Nasdaq fund (search round 52) | Step 4: 9 versions, none cleared every line | Drop | Nothing |
| Nasdaq fund with the Bitcoin bot beside it (search round 51, part B) | Step 4: passed on years already seen, joins the paper race on 1 January 2027 | Potential | New prices |
| Hold the strongest funds more cleverly (search round 51, part A) | Step 4: 9 versions, one locked, missed its check on 2013 to 2025 | Drop | Nothing |
| Follow what the big investors report (search round 50) | Step 4: 9 versions, only 2020 paid | Drop | Nothing |
| Shares, bonds and oil that warn each other (search round 49) | Step 4: 9 versions, one locked, missed its check on 2015 to March 2024 | Drop | Nothing |
| Bitcoin shares that open late to Bitcoin’s news (search round 48) | Step 4: 9 versions, all lost after costs on 2018 to 2022 | Drop | Nothing |
| Mix of shares, bonds, gold and a little Bitcoin (search round 47) | Step 4: 9 versions, one locked, missed its check on 2023 to 2025 | Drop | Nothing |
| Country funds while their own market sleeps (search round 46) | Step 4: 9 versions, real before costs, lost after them on 2005 to 2017 | Drop | Nothing |
| Coins measured in Bitcoin (search round 45) | Step 4: three teams passed on 2018 to 2022, then all three missed their one check | Drop | Nothing |
| Bitcoin trades within one day (search round 44) | Step 4: 15 versions, a small push that costs eat, none good enough on 2013 to 2022 | Drop | Nothing |
| Lending dollars to coin traders (search round 43) | Step 4: 5 versions, good interest but not enough for the danger of the exchange | Drop | Nothing |
| Bitcoin by money and mood in the wider world (search round 42) | Step 4: passed on two old stretches, then did worse than holding on the check | Drop | Nothing |
| What Bitcoin owners do (search round 29) | Step 4: two teams locked on 2013 to 2022, both missed on 2023 to 2025 | Drop | Nothing |
| Get paid for waiting (search round 28) | Step 4: three teams locked on 1990 to 2009, all missed on 2010 to March 2024 | Drop | Nothing |
| Raw materials that are linked in real life (search round 27) | Step 4: 17 pairs on 1990 to 2009, nothing locked | Drop | Nothing |
| The same raw material for two delivery months (search round 26) | Step 4: 21 raw materials on 1990 to 2009, nothing locked | Drop | Nothing |
| What producers and big funds hold (search round 25) | Step 4: 40 futures markets on 1990 to 2009, nothing locked | Drop | Nothing |
| US bond auctions (search round 24) | Step 4: locked on 1990 to 2009, missed its check on 2010 to March 2024 | Drop | Nothing |
| Following hurried buyers and large trades (search round 23) | Step 4: hundreds of coins on 2018 to 2022, nothing locked | Drop | Nothing |
| Two prices for the same thing (search round 22) | Step 4: one player refined once and locked on prices up to 2022, missed its check on 2023 to 2025 | Drop | Nothing |
| Bonds and share indices against each other (search round 21) | Step 4: bonds and share indices of different countries on 1990 to 2009, nothing locked | Drop | Nothing |
| Special moments of companies (search round 20) | Step 4: takeovers, share splits and new listings on July 2016 to 2020, nothing locked | Drop | Nothing |
| Selling coins for a later date (search round 19) | Step 4: earned a little above cash on 2020 to 2025, too little for the risk, nothing locked | Drop | Nothing |
| Following company news (search round 18) | Step 4: all six players lost on July 2016 to 2020, nothing locked | Drop | Nothing |
| Buying tickets on big moves (search round 17) | Step 4: not reliably better than holding on September 2017 to 2021, nothing locked | Drop | Nothing |
| Selling Bitcoin insurance (search round 16) | Step 4: five of six players lost money on September 2017 to 2021, nothing locked | Drop | Nothing |
| Trends in hundreds of coins (search round 15) | Step 4: good up to 2022, missed its one check on 2023 to 2025 | Drop | Nothing |
| Materials and currencies against each other (search round 14) | Step 4: costs ate the gains, and the one player that got through missed its check | Drop | Nothing |
| Teams with the helper (search round 13) | Step 4: first team + helper and team B + helper passed on years already seen. A team without a coin bot missed one line | Potential | Claude: follow them on paper from 1 January 2027 |
| New coins partner (search round 12) | Step 4: passed its one check on 2023 to 2025 as a partner for the Bitcoin bot, but lost money in late 2025 | Potential | Claude: follow it on paper from 1 January 2027 |
| US stocks against each other (search round 11) | Stopped at step 4: no team was good enough on 2017 to 2020, so 2021 to 2025 stays sealed | Failed | Nothing |
| Strongest funds each month (search round 10) | Stopped at step 4: none of 24 versions beat holding on 2006 to 2015, so 2016 to 2025 stays sealed | Failed | Nothing |
| Sell stock market insurance (search round 9) | Stopped at step 4: none of 41 teams beat holding on 2010 to 2019, so 2020 to 2025 stays sealed | Failed | Nothing |
| Teams of strong company groups, without coins (search round 8) | Stopped at step 4: one team was locked on 1990 to 2012 and missed its one check on 2013 to August 2025 | Failed | Nothing |
| Teams that lean less on the Bitcoin bot (search rounds 5 to 7) | Stopped at step 4: all six that took their one check on 2023 to 2025 missed it | Failed | Nothing |
| Search round 2: four ideas about late or forced reactions | Stopped at step 4: one idea was locked on 25 Dec 2026 and missed its check on 2023 to 2025. Two are graded Potential but not worth a round, two are dropped | Failed | None. The raw materials idea was refined once and dropped (25 Dec) |
| 3x Nasdaq above its 200-day average | Stopped at step 4: passed 5 of 8 checks, worst drop 88%; the same rule without leverage failed in ten other countries (26 Dec) and is dropped | Failed | None |

Find anything, including why ideas were picked or dropped: [Project map](https://claude.ai/artifact/AsSBgVf5vT5aJky3Agf33d).

Counts and sources: [STATUS.md](https://github.com/rudolphkritzinger/tradingbot1.0/blob/main/STATUS.md).

## At a glance

We're building a bot that trades repeatable price patterns, **Bitcoin first**. The **BTC 4-hour trend bot** is the only strategy that passed its tests. It has been running on the demo account since 22 Dec 2026 (step 9). The US500 ideas were tested and failed; USOIL is parked. Each strategy moves through the roadmap on its own track (table under Roadmap).

**Where each strategy stands right now:** [STATUS.md](https://github.com/rudolphkritzinger/tradingbot1.0/blob/main/STATUS.md) in the repo (read it first in every chat; updated at the end of each chat).

> **3 rules that never bend:** every trade has a hard stop-loss · losses are capped every day · demo account only until step 9 passes.

|  |  |
| --- | --- |
| **Platform** | MetaTrader 5 on Exness |
| **Research** | Python |
| **Final bot** | MQL5 |
| **Account** | Demo only (live is locked) |
| **Code storage** | GitHub: [TradingBot1.0](https://github.com/rudolphkritzinger/tradingbot1.0) |

How to use this doc: read it before each work session, update it after. **PROPOSED** = waiting for Rudolph's yes. **GUESS** = not checked yet.

## To do

- [x] Rudolph: confirm or change each risk limit
- [ ] Rudolph: check the exact Bitcoin, USOIL and US500 symbol names and rollover time in MT5
- [x] Rudolph: note the demo account balance
- [x] Rudolph: create a GitHub account and connect it, so Claude can set up the code repo
- [ ] Rudolph: once the bot is running, review the filter ideas in Step 2 (quiet-day breakout, day of the week, start or end of the month, news days)

## Step 1: Ground rules

These protect the account. They come from the Brent Trend Bot lesson: a bot with no stop-loss eventually loses everything.

**Done when** (checked per strategy track):

- Every risk limit confirmed by Rudolph
- Hard stop, daily loss cap and kill switch written down
- Demo-only rule written: nothing touches live until step 9 passes

### Never allowed

- Trading without a hard stop-loss placed with the broker
- Moving a stop further away
- Martingale, grid, or adding to a losing trade
- Touching the live account before step 9 passes
- Running a test without writing its pass bar here first

### Risk limits

Confirmed by Rudolph on 14 Dec 2026. The first draft was too loose: in 2,000 simulated years its kill switch fired in about 6 of every 10. The revised limits halve the risk and stop bad days earlier. In the same test the kill switch fired in under 2 of every 100 years, and a typical year was still clearly positive. That test used a made-up strategy, so treat these numbers as a safe starting point, not a promise.

Important: on Exness Standard accounts the broker's **stop-out level is 0%**. The broker only force-closes trades when the money is completely gone, so the bot's own limits are the only real protection.

| Rule | New limit | Was | Why | Agreed |
| --- | --- | --- | --- | --- |
| Risk per trade | **0.25%** of the account | 0.5% | Halving it cut kill-switch years from about 60% to under 2%. A typical year still grew about 20% in the simulation. | Confirmed |
| Daily loss cap | **1%**, counted across all markets together | 2% | That's 4 full losses at 0.25%. Counting all markets together stops 3 bots each losing their own cap on the same day. | Confirmed |
| Weekly loss cap | **3%**, then stop for the week | 4% | About 3 capped days. Stops a bad week from turning into a bad month. | Confirmed |
| Kill switch | **12%** below the account's high point; restart by hand | 10% | That's 48 losses' worth at the new risk. Normal bad luck won't trip it, but a strategy with no edge still does within months. | Confirmed |
| Losing streak | **4** losses in a row, then stop for the day | 6 | At the old numbers 6 losses could never happen before the daily cap. 4 now acts as an early brake. | Confirmed |
| Open trades | 1 per market, 2 in total; **only 1 across BTC and US500** | 1 per market, 2 total | BTC and the S&P 500 often move together, so two trades there act like one double-size bet. | Confirmed |
| New trades per day | **3 per market** | none | Stops the bot from overtrading after a signal glitch. | Confirmed |
| Exposure and leverage | Total trade size at most **3x** the account; account leverage set to **1:100** | 3x | Exness allows up to unlimited leverage. 1:100 limits the damage if a bug sends a huge order. | Confirmed |
| Spread filter | Skip if the spread is over **1.5x** normal for that hour | 2x | Intraday profits are small. A spread 2x wider can eat the whole edge. | Confirmed |
| Rollover | No trades open from **30 min before** until 30 min after the daily rollover | Close before rollover | Exness spreads widen and trading can pause at rollover. It's also when overnight fees are charged. | Confirmed |
| Weekends | USOIL and US500 flat by **Friday 21:00 SA time**; BTC paused during Exness weekend maintenance | none | Oil and index prices can jump over the weekend, past any stop-loss. | Confirmed |
| News pause | No new trades from **15 min before to 15 min after** high-impact news for that market (see below) | EIA only | Exness raises margin from 15 min before big news, and prices jump past stops. | Confirmed |

**Risk profiles for the Bitcoin bot (demo only, approved 24 Dec 2026):** the table above is the Safe profile, which the demo bot runs. Balanced: 0.5% a trade, 1.5% a day, 2% a week, kill switch 20%. Bold: 1% a trade, 3% a day, 4% a week, kill switch 30%. Extra Bold: 2% a trade, 4% a day, 8% a week, kill switch 50%. Extreme (approved 25 Dec): 2.5% a trade, 5% a day, 10% a week, kill switch 60%. 2.5% is the highest normal risk. All other limits stay the same.

**Trades per day with several strategies:** while backtesting, the 3-trades-a-day cap applies to each strategy on its own, because each is tested separately. In the demo test, each strategy runs on its own demo account, or with its own ID in MT5 (magic number) and its own cap. How strategies share the cap is decided before any of them run together on one account. The daily and weekly loss caps always count across everything on the account.

### Per-market settings

Times are SA time (UTC+2). Exness server time is UTC+0. The daily rollover is at 23:00 SA time in the northern summer and 00:00 in winter.

|  | Bitcoin (BTCUSD) | USOIL | S&P 500 (US500) |
| --- | --- | --- | --- |
| When to trade | Every day, but research weekdays and weekends separately | Mon to Fri, mainly when the US is open (16:00 to 21:30 SA time in winter, an hour earlier in summer) | US market hours: 16:30 to 23:00 SA time in winter, 15:30 to 22:00 in summer |
| Skip | Exness weekend maintenance (Sat and Sun mornings) | API report day evening (Tue 23:30 SA time), OPEC+ meeting days | First 15 min after the US open |
| Big news to pause for | US inflation (CPI), Fed rate decisions | EIA oil stocks report (Wed 16:30 or 17:30 SA time), OPEC+ | CPI, US jobs report (first Friday of the month), Fed rate decisions |
| Overnight fee (swap) | Charged Mon to Fri; triple on Friday | Triple on Friday | Triple on Friday, plus a dividend adjustment |
| Contract size on Exness | 1 BTC | 1,000 barrels | 1 index point = 1 USD |
| Trades together with | US500 (counts as one) | Mostly on its own | BTC (counts as one) |

GUESS / to check in MT5: the exact symbol names and current spreads. Margin and swap details change often; the [Exness help pages](https://get.exness.help/hc/en-us/articles/360014709151-About-swap) were checked on 14 Dec 2026.

### Risk profile tester

Try different risk settings before confirming the table above: [open the Risk profile tester](https://claude.ai/artifact/3myuuMv88zigGWcrPHiSen). It has a slider for every rule, saves named profiles, and keeps every run with the exact values used so runs can be compared side by side.

- **Quick simulation:** 2,000 random years of trades against the brakes. It tests the brakes, not a strategy, because the win rate and win size are GUESSES until step 4.
- **Real tests:** log each MT5 Strategy Tester or demo run against the profile used.
- **Send to MT5:** copies the profile as bot inputs (a .set file) for the step 8 bot. Input names are PROPOSED.

First finding (simulation, guessed edge of +0.1R per trade): with 0.5% risk and about 3 trades a day, the 10% kill switch fires in roughly half of simulated years. Before confirming, decide whether to lower risk per trade, trade less often, or widen the kill switch.

### Kill switch

Closes every trade and blocks new ones until a person switches it back on. It fires when:

- you press it (manual button)
- any loss cap or the losing streak is hit
- the broker connection is lost for 5+ minutes
- fills are far worse than normal, or orders keep failing

Each firing is logged. Every trigger is tested on demo before any strategy runs.

## Step 2: Idea

Done 14 Dec 2026. First pick: the US500 opening range breakout. Its rules and pass bar are below the candidates.

**Done when** (checked per strategy track):

- The idea is one testable sentence: market, timeframe, entry and exit
- Why it might work is written down
- It has a line in the results log, even before testing

| Market | Time window | What happens (the pattern) | Why it should exist | What would prove it wrong |
| --- | --- | --- | --- | --- |
| US500: opening range breakout (first pick, simplest) | First 15 min after the US open sets the range (16:30 to 16:45 SA time in winter); trade for about 2 hours after | Mark the high and low of the first 15 minutes. Trade a break above or below, with the stop on the other side of the range. | Overnight orders and news pile up at the open; once a direction is set, big funds keep pushing it. | Breaks fall back into the range more often than they follow through, after costs. |
| US500: gap fade | First hour after the US open, entering after the first 15 min | When the market opens well above or below the previous day's close, trade back toward that close. Stop beyond the opening high or low. | Overnight moves happen on thin trading and often overshoot; when the full market opens, part of the gap gets taken back. | Large gaps keep running in the gap direction more often than they fill, after costs. |
| US500: first 30 min predicts last 30 min | Signal from the first 30 min after the open; trade the last 30 min before the close (22:30 to 23:00 SA time in winter) | If the first 30 minutes moved strongly one way, trade the same direction in the last 30 minutes. One trade a day. | Published research on the S&P 500 found this; late traders and funds rebalancing tend to push the same way as the morning move. | The first 30 minutes no longer predict the last 30 minutes, after costs. Check that the Exness rollover and daily break don't cut into the window. |
| US500: opening drive pullback | First 30 min to about 2 hours after the open | If the first 30 minutes trend strongly, wait for a dip back toward the day's average price (VWAP), then trade with the trend. | Strong opening moves come from big buyers or sellers who keep adding on dips. | Dips after strong opens keep going against the trend more often than they recover, after costs. |
| US500: overnight range test | At the US open and the first hour after | Mark the high and low from the hours before the US open. Trade a clean break of those levels, or a failed break that comes back inside. | Many traders watch the same overnight levels, so orders cluster there. | Price crosses the overnight levels with no follow-through or reversal, after costs. |

Filter ideas, not strategies on their own: breakout after a quiet day (narrowest range in 7 days), day of the week, start or end of the month, and skipping big-news days. Review these once the bot is running.

### First test: opening range breakout, version 1

Hypothesis: after the first 15 minutes of the US open, a break out of that range keeps going far enough to pay more than it costs.

| Rule | Setting |
| --- | --- |
| Box | High and low from 9:30 to 9:45 New York time (16:30 to 16:45 SA time in winter) |
| Entry | First break above or below the box, up to 11:30 New York. One trade a day |
| Stop | Other side of the box |
| Size | 0.25% risk |
| Exit | Target at 1.5x the risk, or close at 12:00 New York, whichever comes first |
| Skip the day | Box unusually tiny or huge compared with recent days, news days, US holidays |

**Variations, kept small on purpose (24 in total, all logged):** box length 5, 15 or 30 minutes; target 1x, 1.5x, 2x or time exit only; stop at the other side or the middle of the box. Pick a setting whose neighbours also work, not the single best one.

**Pass bar (set before looking at any results):**

- Built on Dec 2023 to Dec 2025, with costs of 0.60 per round trip plus 0.10 slippage per side
- Profit factor 1.2 or more after costs
- 150 or more trades, profitable in 2024 and in 2025 separately
- Worst drop no more than 15 losing trades' worth
- Beats a random-entry version with the same exits
- Then, once only, on the held-back 2026 data: still profitable, with a profit factor of 1.1 or more

If none of the 24 pass, that is a valid result: log it and move on to the gap fade, without adding more variations.

### Niche and higher-upside idea list (2026-12-15)

[Niche strategy ideas to test](https://claude.ai/artifact/YGq5d7V54SyYUFAY2dcHN4) ranks 14 ideas by testability and evidence, with sources, why each might be fake, data to export and a first test grid on the fixed pass bar. Suggested top 3: trend breakout with trailing stop on BTC and gold (H4), gold Asia-session drift, and index washout dip-buy with Friday exit. Not tested yet.

## Step 3: Data

Checked 2026-12-14: US500m 1-minute data, 3 years (Dec 2023 to Dec 2026), passes. Clean enough for a US-open strategy. One catch: the recorded spread is a broker setting, not the real cost at the open, so backtests use our own cost figure. Full report in the repo: docs/data-log.md.

**Done when** (checked per strategy track):

- 2+ years of clean data for that market, gaps and clock checked
- Real spread, slippage and swap written down (from Exness where possible)
- Build period and hold-out period fixed before any test

* [x] Export 1-minute (or tick) data from MT5 for the chosen market
* [ ] Record the real Exness spread for each hour of the day (recorded spread is a stepped broker setting; a live check at 9:30 on demo would firm up the cost figure)
* [x] Check for gaps, bad prices and weekends
* [x] Split the data: build on Dec 2023 to Dec 2025 (504 days, about 68%), hold back Jan to Dec 2026 (237 days, about 32%), untouched until the spec is frozen

Step 3 is done. Follow-up, optional: check the live spread on demo at 9:30 New York to firm up the cost figure.

| Finding | Result |
| --- | --- |
| Bad or duplicate bars | None in 1,053,096 rows |
| Usable full trading days | 741. US holidays and half days are excluded (the CFD trades until 1 pm New York on holidays) |
| Broker clock | UTC, no daylight saving. 9:30 New York = 13:30 server / 15:30 SA in US summer time, 14:30 server / 16:30 SA in US winter time. The bot must apply the US DST rule itself |
| Spread | Fell from about 1.6 index points (2024) to 0.40 (since Aug 2026). Doesn't widen at the open in the data, which understates real cost |
| Cost to use in backtests | 0.60 per round trip (0.40 x 1.5) plus 0.10 slippage per side; stress test at 2x |

## Step 4: Research

Each strategy’s status is in the track table under Roadmap. First US500 round: 5 ideas tested, all failed. Done when an idea passes the fixed pass bar in Step 6 on Dec 2023 to Dec 2025 only. Every idea tried goes in the results log at the end, including the ones that fail.

**Done when** (checked per strategy track):

- Plan and pass bar committed before any results are seen
- Run with full costs; results file in results/runs/; tries counted
- Graded Potential or Candidate (Step 6), using the build period only

### Strategy search workflow (official from 25 Dec 2026)

Every search for new edges follows these four steps. Lots of ideas audition on old prices, but only prices nobody has seen can pick a winner. Rudolph chose the four steps; Claude chose the numbers. Sixty-two rounds ran on 25 and 26 Dec 2026. Rounds 3 and 4 found four teams that passed their check on 2023 to 2025 (results log). 2026 stays locked, and the search goes on until there are 5 to 10 good teams.

| Step | What happens | Moves on if |
| --- | --- | --- |
| **1. Search widely** | Many ideas on practice years, starting with ideas that have a reason to work. Rudolph is sent each round’s plan before it runs. | Graded Potential, then the best 3 at most are locked |
| **2. Sealed check** | Each locked idea is run once on prices kept aside. No changes afterwards. | Reaches the Candidate grade (Step 6) |
| **3. Shadow race** | On paper, every week, on new prices, next to the demo bot. At most 5 ideas at a time. | After 100 trades and at least 6 months: profit factor 1.2 or more after costs, and better than 95% of random versions |
| **4. Combine** | Edges that pass, even small ones, join one bot where feasible. Tested on paper first, then on a new demo account. | The team earns more for its worst drop than the best single edge, and the edges earn at different times |

- **30 race trades can only throw out clear losers.** With trades like the Bitcoin bot’s, an idea with no edge still reaches profit factor 1.2 in 34% of 30-trade stretches ([race odds](https://github.com/rudolphkritzinger/tradingbot1.0/blob/main/results/2026-12-25_Shadow_Race_odds.md)).
- **No sealed prices left?** The idea may race without step 2, marked “unchecked”. What is still sealed: [price ledger](https://github.com/rudolphkritzinger/tradingbot1.0/blob/main/docs/price-ledger.md).
- **A race winner still needs its own build and demo test** (Steps 8 and 9). It never replaces a running bot directly.
- **Brakes for a combined bot are not decided yet.** PROPOSED: each edge keeps its own losing-streak pause and trade count, with one daily cap, one weekly cap and one kill switch over the whole account. This changes a risk rule and bot code, so it needs Rudolph’s OK.
- **Unchanged:** the risk limits, the running Bitcoin demo, the demo pass bar and the block on the live account.

Working details: [strategy search workflow](https://github.com/rudolphkritzinger/tradingbot1.0/blob/main/docs/strategy-search.md).

### Strategy stress tester

To push the opening range breakout until it breaks, use the [Strategy stress tester](https://claude.ai/artifact/XRbJcY3pAyxqaoQnyzAivd). It has a slider for each rule (box length, entry cut-off, stop, target, exit time, box-size filters, costs) and runs on the build data (Dec 2023 to Dec 2025) in the browser.

### Results dashboard

To compare test results side by side, open the [Backtest results dashboard](https://claude.ai/artifact/CRKvkdVXC7cb9s2x6qNb7M). It overlays the profit curves of chosen variations, shows drawdowns and profit per year, lists every variation tried with its pass/fail checks, and logs every use of the 2026 hold-out. Every backtest writes a standard results file (repo `results/runs/`), and Claude republishes the page after each new test.

- **Results:** trades, profit factor, worst drop and a check against each line of the pass bar, shown year by year.
- **Random baseline:** each result is compared with 200 runs that enter at random times on the same days.
- **Heatmap:** changes two rules at once so the edges where it breaks show up. A wide green area means the result holds up; one lucky green cell doesn't.
- **Honesty guards:** every setting tried is counted (the plan's budget is 24). 2026 is locked behind a one-time final test that records each use.

The engine was checked against an independent Python run: both found the same 424 trades on the plan settings. GUESS: the jobs-report filter assumes the first Friday of the month, and the CPI and Fed calendars are not in yet.

### Second test: gap fade, version 1

Plan written and committed on 14 Dec 2026 before any result was seen (repo: results/plans/2026-12-14\_US500\_GapFade\_v1\_plan.md).

Hypothesis: when the US500 opens well away from the previous 4 pm New York close, part of that overnight move is taken back once the full market trades. Fading the gap from 9:45 New York pays more than it costs.

| Rule | Setting |
| --- | --- |
| Gap | 9:30 New York open minus the previous day's 4 pm close, measured against the average daily range of the last 20 days (ATR). Days after a holiday or half day are skipped |
| Direction | Against the gap: sell a gap up, buy a gap down |
| Entry | Not before 9:45 New York. Skip if the gap already filled before entry |
| Exit | Target, stop, or close at 12:00 New York. One trade a day, 0.25% risk |

Variations (24 in total, all logged): gap size 0.10, 0.25 or 0.40 x ATR; enter at 9:45, or wait until a 1-minute bar closes back past the 9:30 open (by 10:30); target the full gap or half of it; stop beyond the high or low since the open, or a fixed 0.25 x ATR (never closer than 0.10 x ATR). Entering right at the open is not tested, because it breaks the skip-the-first-15-minutes rule.

Pass bar (set before looking at any results). Raised from the ORB test, because this is tries 25 to 48 and more tries make a lucky result more likely:

- Built on Dec 2023 to Dec 2025, costs 0.60 per round trip plus 0.10 slippage per side
- Profit factor 1.3 or more after costs (was 1.2)
- 150 or more trades, profitable in 2024 and in 2025 separately
- Worst drop no more than 15 losing trades' worth
- Beats 95% of 200 random-entry runs with the same stop and target sizes
- New: still at least break-even (profit factor 1.0) with double costs
- New: at least half of its neighbouring settings have profit factor 1.1 or more
- Then, once only, on the held-back 2026 data: profitable, profit factor 1.1 or more

If none of the 24 pass: log it as failed and do not add variations.

Result (14 Dec 2026): failed, 0 of 24 passed and 17 of 24 lost money. Best was profit factor 1.10. Details in the results log below and on the results dashboard.

### Third test: first 30 minutes predicts the last 30 minutes (v1)

Plan written and committed 14 Dec 2026 before any results, the first test under the fixed pass bar in Step 6. Result: **failed, 0 of 24 passed**.

Hypothesis: published S&P 500 research (Gao, Han, Li and Zhou, 2018) found the move from the previous close to 10:00 New York predicts the 15:30-16:00 move. We trade that direction at 15:30, hard stop, and close at 15:59.

| Rule | Options |
| --- | --- |
| Signal | previous close to 10:00 / 9:30 open to 10:00 / previous close to 10:00 and 15:00-15:30 agree / 15:00-15:30 only |
| Size filter | any move / only moves bigger than their 20-day median |
| Stop | 0.10 / 0.20 / 0.30 x ATR, no target, exit at 15:59 |

Before costs, the signal matched the last half hour's direction on about 51% of days, a coin flip. 20 of 24 settings lost money; the best had profit factor 1.08 on only 64 trades. Exits fall 61+ minutes before the broker rollover in summer and winter. Exness often has no 15:59 bar, so the test exits at the 15:58 bar's close. [PR 5](https://github.com/rudolphkritzinger/TradingBot1.0/pull/5)

### Fourth test: opening drive pullback (v1)

Plan written and committed 14 Dec 2026 before any results, after Rudolph picked this idea. Result: **failed, 0 of 24 passed**.

Hypothesis: after a strong 9:30-10:00 move, buying the first pullback (selling the first bounce after a down move) catches the continuation.

| Rule | Options |
| --- | --- |
| Drive size (9:30 to 10:00) | 0.10 / 0.20 x ATR |
| Pullback depth (limit order, 10:00 to 11:29) | 0.33 / 0.50 / 0.62 of the drive |
| Stop | at the 9:30 open / fixed 0.15 x ATR, at least 0.10 ATR |
| Exit | target the drive's high or low, else out at 12:00 / no target, out at 15:59 |

23 of 24 settings lost money; the best broke even (profit factor 1.00, 104 trades). 21 of 24 did worse than the average random entry: pullbacks after a strong drive tended to keep going. 10:00 news releases were not filtered (no calendar), which was flagged in the plan before the run. [PR 5](https://github.com/rudolphkritzinger/TradingBot1.0/pull/5)

### Fifth test: overnight range test (v1)

Plan written and committed 14 Dec 2026 before any results, at Rudolph's request before the review. Result: **failed, 0 of 24 passed**.

Hypothesis: the overnight high and low (16:00 the day before to 9:30) are levels traders watch, so the first touch after 9:45 either bounces (fade) or breaks through (break).

| Rule | Options |
| --- | --- |
| Direction | fade the level / trade the break |
| Trigger | order resting at the level / wait for the test bar to close, enter next bar |
| Stop | 0.10 / 0.20 x ATR |
| Exit | target 1R / 2R / no target, all out by 15:59 |

21 of 24 settings lost money. Fading lost in 11 of 12 settings, often far worse than random entries. Breaking was closer to break-even; the best made profit factor 1.07 (157 trades, +9.3R), but only +0.2R in 2025. [PR 5](https://github.com/rudolphkritzinger/TradingBot1.0/pull/5)

### Review: why the five ideas failed (14 Dec 2026)

The settings were not the problem. Before any costs, the 120 settings tried were break-even on average (median profit factor 1.02, +0.01R per trade). Costs of about 0.08R per trade then turned that into a median profit factor of 0.88.

| Test | Median profit factor before costs | After costs | Settings above 1.0 after costs |
| --- | --- | --- | --- |
| Opening range breakout | 1.07 | 0.93 | 5 of 24 |
| Gap fade | 1.04 | 0.90 | 7 of 24 |
| First 30 min predicts last 30 min | 1.11 | 0.89 | 4 of 24 |
| Opening drive pullback | 0.93 | 0.81 | 1 of 24 |
| Overnight range test | 1.00 | 0.88 | 3 of 24 |

- From 5 minutes to 1 hour, US500 moves in 2024-25 behaved like a random walk: a 30-minute move was followed by one in the same direction 50.5% of the time.
- A typical 30-minute move is 5.1 points; a round trip costs 0.80 points, about 16% of it.
- Simple price patterns on the S&P 500 are some of the most traded in the world, so faster players have taken any easy edge.

Recommendation: build the walking-skeleton bot on demo now with a placeholder strategy labelled as having no edge (proves step 8), and move research to longer holding periods (days to weeks) on daily data, where costs are small next to the moves. Stop testing more US500 intraday price patterns. Full review: results/2026-12-14\_US500\_intraday\_review.md in [PR 5](https://github.com/rudolphkritzinger/TradingBot1.0/pull/5).

### Sixth test: ideas 1-4 with multi-day holds (v1)

Plan written and committed 15 Dec 2026 before any results, at Rudolph's request. Result: **failed, 0 of 32 passed**.

Each idea kept its middle entry setting (chosen by rule, not by results) and was held for 1, 2, 3 or 5 sessions, with its original stop or a 1.0 ATR stop. Forced exit by Friday 21:00 SA time and before holidays. New check for multi-day holds: profits must beat the same trades taken always long, because the US500 rose 43.7% over the period.

- 23 of 32 settings lost money; none beat 95% of random directions (best 92%).
- Original intraday stops are too tight for multi-day holds: 14 of 16 lost money.
- Only lead: gap fade with a 1.0 ATR stop improved with longer holds (profit factor 1.42 at 5 days), but on 101 trades, beating 90% of random. With 152 tries, that is what luck looks like. It can only be checked on fresh data.
- Swap is an ESTIMATE (0.02% of price per night, long and short). Rudolph to read Swap long and Swap short for US500m in MT5. [PR 5](https://github.com/rudolphkritzinger/TradingBot1.0/pull/5)

### Seventh test: niche ideas v1 (11 tests, 134 settings)

The plan was written and committed before the run (15 Dec 2026). Rudolph left the choice of ideas and filters to Claude. Result: **failed, 0 of 134 passed**. The tests used BTC 1-minute data (2018-2025), gold 1-minute data (Apr 2017-2025) and daily bars for US500, USTEC, US30 and DE30 (2018-2025). Swap and spread are estimates. Gold is now treated as weekend-flat. The 2026 hold-out was not used. Details are in the [niche ideas report](https://claude.ai/artifact/YGq5d7V54SyYUFAY2dcHN4) and [PR 7](https://github.com/rudolphkritzinger/TradingBot1.0/pull/7).

- **Near miss:** BTC 4-hour trend breakout (20 bars, trailing stop 4 ATR, 200-bar filter). It had 427 trades, profit factor 1.51, +129R and worst drawdown 12.7R, and it beat 100% of random runs and always-long. It failed one check: 2022 lost 5.5R. The setting with a 3 ATR trailing stop was similar.
- **Close but cost-sensitive:** BTC Monday weekend momentum (8 h hold) was profitable in all 8 years and beat 95.5% of random runs, but its profit factor was 1.19.
- **Clear fails:** gold trend, gold Asia drift, gold London breakout, narrow-range breakouts, BTC late-evening hours and the BTC CME gap fill.
- **Open decision:** Rudolph asked for a re-test on the real BTCUSDm swap and, if the result still cleared every check except 2022, one 2026 check. It did.

**BTC trend v1b: real swap and the 2026 hold-out (15 Dec 2026).** Real swap: longs pay 10.47 USD per BTC per night (Friday counts 3), shorts pay 0. With it, the frozen setting (20 bars, trailing stop 4 ATR, 200-bar filter) made 427 trades, profit factor 1.61, +149R, worst drawdown 12.2R. Its only losing year was 2022 (-2.8R). **The one-time 2026 check passed:** 62 trades, profit factor 1.21, +8.2R, worst drawdown 9.6R, 23% winners. 62 trades is a small sample, so the demo forward test is the real filter. This is the first idea to reach Step 8. Details: [PR 7](https://github.com/rudolphkritzinger/TradingBot1.0/pull/7).

## Step 5: Strategy spec

Empty until step 5. Once filled, it is frozen before the final test.

**Done when** (checked per strategy track):

- Entry, exit, stop, sizing and no-trade rules written so two people would build the same bot
- Settings frozen; changing one means a new test
- Spec copied into this step

| Part | Rule |
| --- | --- |
| Name and version |  |
| Market and timeframe |  |
| Why it should work |  |
| Entry |  |
| Stop-loss |  |
| Exit |  |
| Trade size | From risk per trade and stop distance |
| Filters |  |
| Frozen on |  |

### BTC 4-hour trend breakout (v1b, frozen 15 Dec 2026)

Buy when Bitcoin breaks above its recent range in the direction of the longer trend (sell for the mirror case), then trail a safety stop behind the price. Settings are frozen: changing any of them makes it a new test.

| Part | Rule |
| --- | --- |
| Market and bars | BTCUSDm, 4-hour bars opening 00/04/08/12/16/20 UTC (server time is UTC) |
| Direction | Longs only if the last completed close is above the 200-bar average; shorts only if below |
| Entry | Buy when price passes the highest high of the previous 20 bars; sell when it passes the lowest low |
| No entry | In the 20:00 UTC bar (rollover); in the bar where the last trade closed; while a trade is open |
| First stop | 2 x ATR from the fill (ATR = average 4-hour range of the previous 20 bars) |
| Trailing stop | After each 4-hour bar closes: best price since entry minus 4 x ATR; it only ever tightens |
| Exit | Only the stop: no target, no time limit, held over weekends |
| Size | 0.25% of the account at risk on the first stop, plus every step 1 guard rule |
| Costs tested | Recorded spread, 0.01% slippage per side, real swap (long 0.023% of price a night, Friday x3; short 0) |
| Rollover | Open trades stay open through the daily rollover, as tested (decided 20 Dec 2026; a BTC-only exception to the step 1 flat-at-rollover rule) |

Source: [docs/btc-trend-bot.md](https://github.com/rudolphkritzinger/tradingbot1.0/blob/claude/project-thread-o81yl8/docs/btc-trend-bot.md) (PR 9) and [results/runs/2026-12-15\_BTC\_TRENDH4\_v1b.json](https://github.com/rudolphkritzinger/tradingbot1.0/blob/main/results/runs/2026-12-15_BTC_TRENDH4_v1b.json).

## Step 6: Backtest

Write the pass bar before the test. A result only counts if it clears every check below.

**Done when** (checked per strategy track):

- Reaches the Candidate grade (below). The BTC trend bot went through before this rule, with Rudolph’s OK, and stays on demo
- 2026 hold-out used once on frozen settings and passed
- Hold-out use logged in results/holdout\_log.json

### Default pass bar (PROPOSED)

| Check | Pass if |
| --- | --- |
| Data | 2+ years per market |
| Trades | 150+ in the build period (Dec 2023 to Dec 2025) |
| Split | Build on Dec 2023 to Dec 2025. 2026 is held back and tested once, only by settings that pass. No retuning after that look. |
| Profit factor | 1.2+ after costs on the build period, profitable in 2024 and in 2025 separately; then 1.1+ on 2026 |
| Worst drop | 15R or less (R = the amount risked on one trade) |
| Higher costs | Reported for every test with double spread and slippage; a warning sign, not a pass check |
| Luck check | Better than 95% of 200 random-entry runs on the same days |

Profit factor = money won ÷ money lost. 1.0 means break-even.

**One fixed bar for every test (from 14 Dec 2026).** The bar above no longer rises with the number of ideas tried. Luck is filtered by data the idea has never seen: the one 2026 check, then the demo forward test. We still count every variation tried (48 before the first-30-min test) and report it with each result, so a pass is judged knowing how many tries it took.

### Three grades for research ideas (from 23 Dec 2026)

A first look now asks “is this worth a second look?” The strict bar above is kept for the last step before demo.

| Grade | What it takes | What happens next |
| --- | --- | --- |
| **Drop** | Anything that doesn’t reach Potential, or fails a check on unseen prices | Closed |
| **Potential** | Makes money after costs, beats 80% or more of its random versions, at least half of its neighbouring settings also make money, 30+ trades | One round of refining, with a reason for each change written before the run |
| **Candidate** | Passes the strict bar on prices it was not refined on, and the once-only 2026 check | Demo test |

- **Profitable years:** tests of up to 3 years need every year. Tests of 4 years or more need three quarters of the years, rounded up (6 of 8).
- **Unseen prices:** dates or markets nobody used to pick or change the version. Picking the best of several versions counts as refining.
- **After the one round:** pass is Candidate, miss is Drop. With too few unseen prices to judge, it waits as Potential.
- **Whole-account tests** keep the bar in their own plan and don’t need 30 trades.
- **Unchanged:** the demo pass bar, the risk limits and the block on the live account.

Full definitions: [three grades plan](https://github.com/rudolphkritzinger/tradingbot1.0/blob/main/results/plans/2026-12-23_Three_Grades_plan.md). Every past test, graded: [re-grade report](https://github.com/rudolphkritzinger/tradingbot1.0/blob/main/results/2026-12-23_Three_Grades_regrade.md).

### Trap check (tick before trusting a result)

- [ ] **Overfitting:** 5 or fewer settings, and nearby settings work too
- [ ] **Peeking at the future:** no rule uses a price before that candle has closed
- [ ] **Costs:** spread, slippage and overnight fees all included
- [ ] **Enough data:** 200+ trades, not driven by one lucky month
- [ ] **Too many tries:** every version tried is in the results log
- [ ] **Held-back data:** the last 30% was used only once
- [ ] **Clean data:** gaps and bad prices checked

## Step 7: Stress test

**BTC 4-hour trend bot: done 20 Dec 2026, both stress tests passed.** Picking the settings blind on older years still made money in 4 of the 5 next years, and 10,000 shuffles of its trades stayed well under the 12% kill switch at 0.25% risk. A strategy passes this step when:

- spread and slippage are doubled
- each setting is nudged up and down a little
- it is tested period by period, building on one stretch and testing on the next (walk-forward)
- the order of trades is shuffled thousands of times and the worst drop stays within the risk limits (Monte Carlo)

| Check (BTC trend bot) | Pass bar, set before the run | Result |
| --- | --- | --- |
| Walk-forward: pick the best of the 18 settings on 3 older years, trade the next unseen year (2021 to 2025) | 3 of 5 unseen years profitable and combined PF 1.2 or more | **Pass:** 4 of 5 profitable (only 2022 lost, -2.8R), PF 1.42, +69.8R on 283 trades. The blind pick was the frozen setting every year. |
| Monte Carlo: 427 trades shuffled, and resampled, 10,000 times each at 0.25% risk | 95th-percentile worst drop under 12% | **Pass:** 7.7% shuffled, 8.7% resampled. Kill switch fires in 0.05% to 0.5% of runs. About 4 four-loss pauses a year. |
| Reported only: weaker edge, every trade cut to 2026’s average | none | 95th-percentile worst drop 13.6% to 17.0%; the kill switch would fire in 13% to 24% of runs. |
| Reported only: 0.5% and 1% risk | none | Kill switch fires in 21% to 26% of runs at 0.5%, and 97% to 99% at 1%. Stay at 0.25%. |

Source: [results/2026-12-20\_BTC\_TrendH4\_step7.md](https://github.com/rudolphkritzinger/TradingBot1.0/blob/main/results/2026-12-20_BTC_TrendH4_step7.md), plan written first, [PR 14](https://github.com/rudolphkritzinger/TradingBot1.0/pull/14). Uses only 2018 to 2025 trades; 2026 untouched. Not new tries.

## Step 8: Build

Done for BTC 22 Dec 2026: compiled with 0 errors, self-test 44 passed, all brake drills passed on demo (demo skeleton built 15 Dec 2026). The MQL5 bot is built as one shared core, with a settings profile and a strategy for each market. Build in this order:

1. **Shared core:** risk sizing, stops, loss caps, kill switch, order handling and logging. Test every kill switch trigger on demo before any strategy runs.
2. **Portfolio guard:** loss caps and trade limits count across all markets together.
3. **Settings profile per market:** trading hours, news pauses, normal spreads, contract size and swap times (see step 1).
4. **Strategy per market:** the entry and exit rules from step 5.

Done when the MQL5 bot makes the same trades as the Python test on the same data. Its input names match the risk profile tester's Send to MT5 settings.

**Done when** (checked per strategy track):

- Compiles in MetaEditor with 0 errors
- Self-test ends with 0 failed; every brake drill logged on demo
- A replay of the MQL5 rules takes the same trades as the backtest
- Open rule questions decided (for BTC: rollover hold or close)
- Bot-code PR merged with Rudolph’s OK

**Skeleton bot (15 Dec 2026, demo only):** [PR 6](https://github.com/rudolphkritzinger/TradingBot1.0/pull/6) adds `US500_Skeleton.mq5` with the shared core, the portfolio guard (every step 1 rule), a US500 profile and a swappable strategy slot. The strategy inside is the 30-min opening range breakout as a **placeholder with no tested edge**; it failed its backtest. The bot refuses to start unless the account is demo. It logs every trade and guard decision to CSV for the step 9 comparison. Setup and brake tests: `docs/skeleton-bot.md` in the repo.

- [ ] Rudolph: compile in MetaEditor (F7) and send any errors to Claude
- [ ] Rudolph: run the self-test script and the brake tests on demo (drill strategy)
- [ ] Check the MQL5 trades match the Python backtest on the same days (the "done when" above)

**BTC trend breakout bot (15 Dec 2026, demo only):** [PR 9](https://github.com/rudolphkritzinger/TradingBot1.0/pull/9) adds `BTC_TrendH4.mq5`. It runs the frozen v1b setting (20-bar breakout, 200-bar trend filter, 2 ATR first stop, 4 ATR trailing stop) on the same shared core and risk guard as the skeleton bot. Settings file: `config/profiles/BTC_trend.set`. Checked against the backtest: a replay of the bot's rules takes the same 427 of 427 trades when it copies the backtest's cautious entry-bar stop. Without that shortcut, the bot takes 404 of them and no others, because it can't be stopped out by prices from before its entry. Setup: `docs/btc-trend-bot.md`.

- [x] Rudolph: decide whether open BTC trades may be held through the daily rollover (the backtest held them; the rule says flat)
- [x] Rudolph: compile `BTC_TrendH4.mq5` (F7), run the self-test, attach to a BTCUSDm chart on demo with `BTC_trend.set`

## Step 9: Demo test

In progress since 22 Dec 2026 14:07 UTC (BTC trend bot on demo 492047911, $25,000, 1:100; see results/2026-12-22\_BTC\_TrendH4\_demo\_start.md). Run the bot on the Exness demo account with the confirmed risk limits. Log each test period in the risk profile tester (Log a real test). Done when Part A and Part B of the demo pass bar below both pass. Research does not wait for this step: the research pause ends as soon as the bot is running on demo.

### Demo pass bar (BTC trend bot)

First check the machine works (Part A, about a month), then check the results look like the backtest’s normal good and bad stretches (Part B, about 30 trades). A losing stretch alone is not a fail: even with a real edge, about 1 in 4 runs of 30 trades lose money ([range file](https://github.com/rudolphkritzinger/tradingbot1.0/blob/main/results/2026-12-20_BTC_TrendH4_demo_range.md)). R = the amount risked on one trade (0.25% of the account).

**Part A: machinery (about 4 weeks).** Passes when all are true:

1. Ran 4+ weeks on demo with no crash or unexplained stop; brake state kept after any restart.
2. Every demo trade matches the Python replay (same 4-hour bar, same side); any skipped backtest trade has a logged reason.
3. Real spread plus slippage per trade, and swap per night, are no worse than 1.5x the backtest’s.
4. The trailing stop moved every 4-hour bar and only tightened; no risk rule broken in the event log.
5. Brake drills logged before the bot started.

**Part B: results (first 30 demo trades, about 6 months).** Graded against 20,000 random 30-trade draws from the backtest ([range file](https://github.com/rudolphkritzinger/tradingbot1.0/blob/main/results/2026-12-20_BTC_TrendH4_demo_range.md)):

| Grade | Total R after 30 trades | Worst drop | Then |
| --- | --- | --- | --- |
| Green | -0.2R or better | 9.6R or less | Part B passed |
| Amber | -10.0R to -0.2R | 9.6R to 14.4R | Run to 60 trades, re-check |
| Red | worse than -10.0R | more than 14.4R | Stop the bot, find out why |

Any Part A failure counts as red. Detail and status: [STATUS.md](https://github.com/rudolphkritzinger/tradingbot1.0/blob/main/STATUS.md).

## Step 10: Small live test

Not started. Live money only after every item in the gate below is true. This is the only step that touches the live account.

**Done when** (checked per strategy track):

- Step 9 passed (Part A and Part B green)
- Live runs at the smallest size and half risk for the first 50 trades
- Live trades match the demo’s

### Gate to live money

All must be true before step 10:

1. Step 9 **Part A** (machinery) passed
2. Step 9 **Part B** (first 30 demo trades) graded **green**
3. Every demo trade matches what the backtest would have done
4. Live starts at the smallest size, at half the normal risk (**0.125%**), for the first 50 trades

### If we scale up 10 to 100x

Trading costs bite first, before the strategy itself breaks.

| What grows | What hurts first |
| --- | --- |
| Trade size | Worse fills, especially oil around news and Bitcoin on weekends |
| Running on a home PC | Power or internet cuts; move to a rented server (VPS) before live |
| More bots or markets | Several bots can lose on the same day; add an account-wide loss cap |
| More versions tested | More chance of a lucky fake result |

## Decision log

Newest first.

| Date | Decision | Why |
| --- | --- | --- |
| 2026-12-26 | Build the team bot on Bybit’s practice account and shelve the MT5 one. It is written in Python instead of MQL5. Bitcoin and ETH rules first, then the Bitcoin and ETH fees. Index dips only if new prices prove them; other coins’ fees stay out. Real money stays blocked until step 9 passes. | Rudolph asked for one bot with all the players for the most profit, on another platform if needed, and chose this plan on a card. The fees can’t be earned on Exness, and the MT5 bot would repeat trades the two demo bots already make. |
| 2026-12-26 | Write the team C demo bot now, while index dips still has its spec, full backtest and stress tests open (steps 5 to 7). Override of the soft block. Those tests run alongside the build. The bot code still needs Rudolph’s OK. | Rudolph asked for a bot for the winning team, to run beside the Bitcoin and ETH bots on a demo account. Team C is the only team that passed 2026. |
| 2026-12-26 | Test the four teams on 2026 now, once. It replaces the choice of 25 December to keep 2026 closed for them. 2026 stays closed for everything else. | Rudolph chose “Test on 2026 now” on the decision card. 2026 was the only fair test that could run before the paper race starts. |
| 2026-12-26 | Score the search method itself, and change it when it finds nothing (docs/search-scorecard.md). A change may touch where and how we look, never the check on unseen years. | Rudolph worried that the search would never find new teams. First change, from round 47: the old years are judged as one stretch, tested on made-up prices first. |
| 2026-12-26 | Let the paper race read 2026 prices to warm up, without scoring them. It then runs every month, with the first result on 6 February 2027. | Rudolph chose “Yes, warm up only” on the decision card. A cold start would waste most of 2027, and 2026 stays usable for a later check. |
| 2026-12-26 | Check once if owning all small US funds every January works on 2017 to 2025, although the round it came from was dropped. | Rudolph chose “Yes, check it once” on the decision card. The idea was found by looking afterwards, so only unseen years could judge it. |
| 2026-12-25 | Let the near-miss chooser (bot, hold or cash) take one exam on Bitcoin 2013 to March 2018, although it passed only 4 of 6 lines and the plan said to keep those prices sealed. | Rudolph chose it on a decision card. Claude recommended it: only unseen prices could settle the near miss, and it also tests the Bitcoin bot’s rules on five more years. |
| 2026-12-25 | Let the near-miss team of search round 6 take its one check on 2023 to 2025, although it keeps 47% of its growth without the Bitcoin bot and Claude’s limit was 50%. | Rudolph chose “Yes, check it once” on the decision card. The team met every line on strength, and how much leaning is fine is Rudolph’s choice. The change was written down before the check years were opened. |
| 2026-12-25 | Any platform is fine for new teams, not only Exness. The search focuses on teams that don’t lean too heavily on the Bitcoin bot. | Rudolph: “I am happy to move to a different platform that may have different stocks available. And yes I think focus on options that dont lean too heavily on my bot.” Claude chose the limits for “too heavily”: 0.60 or less with either coin bot, and at least half the growth left without it (docs/strategy-search.md). |
| 2026-12-25 | Keep 2026 locked for now. The team of five from search round 3 stays flagged for it, in case no better team turns up. The search goes on until there are 5 to 10 teams that do as well or better. | Rudolph: “Dont test on 2026 yet, keep this one flagged for testing if we don’t find a better team.” Claude had advised opening it now. Because more teams were asked for, a team round may lock up to 10 instead of 3, if the teams differ and luck is counted (docs/strategy-search.md). |
| 2026-12-25 | Don’t pause the search: carry on until there is an edge that beats the Bitcoin bot and simply holding, on Bitcoin or another instrument. Combining edges is allowed. The pass bar and the lock on 2026 prices don’t change. | Rudolph: “Search until you find an edge. Dont stop until you do.” Claude had advised a pause. Claude’s reading of “better”, fixed before round 3: sized to the same 20% worst drop, it grows at least 1.1 times as fast as the bot and faster than holding Bitcoin or the Nasdaq (docs/strategy-search.md). |
| 2026-12-25 | Refine the raw materials currency idea once, with more currencies and an unchanged rule and pass bar, before any more searching. | Rudolph chose “Refine it once” on the decision card. It was the best lead of two search rounds and had mainly failed by trading too rarely. |
| 2026-12-25 | Strategy search workflow made official: search widely, check the locked best once on sealed prices, race the survivors on new prices on paper, and combine edges that hold up into one bot where feasible. It starts after the test on other markets. Definitions are in Step 4. | Rudolph: “All the steps you mentioned should be part of our official workflow”, and edges that work, “even they are small, we should combine them into one bot where feasible”. Claude chose the numbers, such as 3 locked ideas a round and a race verdict at 100 trades (results/2026-12-25\_Shadow\_Race\_odds.md). |
| 2026-12-25 | Extreme (2.5%) risk profile approved for the Bitcoin bot, demo only, as the highest normal risk. Kill switch 60%, and the 3x trade-size limit stays. The running demo bot stays on Safe (0.25%). | Rudolph: “i want the highest normal risk to be 2.5%”, then tapped “Approve and merge”. In a sweep of 1% to 12% risk, 2.5% was the highest that passed the four rules set before the run. At 3% with a 5x limit, weak-edge growth was the same but twice as many runs fell by half: results/2026-12-24\_BTC\_risk\_limits\_sweep.md. |
| 2026-12-24 | Balanced (0.5%), Bold (1%) and Extra Bold (2%) risk profiles approved for the Bitcoin bot, demo only, each with its own caps and kill switch. The running demo bot stays on Safe (0.25%). Extra Bold stops at a 50% drop. | Rudolph: “I want bold and also extra bold, along with balanced”. They want bigger returns and accept bigger drops, and chose “Stop at a 50% drop” for Extra Bold over 40%. Claude advised Bold as the top setting. Limits and simulated drops: results/2026-12-24\_BTC\_risk\_profiles.md. |
| 2026-12-24 | Leave gold here for now. Gold into the weekend stays on the shelf as Potential, and gold’s 2026 prices stay locked for a better idea. | Rudolph chose it on the decision card, over running the once-only 2026 check (results/2026-12-24\_Gold\_round1.md). |
| 2026-12-24 | Dig into Tokyo payday dollars first, before bonds at month end. Claude measures the real Exness spread and writes a plan for the one refining round. Rudolph sees it before it runs, and 2026 stays locked. | Rudolph chose it on the decision card. It trades often enough to learn quickly, and Exness may not offer US bonds (results/2026-12-24\_Pattern\_round1.md). |
| 2026-12-24 | First round of the 17 pattern ideas: month-end rebalancing, US bonds at month end, Tokyo payday dollars, oil big days, oil on Thursdays and a profile per weekday. This unparks USOIL for research only. Rudolph sees each test plan before it runs. | Rudolph chose “My six” on the decision card. The three highest scores plus the oil theories, in three jobs that share price data (results/2026-12-24\_Pattern\_ideas.md). |
| 2026-12-24 | Merge the ETH demo bot (PR 43) and accept its open earlier steps. It runs the Bitcoin bot’s exact rules and risk limits on its own demo account. ETH has its own demo pass bar, written before the first trade (results/2026-12-24\_ETH\_TrendH4\_demo\_prep.md). | Override by Rudolph, who tapped “Yes, merge PR 43” after seeing the list. Open: the code is not compiled and the brake drills not run; the price check missed its bar (87.4% against 90%) and Exness’s real ETH costs are unknown; ETH alone missed three lines of the fixed bar; no year-by-year check for ETH; the Bitcoin bot’s Part A is not finished. Reason: it is demo only, at 0.25% risk, and only new demo trades can show if the edge is real. |
| 2026-12-24 | Combined plan for the months ahead: the Bitcoin demo bot runs unchanged at 0.25% risk; ETH joins the demo now, on its own demo account; Claude drafts bolder risk profiles; Bitcoin on Mondays and the US500 noise band each get their one round of refining. The demo pass bar, the live gate and the risk limits in force don’t change. | Rudolph: “You can combine plan A and B please.” Plan A was to prove the bot first and prepare the risk profiles; Plan B was to add ETH and test more ideas straight away. Known downside of B: bugs are harder to trace, and more winners will be luck. |
| 2026-12-23 | Refine the US500 gap fade held for days, the first idea to get its one refining round: 12 versions on 2005 to 2015, then one check of the pick on 2016 to 2023. | Rudolph agreed to start with this idea. Claude chose the versions, dates and random comparisons, and wrote them down before any run (results/plans/2026-12-23\_US500\_GapFade\_v2\_plan.md). Prices come from Oanda and the SPY fund, because Exness minute data starts in December 2023. |
| 2026-12-23 | Grade research ideas Drop, Potential or Candidate instead of pass or fail. Potential gets one round of refining; Candidate needs the strict bar on prices the version was not refined on. Tests of 4 years or more need three quarters of the years profitable. Definitions are in Step 6. | Rudolph asked if the bar was too strict for a first look and agreed to the three grades. Claude chose the numbers (80% of random, half of the neighbours, 30 trades, three quarters of the years) before opening the results files, though it already knew the headline results of several tests. |
| 2026-12-23 | Test a 3x Nasdaq fund held only above the Nasdaq’s 200-day average: 24 versions, judged as whole accounts with their own pass bar. Tests are no longer limited to what Exness offers. | Rudolph asked for a deep dive on the first three ideas in the non-Bitcoin report and to start testing them, and said Exness is not needed forever. Plan and pass bar written first (results/plans/2026-12-23\_Nasdaq3x\_Trend\_v1\_plan.md). |
| 2026-12-23 | Test the stock trend idea as written: small and mid-size US stocks at new highs with a wide trailing stop, 3 versions and 1 comparison, judged as whole accounts with their own pass bar. | Rudolph asked to start testing the first three ideas in the non-Bitcoin report. Plan and pass bar written first (results/plans/2026-12-23\_StockTrend\_v1\_plan.md). |
| 2026-12-23 | Park the VPIN breakout idea. Its frozen test is not run and stays on file. | Rudolph’s choice. VPIN added almost nothing to recent price wildness and volume, so a pass was unlikely. Tries stay at 412. |
| 2026-12-23 | Open a separate track for a Bitcoin breakout filtered by VPIN (how one-sided trading is). Research, data check and a frozen test plan first; no backtest and no bot code yet. The Bitcoin trend bot, its settings and its demo stay unchanged. | Rudolph’s idea and brief, from a 2026 paper on VPIN and Bitcoin price jumps. Plan: results/plans/2026-12-23\_BTC\_VPIN\_Breakout\_v1\_plan.md. |
| 2026-12-23 | Test holding Bitcoin in uptrends and switching to cash or the bot in downtrends: 18 versions, judged as whole accounts with their own pass bar. New tests count no overnight fee as the main case and show the recorded fee as a second case. | Rudolph’s idea, and Rudolph said the Exness account is swap-free. Exness can withdraw that, so both cases are shown. Rudolph was sent the plan but had not replied; Claude ran it as written (results/plans/2026-12-23\_BTC\_HoldSwitch\_v1\_plan.md). |
| 2026-12-23 | Look into an adaptive strategy in three steps: map when the trend bot wins and loses, find a “defender” that earns when it struggles, then backtest both side by side. No switching rule yet, and the Bitcoin bot on demo stays unchanged. | Rudolph’s idea, because some strategies suit some market conditions better. Rudolph approved the three steps; Claude chose the 24-version plan on that basis (results/plans/2026-12-23\_BTC\_Defender\_v1\_plan.md). |
| 2026-12-23 | Repair the high-scoring trend versions that failed: 15 new versions, each fixing a named reason for failing. Override: the earlier plans said no second round. The pass bar stayed the same, plus PF 1.2 on eight coins nobody had looked at. | Rudolph asked for it, to see if tweaks could make them pass and be more reliable (results/plans/2026-12-23\_Trend\_Repairs\_v3\_plan.md). |
| 2026-12-23 | One 2026 check of the frozen ETH version, on seven coins. Override: it had missed one line of the fixed bar (131 trades against 150, 2018 lost), so the plan did not allow the check. | Rudolph approved it on the decision card. It had held up on years and coins it wasn’t picked on, and more tests on old prices could not settle it (results/plans/2026-12-23\_ETH\_TrendH4\_v2\_2026\_check\_plan.md). |
| 2026-12-23 | Repeat the 40 ETH versions on Bitcoin. Override: the coins plan said rule tuning stops after stage 1 failed. The Bitcoin bot on demo stays unchanged. | Rudolph asked for it, to find a Bitcoin version with a high profit factor. Bitcoin’s 2026 prices are already used, so the final check for a passing version would be a new demo test (results/plans/2026-12-23\_BTC\_TrendH4\_v2\_plan.md). |
| 2026-12-23 | Deep dive on the ETH trend breakout and 40 new versions. Override: the coins plan said tuning stops after stage 1 failed. Still open for ETH: the missed data check, Exness’s real costs, and three lines of the fixed bar. | Rudolph asked for it, to see if the profit factor of 1.79 can go higher. Plan and pass bar written first (results/plans/2026-12-23\_ETH\_TrendH4\_v2\_plan.md). |
| 2026-12-23 | One home per fact: this doc holds the rules, specs and logs; STATUS.md holds the current step and to-do list; results files hold the numbers. The project map and dashboard are built from those, and a sync check flags anything that doesn’t match. | Rudolph: the project doc and the map must not drift apart. How it works: STATUS.md, section 4c. |
| 2026-12-23 | Stock picker Test 1 moved to Alpaca’s free data (2016 to 2025). It failed, so the stock picker track stops. | QuantConnect asked for a payment card. Rudolph opened the Alpaca account for version 2 of the plan, which says the picker must pass for the idea to continue. |
| 2026-12-23 | Stock picker Test 1 approved: Qullamaggie-style picks against random stocks, on QuantConnect’s free plan, starting with a trial run (step 0). | Rudolph approved the plan (results/plans/2026-12-23\_StockPicker\_Test1\_plan.md). If the picks can’t beat random stocks, no entry rule will save the strategy. |
| 2026-12-23 | Next focus is two tracks: improve the trend breakout with its trailing stop, and copy Qullamaggie’s strategy and stock picking. The BTC bot on demo stays unchanged. | Rudolph’s choice. |
| 2026-12-23 | Test the trend breakout on eight other coins before changing any rule. Override: carry on with Binance data although the data check missed its gate (87.4% matching trades, bar 90%). | Rudolph, choosing “Continue on Binance data”. The mismatch is mostly 2018 to 2020; since 2021, 94% of trades match (results/2026-12-23\_Coins\_data\_check.md). |
| 2026-12-22 | BTC trend bot started on the Exness demo (account 492047911) at 14:07 UTC. Step 9 begins, and the research pause ends. | Rudolph. All brake drills passed first (results/2026-12-22\_BTC\_TrendH4\_demo\_start.md). |
| 2026-12-22 | Demo balance topped up to $25,000 and leverage set to 1:100. | Rudolph. At $8,000 the smallest BTC trade would be skipped whenever volatility is high (it needed $4,000 to $23,000 over 90 days), so the demo would not match the backtest. 1:100 is the step 1 rule; the bot refused to trade at 1:200. |
| 2026-12-20 | BTC trend bot holds open trades through the daily rollover (InpRolloverFlatten=false). A BTC-only exception to the step 1 flat-at-rollover rule; no new entries in the rollover window. | Rudolph. The backtest held trades for days and already paid the real swap; closing every evening would be a different, untested strategy. |
| 2026-12-20 | Step 7 for the BTC trend bot: walk-forward and Monte Carlo will be run (separate thread) while the bot is compiled and set up on demo. Not an override. | Rudolph. Closes the soft-block gap in step 7 without delaying step 8. |
| 2026-12-20 | Live gate stays: step 9 Part A passed and Part B green (not 100 demo trades). PR 9 (BTC bot code) approved for merging. | Rudolph. 100 trades would take about 2 years at this bot’s trade rate. |
| 2026-12-20 | Step 9 demo pass bar for the BTC trend bot: Part A machinery (about 4 weeks: trades match the Python replay, costs no worse than 1.5x, brakes and logs work) and Part B results (first 30 trades graded green, amber or red against the backtest’s normal 30-trade range). Replaces the live gate’s 3 months and 100 trades, average-trade and worst-drop items. | Rudolph approved. At 50 to 60 trades a year, 100 trades would take about 2 years; 30 trades judged against the backtest’s range takes about 6 months. |
| 2026-12-20 | Research pause: no new strategy tests until the BTC trend bot runs on demo. The pause ends as soon as it runs on demo; research carries on during the demo test. | Rudolph: get the candidate running before adding ideas, but don’t wait 5 to 6 months for the demo result. |
| 2026-12-20 | Soft block per strategy: before a later step, Claude lists what is open in that strategy’s earlier steps and Rudolph confirms; any override and its reason go in this log. Hard block: nothing touches live until step 9 passes, no override. | Rudolph (suggestion 8): stop unfinished work piling up. Separate tracks so one bot’s demo test doesn’t freeze research. |
| 2026-12-20 | STATUS.md in the repo is read first in every chat; every number links to its source file; weekly Monday check-in; one open thread per job. | Rudolph approved the 18 Dec suggestions 1, 2, 5, 6 and 7. |
| 2026-12-20 | Research PRs (backtests, results, data, dashboard, docs) merge automatically once checks pass. Bot code, .set files and risk rules still need Rudolph’s OK. | Rudolph: “Going forward you can merge all research PR’s automatically.” |
| 2026-12-20 | Open to changing platform for small-cap stocks if that is more effective. Nothing switched or opened; a test comes first. | Rudolph. Exness lists no small caps. |
| 2026-12-15 | PRs 2 to 7 approved for merging, and the BTC trend breakout gets built on the skeleton bot, demo only. | Rudolph, after the 2026 check passed. |
| 2026-12-15 | Re-test the BTC trend breakout with the real swap; if it clears everything except 2022, run the 2026 check once. | Rudolph, an exception to the every-year-profitable line of the fixed bar. |
| 2026-12-14 | One fixed pass bar for every test: profit factor 1.2+ after costs, 150+ trades, profitable in 2024 and 2025 separately, worst drop 15R or less, beats 95% of random entries. Then 2026 once (profit factor 1.1+, no retuning after) and the demo forward test. Tries are still counted and reported, but no longer raise the bar. | Rudolph: judge each idea on its own merits. Unseen data filters out lucky passes better than a rising bar. Gap fade (best profit factor 1.10, worst drop 19R) fails this bar too. |
| 2026-12-14 | Claude proposes the full set of test variations and runs them all; moving sliders by hand is not a priority. | Rudolph, after seeing the 24 planned variations of the first test. |
| 2026-12-14 | Gap fade v1 approved as the second test: 24 logged variations, pass bar raised to profit factor 1.3 plus a double-cost and a neighbour check (see Step 4). Same data split and costs as ORB v1. | ORB v1 failed. Rudolph said go ahead; plan and pass bar written before any results were seen |
| 2026-12-14 | Opening range breakout v1 approved as the first test, with 24 logged variations and the pass bar in Step 2. Build on Dec 2023 to Dec 2025; hold back 2026 for one final test. Backtest costs: 0.60 per round trip plus 0.10 slippage per side. Steps 2 and 3 done. | Rudolph approved the plan; settings and pass bar fixed before any results were seen |
| 2026-12-14 | Code goes in the GitHub repo TradingBot1.0 | Version control from day one |
| 2026-12-14 | Focus on US500 strategies only; Bitcoin and USOIL parked until the workflow is proven. First candidates: opening range breakout and gap fade. | Prove the whole workflow on one market first (a simple first bot), then add markets |
| 2026-12-14 | Revised risk limits confirmed, including 0.25% risk per trade. Step 1 (ground rules) done. | Rudolph approved the revised proposal |
| 2026-12-14 | Risk limits revised (proposal): 0.25% risk, 1% daily cap across all markets, 3% weekly, 12% kill switch, 4-loss pause, news, weekend and rollover rules, per-market settings | The first draft's kill switch fired in about 60% of simulated years. Exness Standard stop-out is 0%, so the bot's own limits are the only protection. |
| 2026-12-14 | Add the S&P 500 (US500) as a third candidate market; research one market at a time | Busy market with clear daily rhythms and low trading costs |
| 2026-12-14 | Risk limits drafted, waiting for Rudolph | Step 1 closes when agreed |
| 2026-12-14 | Hard stops, loss caps and kill switch in every bot; no martingale or grid | Brent Trend Bot lost everything |
| 2026-12-14 | Demo only until step 9 passes | Protect real money |
| 2026-12-14 | Python for research, MQL5 for the bot | Fast testing, native MT5 trading |
| 2026-12-14 | Bitcoin and USOIL, intraday, MT5 on Exness, 10-step roadmap | Rudolph's chosen setup |

## Results log

Every test, pass or fail. Failed ideas stay here so we don't repeat them.

| Date | Idea | Result | Lesson |
| --- | --- | --- | --- |
| 2026-12-26 | Strategy search round 30: trading around forced rebalancing, results/2026-12-26\_Search\_Round30.md | Failed, graded Drop. Best team 0.69 for its risk, 0.76 after one refining round (1.0 needed) | One day late only 0.35 was left (0.50 needed). 2015 to March 2024 stays unopened |
| 2026-12-26 | Strategy search round 31: closed-end funds that sell too cheaply, results/2026-12-26\_Search\_Round31.md | Failed, graded Drop. December’s losers scored 0.64 for their risk, 0.67 after one refining round (0.70 needed) | Most of the gain came from two winters. 2017 to 2025 stays unopened |
| 2026-12-26 | Strategy search round 32: blank-cheque companies below their cash, results/2026-12-26\_Search\_Round32.md | Failed, graded Drop: 1.49 for its risk, owning all of them 1.55 | Nearly all profit came from the second half of 2020. 2021 to 2025 stays unopened. |
| 2026-12-26 | Strategy search round 33: preferred shares that fall behind their twins, results/2026-12-26\_Search\_Round33.md | Failed, graded Drop: 0.56 for its risk, 0.42 after one refining round (1.0 needed) | Earned in eight of nine years, but costs took a third or more. 2021 to 2025 stays unopened. |
| 2026-12-26 | Strategy search round 34: one team of the near misses, results/2026-12-26\_Search\_Round34.md | Failed, graded Drop: 0.84 for its risk (1.0 needed) | Three small edges combined, mostly carried by the second half of 2020. 2021 to 2025 stays unopened. |
| 2026-12-26 | Strategy search round 35: mispriced odds on a prediction market, results/2026-12-26\_Search\_Round35.md | Failed, graded Drop: all 20 versions lost after costs | Prices on Kalshi were about right, July 2021 to 2023. 2024 and 2025 stay unopened. |
| 2026-12-26 | Strategy search round 36: be the shop on a prediction market, results/2026-12-26\_Search\_Round36.md | Failed, graded Drop: all 15 versions lost | Even the kindest count of filled orders lost, July 2021 to 2023. 2024 and 2025 stay unopened. |
| 2026-12-26 | Strategy search round 37: funds with built-in leverage that bleed, results/2026-12-26\_Search\_Round37.md | Failed, graded Drop: 0.62 for its risk (1.0 needed) | Would need a borrowing fee of 2% a year or less. 2017 to 2025 stays unopened. |
| 2026-12-26 | Strategy search round 38: US companies that are suddenly busy, results/2026-12-26\_Search\_Round38.md | Failed, graded Drop: all 12 versions lost every year | At most 0.067% a trade before costs, against about 0.2% in costs. 2021 to 2025 stays unopened. |
| 2026-12-26 | Strategy search round 39: seasons in 48 futures markets, results/2026-12-26\_Search\_Round39.md | Failed, graded Drop: one team locked, 0.24 for its risk on the check (0.70 needed) | It scored 1.04 on 1990 to 2014. 2015 to March 2024 is now used for seasons. |
| 2026-12-26 | Strategy search round 40: news about the economy decides when to hold shares, results/2026-12-26\_Search\_Round40.md | Failed, graded Drop: at best 0.49 for its risk (0.70 needed) | Holding shares had 0.35. 2005 to August 2025 stays unopened. |
| 2026-12-26 | Strategy search round 41: good companies abroad against their markets, results/2026-12-26\_Search\_Round41.md | Failed, graded Drop: 0.19 for its risk at best among the main settings (0.70 to 1.0 needed) | Even without costs at most 0.39. 2013 to August 2025 stays unopened. |
| 2026-12-26 | The Bitcoin and ETH fee player by itself, with an emergency exit: hourly, 2020 to 23 November 2026 (seen before), and once on June to December 2019. results/2026-12-26\_Fee\_player\_v1.md | Passed all six lines. 10.5% a year on the money used, worst drop 1.4% of the account. Second half 5.1% a year against 4.5% for US Treasury bills. 2019 exam: +4.5% | Potential. The income is fading: 2.6% in 2025 and 0.6% in 2026, less than Treasury bills. It may join the Bybit bot on the practice account. |
| 2026-12-26 | Checks for the team C demo bot: index dips on 2000 to June 2018 (years it had never seen here), and one set of brakes for several players on one account. results/2026-12-26\_TeamC\_bot\_checks.md | Index dips failed, graded Drop: profit factor 1.197 as raced and 1.03 with our weekend rule (1.2 needed), 10 and 8 of 18 years profitable (14 needed). The brakes passed with the confirmed limits unchanged for the Bitcoin and ETH rules together. | Index dips earns over weekends, which our rules forbid. The team needs one open trade per coin, two at most: with one coin trade at a time growth falls from 10.5% to 6.5% a year. |
| 2026-12-26 | Retest of six ideas graded Potential, frozen rules, one exam each on unseen prices: opening range, bonds at month end, month-end laggard, gold into the weekend, quiet day, 200-day average. Rudolph asked for it. results/2026-12-26\_Retest\_potential.md | None passed, all graded Drop. Closest: the month-end laggard (PF 1.50) and bonds at month end (PF 1.24), which both missed only the line on good years (67% and 57%, 75% needed). | A Potential grade on seen years is weak evidence. The Bitcoin rules did so well on 2013 to March 2018 that luck explains it 2% of the time after counting 576 tries, but on 2021 to 2025 a random side does as well 15% of the time. |
| 2026-12-26 | Strategy search round 62: sell insurance on the S&P 500 the evening before interest rate decisions and jobs reports. 9 versions, 2010 to 2019. results/2026-12-26\_Search\_Round62.md | Failed, graded Drop. Best 0.18 for its risk, 0.70 needed. 2020 to 2025 stays unopened. | Buyers before news don’t overpay reliably. The search method was reviewed too: not getting better, third change from round 63 (docs/search-scorecard.md). |
| 2026-12-26 | Strategy search round 61: buy an option at every signal of the Bitcoin bot. 12 versions, March 2018 to 2021. results/2026-12-26\_Search\_Round61.md | Failed, graded Drop. Best 60.4% and 13.0% a year against the bot’s 77.6% and 38.5% at the same worst drop. Option prices of 2022 to 2025 stay unopened. | A stop is cheaper insurance than an option. |
| 2026-12-26 | Strategy search round 60: more of the S&P 500 in the weeks when companies may buy their own shares. 9 versions, 1995 to 2014. results/2026-12-26\_Search\_Round60.md | Failed, graded Drop. Best 0.06 for its risk, 0.70 needed. 2015 to 2025 stays unopened. | A rule everybody can read in a calendar is already in the price. |
| 2026-12-26 | Strategy search round 59: S&P 500 fund with bought options as insurance. 9 versions, February 2010 to 2019. results/2026-12-26\_Search\_Round59.md | Failed, graded Drop. At the same 20% worst drop the best version grew 13.7% a year, the fund alone 14.3%. 2020 to 2025 stays unopened. | A real floor costs about 4 to 5 points of growth a year. Holding less of the fund is cheaper, but gives no hard stop. |
| 2026-12-26 | Strategy search round 58: own bonds that others must sell, US home loans and swappable bonds against ordinary bond funds. 9 versions, September 2012 to 2019. results/2026-12-26\_Search\_Round58.md | Failed, graded Drop. Best 0.32 for its risk, 0.81 needed. 2020 to 2025 stays unopened. | The discount is too small once money is borrowed and the short side is paid for. Leave bets between bond funds alone. |
| 2026-12-26 | Strategy search round 57: staked ETH inside the funding-fee trade. 2 versions, February 2021 to 2025. results/2026-12-26\_Search\_Round57.md | Failed, graded Drop. Income in 2023 to 2025 rose from 8.8% to 11.4% a year, but the gain for the risk halved. On 10 October 2025 staked ETH traded at a fifth of its value for a moment. | Daily closes hide the worst hour. What backs a bet must not break on the same day the bet is under pressure. |
| 2026-12-26 | Strategy search round 56: buy companies thrown out of the S&P 500 and S&P 400, bet against new ones, or both. 463 changes, 9 versions, July 2016 to 2020. results/2026-12-26\_Search\_Round56.md | Failed, graded Drop. Every main setting lost in both halves. Companies thrown out were 4.2% behind small companies after half a year. 2021 to 2025 stays unopened. | Index changes are announced days before, so a late buyer gets no bargain. Leave single US companies alone. |
| 2026-12-26 | Strategy search round 55: a volume knob for the teams. All players stay on, sizes shift monthly by how wild they are and how they did lately. Six teams, three knobs, 9 settings, July 2020 to 2025, all years seen before. results/2026-12-26\_Search\_Round55.md | Failed, graded Drop. Growth of the middle team at the same worst drop, times the team as it is: less when wild 0.95 then 1.10, more when doing well 1.01 then 0.94, both 1.03 then 0.98 (1.1 needed in both periods). | How a player did lately says nothing about the coming month. The teams stay as they are. |
| 2026-12-26 | All teams side by side: the eight paper race runners on July 2020 to 2025 at the same 20% worst drop, plus team C without its fees. Years seen before; 2026 not read. results/2026-12-26\_Team\_ranking.md | No clear winner. Growth a year: team B + helper 65.0%, team A 58.0%, no coin bot 48.8%, team C 47.5% (without fees 40.0%), Bitcoin bot 24.2%. In 2026 only team C passed. | The order on old years didn’t hold in 2026. Team C has the best evidence for a demo bot. |
| 2026-12-26 | Strategy search round 54: bet against freshly launched US theme funds, hedged with the S&P 500 fund. Three players, 9 versions, 2017 to 2020. results/2026-12-26\_Search\_Round54.md | Failed, graded Drop. Young funds scored 0.52 for the risk in 2017 to 2018 and -0.66 in 2019 to 2020. 0 of 40 luck searches locked anything. 2021 to 2025 stays unopened. | Hype can last longer than our money. Nobody has to sell a theme fund, unlike a new coin. |
| 2026-12-26 | Strategy search round 53: ETH bot, funding fees and the new-coins helper beside the held Nasdaq fund and the Bitcoin bot. 8 versions, July 2020 to 2025, all years seen before. results/2026-12-26\_Search\_Round53.md | Passed on seen years, graded Potential: 7 of 8 versions met every line. All four earners beside the fund: 72.3% a year in 2023 to 2025 (worst drop 21.7%) against 45.1% with only the Bitcoin bot and 32.9% for the fund. Without the Bitcoin bot: 58.2%. | Earners that move separately add up. Only new prices can prove it, so it joins the paper race as the eighth runner. |
| 2026-12-26 | Strategy search round 52: three ways to improve the Nasdaq fund (Rudolph’s idea), results/2026-12-26\_Search\_Round52.md | Stepping aside in downtrends: 12.9% a year against 9.8% for holding on 2013 to 2025 at the same 20% worst drop, but a nearby setting fell behind holding, so it missed. Holding less in wild times added nothing | Stepping aside is a calmer ride for less money: 14.5% a year and a 22% worst drop, holding 18.1% and 36%. |
| 2026-12-26 | Strategy search round 51: improve on a strong fund (Rudolph’s idea), results/2026-12-26\_Search\_Round51.md | Timing the strongest funds missed its check on 2013 to 2025. The Nasdaq fund with the Bitcoin bot beside it passed on seen years: 45.4% a year in 2023 to 2025, the fund alone 33.0%, about the same worst drop | Don’t time a good fund, add a second earner beside it. It is Potential and runs in the paper race from 1 January 2027. |
| 2026-12-26 | Strategy search round 50: follow what the big investors report, results/2026-12-26\_Search\_Round50.md | Best team 0.47 for its risk on August 2016 to 2020 (1.05 needed). Nothing locked, 2021 to 2025 not opened | Nearly all the profit came from 2020. One good year is not an edge. |
| 2026-12-26 | Strategy search round 49: shares, bonds and oil that warn each other, results/2026-12-26\_Search\_Round49.md | 0.72 for its risk on 1990 to 2014, locked, then 0.01 on its one check of 2015 to March 2024 (0.70 needed) | Probably real once, then faded. 2020 was the worst year. |
| 2026-12-26 | The four teams on 2026, opened once with Rudolph’s yes, results/2026-12-26\_Four\_teams\_2026.md | Team C passed: 19.6% a year at a 20% worst drop, the Bitcoin bot 10.3%. Team A (9.3%), team B with the helper (8.9%) and the first team with the helper (6.8%) missed | All four made money while Bitcoin fell 30%. Team C is mostly the Bitcoin and ETH bots together, and one day brought 16%. |
| 2026-12-26 | Strategy search round 48: Bitcoin shares that open late to Bitcoin’s news, results/2026-12-26\_Search\_Round48.md | Failed, graded Drop: best player -0.41 and -0.72 for its risk after costs (0.98 needed over both stretches) | 27 shares of miners and coin exchanges. 2023 to 2025 was not downloaded. |
| 2026-12-26 | Strategy search round 47: a mix that predicts nothing, results/2026-12-26\_Search\_Round47.md | Failed, graded Drop: one mix locked, 32.4% a year on the check against 37.3% for holding | Both at a 20% worst drop, 2023 to 2025. It beat only 17% of random mixes of the same four things. |
| 2026-12-26 | Strategy search round 46: country funds while their own market sleeps, results/2026-12-26\_Search\_Round46.md | Failed, graded Drop: best 0.29 and -0.99 for its risk after costs (0.70 needed on both stretches) | Before costs 1.58 and 0.53. 2018 to 2025 was not downloaded. |
| 2026-12-26 | Strategy search round 45: coins measured in Bitcoin, results/2026-12-26\_Search\_Round45.md | Failed, graded Drop: three teams locked, -0.19 to 0.32 for their risk on the check (0.70 needed) | Every version earned on 2018 to 2022, and nothing was left on 2023 to 2025. |
| 2026-12-26 | Strategy search round 44: Bitcoin trades within one day, results/2026-12-26\_Search\_Round44.md | Failed, graded Drop: best team 0.02 and 0.62 for its risk on two old stretches (0.70 needed on both) | The best earned 0.1 to 0.2% a trade before costs, about what a trade costs. 2023 to 2025 stays unopened. |
| 2026-12-26 | Strategy search round 43: lending dollars to coin traders, results/2026-12-26\_Search\_Round43.md | Failed, graded Drop: at most 2.2% a year above treasury bills on 2020 to 2022 (3% needed) | After a 5% yearly charge for the exchange failing. The 36% loss of the 2016 hack cost more than three years of interest. 2023 to 2025 stays unopened. |
| 2026-12-26 | Small US funds every January: own all closed-end funds from mid-December to the end of January, one check on 2017 to 2025 that Rudolph agreed to. results/2026-12-26\_January\_funds.md | Missed, graded Drop: 0.50 for its risk (0.70 needed), 0.32 at double costs (0.50 needed) | December was still the best month to start, so the season is probably real but too small. |
| 2026-12-26 | Strategy search round 42: Bitcoin by money and mood in the wider world, results/2026-12-26\_Search\_Round42.md | Failed, graded Drop: one team locked, 33.2% a year on the check against 42.1% for holding | Both at a 20% worst drop, 2023 to 2025. Its timing was no better than random dates. |
| 2026-12-25 | Strategy search round 29: own Bitcoin or cash, going by the public records of its network. Four players, 12 versions, 2013 to March 2018 and April 2018 to 2022, then one check on 2023 to 2025. results/2026-12-25\_Search\_Round29.md | Failed, graded Drop. Two teams locked. On the check they grew 25.7% and 26.5% a year at a 20% worst drop, and holding Bitcoin 42.0%. | Their timing was no better than random dates. 2026 not used. |
| 2026-12-25 | Strategy search round 28: own what pays for waiting in 48 futures markets, six groups. Five players, 15 versions, 1990 to 2009, then one check on 2010 to March 2024. results/2026-12-25\_Search\_Round28.md | Failed, graded Drop. Three teams locked. The best had a gain for the risk of 1.23 before 2010 and 0.35 on the check, and 0.70 was needed. | The income faded after 2014. 2010 to March 2024 is used for these ideas. 2026 not used. |
| 2026-12-25 | Strategy search round 27: bet on the gap between linked raw materials, such as beans and soy oil, on 17 pairs. Four players, 12 versions, 1990 to 2009. results/2026-12-25\_Search\_Round27.md | Failed, graded Drop. The best main setting, time of year, had a gain for the risk of 0.21 after costs and 0.64 without, and 1.0 was needed. Betting that a gap closes lost even without costs. | 2010 to March 2024 stays unopened for these bets. 2026 not used. |
| 2026-12-25 | Strategy search round 26: own a raw material for one delivery month and sell it for another, in 21 markets. Five players, 15 versions, 1990 to 2009. results/2026-12-25\_Search\_Round26.md | Failed, graded Drop. All versions lost after costs. The best, owning the later month, had a gain for the risk of 0.72 without costs and -0.41 with, and 1.0 was needed. | 2010 to March 2024 stays unopened for these bets. 2026 not used. |
| 2026-12-25 | Strategy search round 25: what producers, big funds and small traders hold in 40 futures markets. Four players, 12 versions, 1990 to 2009. results/2026-12-25\_Search\_Round25.md | Failed, graded Drop. The best, taking over the producers’ risk, had a gain for the risk of 0.46 after costs and 0.73 without, and 1.0 was needed. | 2010 to March 2024 stays unopened for these ideas. 2026 not used. |
| 2026-12-25 | Strategy search round 24: US bond auctions. Sell before or own after each auction. Four players, 12 versions, 1990 to 2009. results/2026-12-25\_Search\_Round24.md | Failed, graded Drop. Own after the auction had a gain for the risk of 1.12 and was locked. On its one check, 2010 to March 2024, it had 0.22 and grew 1.0% a year, and 7.3% was needed. | The effect faded. What is left sits around month end, which the first team already uses. 2026 not used. |
| 2026-12-25 | Strategy search round 23: who is buying, not what the price did. Hurried buyers and large trades in hundreds of coins. Three players, 9 versions, July 2020 to 2022 and January 2018 to March 2020. results/2026-12-25\_Search\_Round23.md | Failed, graded Drop. The best main setting had a gain for the risk of 0.14 in 2020 to 2022, and 1.0 was needed. It lost in 2018 to March 2020. | The exam on two stretches of old prices is kept for coin ideas. 2023 to 2025 stays unopened for this kind. 2026 not used. |
| 2026-12-25 | Strategy search round 22: two prices for the same thing. Digital dollars, wrapped coins, twin shares, and the same coin on two futures markets. 15 versions, one refining round included. results/2026-12-25\_Search\_Round22.md | Failed, graded Drop. The same coin on two futures markets had a gain for the risk of 2.58 up to 2022 and -1.16 on its one check, 2023 to 2025. The bar was 0.70. | The fee difference dried up after 2022. 2023 to 2025 stays unopened for the other three players. 2026 not used. |
| 2026-12-25 | Strategy search round 21: government bonds and share indices of different countries against each other. Six players, 18 versions, 1990 to 2009. results/2026-12-25\_Search\_Round21.md | Failed, graded Drop. The best, strong against weak bonds, had a gain for the risk of 0.29 after costs and 0.51 without any costs, and 1.0 was needed. | Costs are a guess, but even without them it fails. 2010 to March 2024 stays unopened for these ideas. 2026 not used. |
| 2026-12-25 | Strategy search round 20: US companies at special moments: takeovers, share splits, reverse splits and new listings. Six players, 18 versions, July 2016 to 2020. results/2026-12-25\_Search\_Round20.md | Failed, graded Drop. The best, owning companies that are being taken over, grew 3.7% a year with a gain for the risk of 0.48, and 1.0 was needed. The bet against new listings lost 24.3% in 2020. | One player was corrected in the plan before a second run, with the same bar. 2021 to 2025 stays unopened for these ideas. 2026 not used. |
| 2026-12-25 | Strategy search round 19: own Bitcoin or ETH and sell the future that ends on a fixed date, on real traded prices from Deribit. Five players, 15 versions, 2020 to 2025. results/2026-12-25\_Search\_Round19.md | Failed, graded Drop. The best player grew 4.5% a year above cash with a 5.2% worst drop, but its gain for the risk was 0.63, and 1.0 was needed. Since 2022 it earned about 2.5% a year. | The same kind of income as the funding fees. The daily measurement was too harsh here, but the bar was not changed afterwards. September 2017 to 2019 stays unopened. 2026 not used. |
| 2026-12-25 | Strategy search round 18: following company news in US companies, with index funds against it. Bosses buying their own shares, and results days. Six players, 18 versions, July 2016 to 2020. results/2026-12-25\_Search\_Round18.md | Failed, graded Drop. The players earned between -2.0% and 3.8% a year before costs and stops, and lost between 4.2% and 11.0% a year after them. | Confirms the studies that made us set both ideas aside on 23 December. 2021 to 2025 stays unopened for company news. 2026 not used. |
| 2026-12-25 | Strategy search round 17: buying options on big moves of Bitcoin and ETH, on real traded prices from Deribit. Six players, 18 versions, September 2017 to 2021. results/2026-12-25\_Search\_Round17.md | Failed, graded Drop. Monthly options on a big rise grew 21.7% a year at a 20% worst drop, against 17.2% for holding the Nasdaq fund, but stayed ahead in only 54.8% of reshuffled histories, and 80% was needed. | Mostly another way of owning Bitcoin. 2022 to 2025 stays unopened for options. Also corrects the luck counts of rounds 14 to 16: round 14 is 10 of 40, not 0 of 40. 2026 not used. |
| 2026-12-25 | Strategy search round 16: selling options on Bitcoin and ETH with a limited loss, on real traded prices from Deribit. Six players, 18 versions, September 2017 to 2021. results/2026-12-25\_Search\_Round16.md | Failed, graded Drop. Five of six players lost money. The best, monthly crash insurance, earned 0.45 for the risk taken, and 1.0 was needed. | The price moved more than the buyers of options had paid for. 2022 to 2025 stays unopened for options. 2026 not used. |
| 2026-12-25 | Strategy search round 15: trends in hundreds of coins on Binance futures, removed coins included. Six players, 18 versions, April 2020 to 2022, then one locked team once on 2023 to 2025. results/2026-12-25\_Search\_Round15.md | Failed, graded Drop. The locked partner earned -0.04 for the risk taken in 2023 to 2025, and 0.70 was needed. Only 1 of 3 years made a profit. | Coin ideas picked only on 2020 to 2022 keep failing afterwards. The next rounds look for ideas with a longer or a different history. 2026 not used. |
| 2026-12-25 | Strategy search round 14: raw materials and currencies against each other. Seven players, 21 versions, 25 raw materials and 12 currencies as futures, 1990 to 2009, then one player once on 2010 to March 2024. results/2026-12-25\_Search\_Round14.md | Failed, graded Drop. Small gains before costs, almost none after. High against low interest currencies missed its check: 1.3% a year at a 20% worst drop, against 6.6% for holding the S&P 500 future. | Beating holding was an easy line in 1990 to 2009, so from now on a star also needs a gain for the risk taken of 0.70. The four runners of the paper race are locked in docs/paper-race.md. 2026 not used. |
| 2026-12-25 | Strategy search round 13: the helper of round 12 (new coins partner) joins eight teams written down in advance, no search. July 2020 to 2022 and 2023 to 2025, both already seen. results/2026-12-25\_Search\_Round13.md | Two passed, graded Potential: first team + helper and team B + helper grew 74.3% and 94.7% a year in 2023 to 2025 with the size fixed beforehand, against 37.9% for the bot. A team without a coin bot made 57.8% with a 12.5% worst drop, but missed the line on being nearly as fast as the first team. | Not proof, because all players were already seen in these years. Still four teams: the two passes replace their old versions. Four runners are followed on paper from 1 January 2027. 2026 not used. |
| 2026-12-25 | Strategy search round 12: bet against newly listed coins and other coin-against-coin ideas on Binance futures, removed coins included. Seven players, 21 versions, April 2020 to 2022, then one locked team once on 2023 to 2025. results/2026-12-25\_Search\_Round12.md | Passed as a partner for the Bitcoin bot, graded Potential: 0.98 for the risk taken (needed 0.7), and it moves with neither Bitcoin nor the bot (0.02). At a 20% worst drop it grew only 10.2% a year, against 42.7% for the bot, so it does not count towards the 5 to 10 teams. | It lost 20.9% and 19.4% in the last two quarters of 2025, so the edge may be fading. Together with the bot the swings get smaller, but the worst drop does not. It is followed on paper from 1 January 2027. 2026 not scored. |
| 2026-12-25 | Strategy search round 11: buy some of the 500 most traded US stocks and sell others short in equal amounts, dead companies included. Eight players, 24 versions, 2017 to 2020. results/2026-12-25\_Search\_Round11.md | Nothing locked, graded Drop. At a 20% worst drop the best team grew 3.4% a year above cash, against 18.2% for holding the Nasdaq fund. It paid 0.31 for its risk; a partner for the bot needed 1.0. | The hedge worked, but the patterns were too weak to pay for the trading. 2021 to 2025 stays sealed for this kind. 2026 not used. |
| 2026-12-25 | Strategy search round 10: each month hold the strongest of the 100 most traded US funds (sectors, countries, gold, bonds, styles), cash when they rise less than cash. 24 versions, April 2006 to 2015. results/2026-12-25\_Search\_Round10.md | Nothing locked, graded Drop. At a 20% worst drop the best version grew 1.8% a year above cash, against 3.5% for holding the Nasdaq fund and 1.8% for SPY. | Picking the strongest paid hardly better than picking at random (0.12 against 0.07 for the risk taken). The rule often bought near the top. 2016 to 2025 stays sealed for this rule. 2026 not used. |
| 2026-12-25 | Strategy search round 9: eight ways to sell insurance on the US stock market with a limited loss, 24 versions, 41 teams, real SPY option prices, 2010 to 2019. results/2026-12-25\_Search\_Round9.md | Nothing locked, graded Drop. At a 20% worst drop the best team grew 11.8% a year above cash, against 14.4% for holding the Nasdaq fund. Selling a month of insurance won 89% of 460 trades but grew only 4.5% a year. | Most of the income is ordinary stock market risk, and the insurance that limits the loss eats much of the premium. 2020 to 2025 stays sealed for SPY options. 2026 not used. |
| 2026-12-25 | The weekly learner’s one exam on Bitcoin, 2013 to March 2018, prices never scored before. The Bitcoin bot’s unchanged rules ran beside it as the yardstick. results/2026-12-25\_BTC\_Chooser\_v1.md | Missed all three lines, graded Drop: 42.0% a year at a 20% worst drop, against 99.5% for the bot alone and 68.5% for a fixed half and half. It beat 93.5% of random calendars (needed 95%). The bot’s own rules: 251 trades, PF 2.72, +207.6R, worst drop 8.4R, all 5 full years profitable, no overnight fee. | The learner held Bitcoin 70% of the time and took its deep falls. The bot’s rules worked on years they were not picked on, but the profit factor shrinks over time: 2.72, then 1.61, then 1.21 in 2026. New prices on the demo are still the proof that counts. 2013 to March 2018 is now used for trend ideas. |
| 2026-12-25 | Bot, hold or cash: a chooser that picks the Bitcoin bot, holding Bitcoin or cash every week or month. 7 rules in 2 rhythms, 14 versions, 2018 to 2025, plus a ceiling with perfect hindsight. results/2026-12-25\_BTC\_Chooser\_v1.md | 0 of 14 passed all six lines, so nothing was locked. Graded Potential for one version, a learner that decides weekly: 40.5% a year at a 20% worst drop against 32.4% for the bot alone. It missed two lines: its monthly version (31.4%) and ETH (20.0% against 23.8%). | A chooser must be right about half the time each week, or two times in three each month, to beat the bot. The simple rules did worse than leaving the bot on. The 2013 to March 2018 prices stay sealed unless Rudolph opens them. 2026 not used. |
| 2026-12-25 | Strategy search round 8: 1,008 teams of strong US company groups, industries, Fed decision days, month ends, bonds and gold, without coins. Picked on 1990 to 2012, one locked team checked once on 2013 to August 2025. results/2026-12-25\_Search\_Round8.md | Missed, graded Drop. At a 20% worst drop it grew 10.6% a year above cash on 1990 to 2012 (holding 1.9%), and 5.4% from 2013 (holding 9.8%). From July 2018 the Bitcoin bot grew 36.5% at the same drop, the team 4.8%. | The best kind of company swapped after 2012: the fastest-growing companies went from worst to better than the market. Fed days and month ends stopped paying. Trend rules on stocks only helped in long crashes. 2026 not used. |
| 2026-12-25 | Strategy search round 7: 99,302 teams with eight new players from US funds and at most one coin bot, July 2018 to 2022, then five locked teams once on 2023 to 2025. results/2026-12-25\_Search\_Round7.md | 0 of 5 passed. At a 20% worst drop they grew 52.2% to 79.2% a year on old prices, and 27.0% to 51.4% in 2023 to 2025, against 42.1% for the Bitcoin bot and 42.2% for holding Bitcoin. The closest one leaned too much on the ETH bot (0.81, limit 0.60) and beat the bot in 72% of reshuffled histories (needed 90%). | The newcomer in all five teams, near against far fear, earned nothing in the check years. The luck count (0 of 40) did not warn us again. More mixes on the same old prices are unlikely to help, so round 8 uses longer history. 2026 not used. |
| 2026-12-25 | Near-miss team of round 6, its one check on 2023 to 2025: Bitcoin bot, month-end bonds, bond trend, other coins’ fees, coins in uptrends, fear premium and five funds in uptrends. results/2026-12-25\_Search\_Round6.md | Missed 6 of 8 lines, graded Drop. It grew 20.1% a year at a 20% worst drop, against 42.1% for the Bitcoin bot and 42.2% for holding Bitcoin. Without its bot: 9.8%. | Bond trend lost money, the five funds added almost nothing and the coin fees shrank. The luck count (0 of 40) had not warned us, because it can’t see an edge that is fading. No second look. 2026 not used. |
| 2026-12-25 | Strategy search rounds 5 and 6: teams that lean less on the Bitcoin bot, with seven new players from US funds, July 2018 to 2022. Round 5: 7,176 teams without a coin bot. Round 6: 14,352 teams with exactly one. results/2026-12-25\_Search\_Round5.md and results/2026-12-25\_Search\_Round6.md | Nothing locked, so 2023 to 2025 was not opened. Best without a coin bot: 37.3% a year against 30.4% for the bot at the same drop, but it beat the bot in only 63% of reshuffled histories (needed 80%). With one coin bot: one near miss, 55.5% a year, which keeps 47% of its growth without the bot (needed 50%). | Teams without the bot move independently of it but are not strong enough yet. Most strong teams get their strength from a coin bot. How much leaning is fine is Rudolph’s choice, to be made before the check years are opened. 2026 not used. |
| 2026-12-25 | Strategy search round 4: 14 players, 957 teams of 3 to 5 with equal risk, July 2018 to 2022. Seven different teams were locked and checked once on 2023 to 2025. results/2026-12-25\_Search\_Round4.md | Three of seven passed, graded Potential. Best: Bitcoin bot, ETH bot, Nasdaq trend, Bitcoin and ETH fees, and coins in uptrends. With the size fixed beforehand it grew 60.0% a year with a 15.5% drop (team of five 61.6%, bot 37.9%). Luck locked a team in 2 of 40 repeat searches, never more than one. | Four teams so far, but all need the Bitcoin bot and funding fees, so they are close to one bet. No team without a coin bot reached the bar on old prices. 2023 to 2025 is now used up for teams of these players. 2026 not used. |
| 2026-12-25 | Strategy search round 3: teams of ideas and Bitcoin funding fees, 10 versions, July 2018 to 2022. One locked: the Bitcoin bot, Nasdaq trend, month-end bonds, weekend gold and funding fees with equal risk. Checked once on 2023 to 2025. results/2026-12-25\_Search\_Round3.md | The team passed every line, graded Potential. Growth a year at the same 20% worst drop: 44.6% against 32.5% for the bot on old prices, and 94.5% against 42.1% in the check (holding Bitcoin 42.2%). With the size fixed beforehand: 61.6% against 37.9%. Funding fees alone: 12% to 15% a year, also Potential. | Unrelated small edges do make a better team. Not proof yet: four of the five members were picked with 2023 to 2025 in view. The bot does most of the work, and without the fees, which Exness doesn’t offer, the team lost to the bot on old prices. Unscaled, holding Bitcoin still made more in 2023 to 2025. 2026 not used; it needs Rudolph’s yes. |
| 2026-12-25 | Raw materials currency idea, its one refining round: the same rule on nine more currency pairs, 12 versions, 2005 to 2022, assumed costs. Rudolph chose to refine it. results/2026-12-25\_Raw\_Materials\_v2.md | Failed, graded Drop: 0 of 12 versions qualified, so 2023 to 2025 was not opened. Closest: 761 trades, PF 1.16, +20.6R, beats 96% of random, but 42 trades a year (needed 50). On the new pairs alone PF was 0.72 to 1.06. | The good result of round 2 came mostly from the three currencies it was picked on. If the reason behind the idea were true, the other commodity currencies should have shown it too. No second round. 2026 not used. Tries so far: 576. |
| 2026-12-25 | Strategy search round 2: four ideas about late or forced reactions in 16 versions on indices, coins and currencies, prices up to 2022, assumed costs. One was locked (coins that follow Bitcoin late) and checked once on 2023 to 2025. results/2026-12-25\_Search\_Round2.md | The locked idea missed its check: 542 trades, PF 1.02 (needed 1.2), +1.2R, worst drop 9.4R, beats 91% of random (needed 95%), 1 of 3 years profitable. Three graded Potential: that one, buying indices after fear jumps (PF 1.12, later half loses) and commodity currencies that lag behind raw materials (PF up to 1.21, but 32 trades a year). One Drop. | Coins still follow Bitcoin late, but by less than a trade costs. Over both rounds luck alone would lock about one idea, and one is what we got. No round 3 for now. The raw materials idea is the best lead, and its 2023 to 2025 check is not used. 2026 not used. Tries so far: 564. |
| 2026-12-25 | Strategy search round 1: seven bounce and time-of-day ideas in 26 versions on indices, currencies, raw materials, coins and US stocks, prices up to 2022, assumed costs. results/2026-12-25\_Search\_Round1.md | 0 of 26 versions were good enough to lock, so 2023 to 2025 was not opened. One Potential, not worth a round: buying an index that closes near its low, 2,484 trades, PF 1.07, +30.6R, beats 99% of random, but it lost from 2014 on. Six Drop, best PF 0.66 to 0.96. | Costs ate three patterns that show up before costs. Coins do bounce after a crash, but the hard stop sells near the bottom, and we keep the stop. Round 2 looks for bigger moves per trade and ideas that survive a hard stop. 2026 not used. Tries so far: 548. |
| 2026-12-25 | The Bitcoin bot’s exact rules on 204 other markets in 21 groups (metals, energy, crops, indices, currencies, bonds, newer coins, 10 stock sectors), 2005 to 2025, plus 21 similar versions for the 3 groups that looked good up to 2022. Judged once on 2023 to 2025. Rudolph’s idea. results/2026-12-25\_Transfer\_v1.md | Failed, graded Drop: 0 of 21 groups passed. Closest: consumer discretionary stocks, buy only with a wide trailing stop: 248 trades, PF 1.23, but it beat only 70% of random (needed 95%) and 2 of 3 years were profitable. Health care stocks: PF 0.90. | The edge does not travel. Markets that were improving up to 2022 did no better afterwards than the rest: energy stocks went from PF 1.46 to 0.67. It is a small warning that part of the Bitcoin backtest may be luck; the demo decides. These markets’ 2023 to 2025 prices are now used for trend breakouts. 2026 not used. Tries so far: 522. |
| 2026-12-25 | Calm markets, the one 2026 check: the Bitcoin bot’s rules on 15 other coins, January to November 2026, calm trades against wild ones. Approved by Rudolph the same day. results/2026-12-25\_Calm\_2026\_check.md | Missed one of three checks, graded Drop. Calm trades averaged +0.09R (437 trades) and wild ones -0.16R (137). Calm was better on 10 of 15 coins (needed 10), but the gap beat only 74% of luck (needed 90%). | The direction held, but too weakly to bet 5% on. The bot keeps one risk level. A real effect would also miss in about half of single years, so this is a weak no, not proof that calm means nothing. The 2026 prices of these coins are now used for this question. Tries so far: 480. |
| 2026-12-25 | When is it safe to bet 5% on the Bitcoin bot? 20 signals known before a trade, tested on its 427 trades and on 6,765 trades of 16 other coins, then 198 ways to bet more in certain times and less in uncertain ones. Rudolph’s idea, with 2.5% as the highest normal bet. results/2026-12-25\_BTC\_Certainty\_Dial.md | No signal passed all six tests. Calm markets came closest: certain trades averaged +0.55R against -0.05R in wild markets, and it held on 15 of 16 coins, but it beat only 89% of luck on Bitcoin (needed 95%). 5% on every trade is never safe. 5% in the calmest tenth passes the safety rules only if the bet drops to 0.5% or less in wild markets and calm really matters; if not, 33% of runs lose half the account. | Betting less in wild markets helps more safely than betting more in calm ones. The signals that looked best on Bitcoin did nothing on other coins. About 65% of trades lose even in calm markets, so 5% stays dangerous. No bot change. 2026 not used. Tries so far: 480. |
| 2026-12-24 | Gold ideas, round 1: gold trend, Asia hours and London breakout got their one refining round on 2017 to 2025 and one check on unseen 2006 to 2016 prices; two new ideas (buy into the weekend, sell in Western hours) were scored on both periods. 20 versions, 16 new. No overnight fee. Rudolph asked for the gold tests. results/2026-12-24\_Gold\_round1.md | One Potential, four Drop. Gold into the weekend: 527 trades, PF 1.24, +28.1R, worst drop 12.4R, 8 of 11 years on 2006 to 2016; PF 1.32, 8 of 9 years on 2017 to 2025; score 67 of 100. Dropped on unseen prices: gold trend PF 0.97, Asia hours 0.89, London breakout 1.06 (needed 1.2). Selling in Western hours: PF 0.82 since 2017. | Repairs made gold trend look excellent on the practice years (PF 1.73), then it lost on unseen ones. Part of the weekend trade is simply gold rising: since 2017 other days made almost as much. 2026 not used. Tries so far: 480. |
| 2026-12-24 | Tokyo payday dollars v2, its one refining round: 4 versions on 2005 to 2021 (3 new), one picked (skip after a weekend, 1% stop) and checked once on Exness prices of 2022 to 2025. Rudolph approved the plan first. results/2026-12-24\_TokyoFix\_v2.md | Failed two checks, graded Drop. 243 trades, PF 1.19 (needed 1.2), +4.3R, worst drop 4.3R, 2 of 4 years profitable (needed 3). It beat 99.6% of runs on ordinary nights and 98.5% of coin flips. Score 48 of 100. | The pattern looks real but too thin after costs: selling one minute late cuts PF to 1.06. The original rules did better on the same prices (PF 1.26), but switching now would be picking the winner afterwards. 2026 not used. Tries so far: 464. |
| 2026-12-24 | Month end v1, US stocks and bonds: 6 versions on 1998 to 2015, two picked and checked once on 2016 to 2025. Rudolph approved the plan first. results/2026-12-24\_Pattern\_round1.md | Both graded Potential. US bonds, last 3 days of the month: 118 trades, PF 1.79, +13.6R, worst drop 3.9R, 9 of 10 years profitable, score 97 of 100. The laggard of stocks and bonds, last 5 days: 81 trades, PF 2.32, +17.0R, score 60 (capped under 100 trades). | The end of the month really is different, but it is one bet, not two. It holds weekends and needs a US bond market, not confirmed at Exness. 2026 not used. Tries so far: 461, with all three pattern tests. |
| 2026-12-24 | Tokyo payday dollars v1, dollar-yen: buy 9 hours before the 02:55 SA time rate on the 5th to the 30th, sell at the rate. 3 versions, 2005 to 2025. results/2026-12-24\_Pattern\_round1.md | Graded Potential, score 94 of 100. 2005 to 2017: 916 trades, PF 1.61, +99.3R, worst drop 10.4R, 12 of 13 years profitable. 2022 to 2025: 280 trades, PF 1.43, +20.1R, all 4 years profitable. It beat 100% of random nights in both. | Patterns with a forced buyer hold up best. The gain is thin (0.048% a trade in 2022 to 2025), so the real Exness spread decides. Still open: that spread, a rollover exception and the 2026 check. |
| 2026-12-24 | Oil weekdays v1: buying every Thursday, following big days, and a usual direction per weekday. 6 versions, 2005 to 2025. results/2026-12-24\_Pattern\_round1.md | All graded Drop, score 0. Thursdays: 1,089 trades, PF 0.96. Big days: PF 1.41 on 2005 to 2012, then 0.85 on 2013 to 2025. Weekday profile: PF 0.78, lost in all 16 years. | Thirteen strong Thursdays in 2026 were a short streak, not a rule. Shuffled weekday labels gave an equally good best day 86% of the time. |
| 2026-12-24 | Bitcoin Mondays v2, following the weekend move for 24 hours: 12 versions on Bitcoin (10 new), 2018 to 2025, one picked (only on the side of the 200-day average) and checked once on 16 other coins. No overnight fee. results/2026-12-24\_BTC\_Mondays\_v2.md | Failed, graded Drop: 392 weeks, PF 1.08 (needed 1.2), +1.8R, worst drop 3.4R, 5 of 8 years profitable (needed 6). It beat 93.8% of random directions and 72.7% of the same rule on other nights (needed 95%). The original rules lost 0.4R on the same coins (PF 0.99). | PF 1.57 on Bitcoin did not carry over, and Mondays are not special. Versions that only trade big weekend moves scored up to 4 on Bitcoin, on at most 45 trades, and that did not carry over either. 2026 not used. Tries so far: 446. |
| 2026-12-24 | US500 noise band v2, following unusually big moves within the day: 12 versions on 2005 to 2015, one picked (hold to the close, lively markets only, band width 2.0) and checked once on October 2016 to 13 December 2023. results/2026-12-24\_US500\_NoiseBand\_v2.md | Failed, graded Drop: 168 trades, PF 0.99 (needed 1.2), -0.6R, worst drop 14.8R, 3 of 7 years profitable. It beat 54% of the same trades on random days. For information, the original rules did better on the same years: 725 trades, PF 1.25, +65.8R, but 5 of 7 years profitable (needed 6). | The repairs fitted 2005 to 2015 (PF 1.74 there) and did not carry over. When versions are nearly tied, prefer the one with more trades. Rudolph decided on 24 December to keep the idea dropped, with no 2026 check of the original rules. 2026 not used. Tries so far: 436. |
| 2026-12-23 | US500 gap fade v2, held up to 5 days: 12 versions on 2005 to 2015, one picked (buy only) and checked once on October 2016 to 13 December 2023. No overnight fee. results/2026-12-23\_US500\_GapFade\_v2.md | Failed, graded Drop: 257 trades, PF 1.11 (needed 1.2), +12.6R, worst drop 13.1R, 4 of 7 years profitable. It beat only 43% of buying on random days. The original version lost 9.0R on the same years (PF 0.95). | The good result on 2024 and 2025 did not hold on older years, and the gap adds nothing over simply buying. Selling gaps up lost in every version. Free minute prices back to 2005 are now on file for other US500 ideas. 2026 not used. Tries so far: 424. |
| 2026-12-23 | Past tests graded again as Drop, Potential or Candidate, from saved results plus two missing luck comparisons. results/2026-12-23\_Three\_Grades\_regrade.md | 0 Candidate, 12 Potential, 12 Drop. The Bitcoin demo bot is Potential: on 2021 to 2025, the years its settings were not picked on, it beat 77.5% of random directions (needs 95%) and made +69.8R against +72.6R for always buying. | The first look now lets half of the ideas through, so unseen prices do the real filtering. After the gap fade, Bitcoin’s Monday follow-through is next in line (409 trades, PF 1.29, beats 100% of random). The demo carries on unchanged. 2026 not used. Tries so far: 412 (no new settings). |
| 2026-12-23 | Trend following across many markets: 3 published rules on 18 and 28 markets (metals, energy, indices, currencies, bonds, crops), 6 versions, daily futures prices, 2000 to 2023, after costs. results/2026-12-23\_MultiMarketTrend\_v1.md | Failed: 0 of 6 passed. Best: fast breakout on 28 markets, 2,433 trades, PF 1.26, 2.3% a year at a 12% worst drop (needed 4%). Sharpe 0.80 in 2000 to 2011, but 0.14 in 2012 to 2023 (needed 0.3). | The edge was real (it beat 98.3% of random dates) but has paid almost nothing since 2012, and overnight fees would turn that into a loss. Futures contracts are also too big for a $25,000 account at 0.25% risk. Prices after March 2024 not used. No tuning. Counted apart from the 412 tries: 6 versions. |
| 2026-12-23 | 3x Nasdaq fund only above the Nasdaq’s 200-day average, otherwise cash: 24 versions, October 1986 to 2025. The fund’s prices before 2010 are simulated. results/2026-12-23\_Nasdaq3x\_Trend\_v1.md | Failed: 5 of 8 checks. 19.9% a year against 14.7% for the plain Nasdaq, but a worst drop of 88.1% against 82.9%. Return for risk 0.23; the same rule without leverage: 0.32. | The average helps, the leverage doesn’t pay for its risk: none of the 24 versions beat the unleveraged rule. The average reacts too late in sudden crashes and flips too often in long ones. No second round on these prices. 2026 not used. Counted apart from the 412 tries: 24 versions. |
| 2026-12-23 | Stock trend v1: small and mid-size US stocks at 252-day highs, trailing stop of 10 daily ranges, 25 places, 2017 to 2025, 1,000 accounts per version. results/2026-12-23\_StockTrend\_v1.md | Failed: 0 of 3 passed. The best version made 87.6% against 104.7% for the small-company fund IWM, and beat only 17% of random accounts with the same stops. | A new high adds almost nothing to picking a stock, and after a crash it picks the calm stocks that rebound least. Costs were not the reason. No tuning on these prices. 2026 not used. Counted apart from the 412 tries: 4 versions. |
| 2026-12-23 | VPIN feasibility study, not a strategy test: can Binance data rebuild VPIN, does it line up with Exness, and does it come before bigger Bitcoin moves? April 2020 to 2022. results/2026-12-23\_BTC\_VPIN\_feasibility.md | Data works, and moves are about 30 to 70 times the cost. But VPIN adds almost nothing to recent wildness and volume when predicting how wild the next 8 hours get (0.6847 without it, 0.6848 with it; 1 = perfect). | High VPIN mostly means the market is already wild. A VPIN filter must beat a plain wildness filter. No new tries: no strategy was run. |
| 2026-12-23 | Hold Bitcoin in uptrends, switch in downtrends: 18 versions, March 2018 to 2025, holding 20% of the account, no overnight fee. results/2026-12-23\_BTC\_HoldSwitch\_v1.md | Failed: 5 of 6 checks. Picked: hold above the 100-day average, bot’s sells below it. +129.0%, worst drop 9.5%, return for risk 1.19. Always holding: 0.43. The demo bot alone: 1.55, and the pick needed 1.71. | Selling below the average cuts the worst drop by more than half, but the bot alone gives more for its risk. The result halves with a 200-day average, and 42 of 53 holds lost money. No second round on these prices. 2026 not used. Counted apart from the 412 tries: 18 versions. |
| 2026-12-23 | Defender for the Bitcoin trend bot: 24 versions that bet on failed breakouts or stretched prices coming back, 4-hour bars, 2018 to 2025, then the best one next to the bot at half risk each. results/2026-12-23\_BTC\_Defender\_v1.md | Failed: 0 of 24 passed and 23 lost money. Best: 341 trades, PF 1.07, +15.7R, worst drop 28.4R. Side by side: +82.5R with a worst drop of 10.4R, against +149.3R and 12.2R for the bot alone at full risk. | All 24 earned in the bot’s losing months but lost in the others, and those months are only known afterwards. The bot earns most when the market is quiet at entry (+143.6R) and almost nothing when it is wild (+5.8R), so don’t switch it off in sideways markets (results/2026-12-23\_BTC\_Condition\_Map.md). 2026 not used. Tries so far: 412. |
| 2026-12-23 | Trend repairs: 15 new versions on Bitcoin and ETH together, half the risk on each, 2018 to 2025. Repairs: two coins, half-size shorts or a 200-day average, and selling half at +3R. results/2026-12-23\_Trend\_Repairs\_v3.md | Failed: no repaired version is better and clears the bar. The Bitcoin bot’s own rules on both coins cleared the fixed bar: 833 trades, PF 1.69, +163.1R, worst drop 13.2R, every year profitable. | On eight coins nobody had looked at, the current rules barely broke even (PF 1.08), so the edge is not general. Trend repairs stop, and new demo trades are the only clean evidence. 2026 not used. Tries so far: 388. |
| 2026-12-23 | One check of the frozen ETH version on 2026 prices: ETH, XRP, TRX, ADA, ETC, NEO, BNB, January to November, Binance prices, assumed costs. results/2026-12-23\_ETH\_TrendH4\_v2\_2026\_check.md | Failed: 133 trades, PF 0.99, -1.2R. It needed a total above 0 and PF 1.1. | The high score on 2018 to 2025 (PF 2.86) did not carry over. Six of the seven coins fell 36% to 56%. The version is dropped and trend tuning ends. These coins’ 2026 prices are now used. Tries so far: 373 (no new settings). |
| 2026-12-23 | Bitcoin trend breakout: the same 40 versions, 2018 to 2025, Exness prices and real costs. Pick: 30-bar breakout, 6 ATR trailing stop, enter after the close, longs only. results/2026-12-23\_BTC\_TrendH4\_v2.md | Failed: PF 3.26 against 1.61 and better on 8 of 8 other markets, but 119 trades (needs 150), 2022 lost 7.5R, and less total profit on unseen years (+60.0R against +69.8R). | Buying at random times with the same exits already gives PF 2.00, so much of the score is Bitcoin’s rise. Longs only and a wider trailing stop led on both coins. No new Bitcoin version. 2026 not used. Tries so far: 373. |
| 2026-12-23 | ETH trend breakout: 40 new versions of the BTC rules, 2018 to 2025, Binance prices, assumed costs. Pick: 30-bar breakout, 6 ATR trailing stop, longs only. results/2026-12-23\_ETH\_TrendH4\_v2.md | Failed the bar, near miss: PF 2.86 against 1.79, better on unseen years (2.03 against 1.38) and on 8 of 8 other markets, but 131 trades (needs 150) and 2018 lost 3.3R. | Longs only and a wider trailing stop helped most. It makes less in total (+154.8R against +176.8R) with a smaller worst drop (10.8R against 19.6R). Current rules stay. 2026 not used. Tries so far: 333. |
| 2026-12-23 | Stock picker Test 1: the 20 strongest US stocks each month against 1,000 random portfolios, July 2016 to 2025, Alpaca data including failed stocks, after costs. 3 versions. results/2026-12-23\_StockPicker\_Test1.md | Failed: the strongest stocks lost 90% and beat 0% of random portfolios. With a quiet pause: -1.3%, beat 55%. With a clean chart too: -9.9%, beat 14%. | Buying the biggest risers and holding a month often buys the top of a spike. Entries and stops were not tested. Tries so far: 293, with these 3 versions counted apart. |
| 2026-12-23 | BTC trend breakout rules, unchanged, on eight other coins (ETH, EOS, XRP, TRX, ADA, ETC, NEO, BNB), 2018 to 2025, Binance prices, assumed costs. Fixed bar plus 5 of 8 coins at PF 1.2. results/2026-12-23\_Coins\_TrendH4\_stage1.md | Failed: PF 1.30, +72.9R, beat 99.6% of random and 5 of 8 coins reached PF 1.2, but 2023 lost 5.5R and the worst drop was 16.3R (limit 15R). | The pattern is not only Bitcoin, but it faded: PF 1.66 in 2018 to 2021, 1.04 in 2022 to 2025. The 23 planned rule changes are cancelled; the BTC demo decides. 2026 not used. Tries so far: 293. |
| 2026-12-22 | BTC H4 trend bot, step 8 checks on the Exness demo: compile, TB\_SelfTest, brake drills (plumbing, leverage guard, news pause, daily cap, kill switch). results/2026-12-22\_BTC\_TrendH4\_demo\_start.md, PR 16 | Passed: 0 compile errors, self-test 44 passed, 0 failed; every brake blocked or closed a demo trade as designed. Drills cost 0.24% of the account. Real strategy started 22 Dec 14:07 UTC. | The bot only trades with its own Allow Algo Trading box ticked, at 1:100 leverage and outside news pauses. Step 9 (demo forward test) starts now. Not a new try (285). |
| 2026-12-20 | Step 7 for the BTC H4 trend bot: walk-forward (rolling 3-year pick from the same 18 settings, 2021-2025 unseen) and Monte Carlo (427 trades, 10,000 shuffles and resamples, 0.25% risk). PR 14 | Passed both. Walk-forward: 4 of 5 unseen years profitable, PF 1.42, +69.8R. Monte Carlo: 95th-percentile worst drop 7.7% to 8.7%, under the 12% kill switch. | The setting is not a lucky pick: chosen blind, the same one won every window. If the edge shrinks to 2026’s level, the kill switch could fire (13% to 24% of runs), so the demo test still decides. Re-check, not new tries (285). |
| 2026-12-15 | MQL5 rules of the BTC trend bot replayed against the backtest. results/2026-12-15\_BTC\_TrendH4\_mql5\_check.md | Passed: the same 427 of 427 trades with the backtest’s entry-bar shortcut; 404 without it, and no others. | The bot trades the tested rules. A check, not a new try. |
| 2026-12-15 | BTC H4 trend breakout v1b with real swap (long 10.47 USD per night, short 0), then the formal 2026 hold-out on frozen settings: 20 bars, trail 4 ATR, 200-bar filter. PR 7 | In-sample PF 1.61, 427 trades, +149R, DD 12.2R, only 2022 lost (-2.8R). 2026 hold-out PASSED: 62 trades, PF 1.21, +8.2R, DD 9.6R. | First idea to survive the hold-out. Small 2026 sample, so the demo forward test decides. Rudolph approved this path on 15 Dec despite the every-year rule. 2026 is now used for this strategy. |
| 2026-12-15 | Niche ideas v1: 11 tests, 134 settings (BTC and gold trend H4, gold Asia drift, index dip-buy, BTC Monday Asia open, turn of month, narrow-range breakout, gold London breakout, BTC evening hours, CME gap, US500 noise-area momentum). Estimated swap and spread. Fixed bar. PR 7 | Failed: 0 of 134 passed. Closest: BTC H4 trend breakout, 20 bars, trail 4 ATR, 200-bar filter: 427 trades, PF 1.51, +129R, DD 12.7R, beats 100% random, but 2022 lost 5.5R. | Slow trend following on BTC is the first idea to come close on 8 years of data. Gold breakouts and session ideas lose to costs. Hold-out on the BTC near miss awaits Rudolph's decision; 2026 not used. Tries so far: 285 (first logged as 134 settings and 286 tries, an adding-up mistake; see STATUS.md). |
| 2026-12-15 | US500 ideas 1-4 with multi-day holds v1: 32 settings (4 ideas, middle entry each x hold 1/2/3/5 sessions x original or 1.0 ATR stop), Friday and holiday forced exits, swap estimated at 0.02% per night, Dec 2023 to Dec 2025. Fixed bar plus always-long drift check. PR 5 | **Failed:** 0 of 32 passed, 23 of 32 lost money, none beat 95% of random. Closest: gap fade, hold 5 days, 1.0 ATR stop: 101 trades, profit factor 1.42, +22.2R, beat 90% of random, only +0.6R above always long. | Longer holds alone don't create an edge. Intraday stops are too tight for multi-day trades. Gap fade multi-day is a lead to check on fresh data only (US500 before Dec 2023), not to tune. 2026 not used. Tries so far: 152. |
| 2026-12-14 | US500 overnight range test v1: 24 planned settings (fade or break x touch or confirm x stop 0.10/0.20 ATR x target 1R/2R/none), first test of the overnight high or low 9:45-12:59, Dec 2023 to Dec 2025, costs 0.60 + 0.10 slippage. Fixed pass bar. PR 5 | **Failed:** 0 of 24 passed, 21 of 24 lost money. Best: break, confirm, stop 0.10 ATR, no target: 157 trades, profit factor 1.07, +9.3R, 2025 only +0.2R. | The overnight high and low did not act as walls on the US500 CFD in 2024-25: fading them lost badly. Breaks only broke even. 2026 not used. Tries so far: 120. Next: review why five ideas failed. |
| 2026-12-14 | US500 opening drive pullback v1: 24 planned settings (drive 0.10/0.20 ATR x pullback 0.33/0.50/0.62 x stop at open or 0.15 ATR x target-by-12:00 or hold to 15:59), Dec 2023 to Dec 2025, costs 0.60 + 0.10 slippage. Fixed pass bar. PR 5 | **Failed:** 0 of 24 passed, 23 of 24 lost money. Best: drive 0.20 ATR, pullback 0.50, stop 0.15 ATR, no target: 104 trades, profit factor 1.00. 21 of 24 did worse than the average random entry. | Pullbacks after a strong first half hour usually kept going on the US500 CFD in 2024-25. With the last-30-min result, the morning move gave no useful direction for later. Not flipped into a fade test (that would be picking a rule after seeing results). 2026 not used. Tries so far: 96. |
| 2026-12-14 | US500 first 30 min predicts last 30 min v1: 24 planned settings (4 signals x size filter x stop 0.10/0.20/0.30 ATR), enter 15:30, exit 15:59 New York, Dec 2023 to Dec 2025, costs 0.60 + 0.10 slippage. First test under the fixed pass bar. PR 5 | **Failed:** 0 of 24 passed, 20 of 24 lost money. Best: both signals agree, big moves only, stop 0.10 ATR: 64 trades, profit factor 1.08, +3.5R, beat 80% of random directions. | The morning predicted the last half hour on only about 51% of days before costs: no edge on the US500 CFD in 2024-25. No further tuning (flipping the direction now would be fitting to noise). 2026 not used. Tries so far: 72. |
| 2026-12-14 | US500 gap fade v1: 24 planned settings (gap 0.10/0.25/0.40 x ATR, enter 9:45 or on confirmation, full or half gap target, stop at the opening extreme or fixed), Dec 2023 to Dec 2025, costs 0.60 + 0.10 slippage. PR 4 | Failed: 0 of 24 passed, 17 of 24 lost money. Best: gap 0.10 ATR, enter 9:45, full fill, stop at the opening extreme: 324 trades, profit factor 1.10, +22R, but worst drop 19R, beat only 90% of random entries, and lost money at double costs. | Overnight gaps on the US500 CFD don't fade reliably after 9:45. Waiting for the fade to start lost money in all 12 settings; half-gap targets were worse than full. No further tuning. 2026 not used. Tries so far: 48. |
| 2026-12-14 | US500 opening range breakout v1: 24 planned settings (box 5/15/30 min, target 1R/1.5R/2R/time exit, stop at the other side or the middle), Dec 2023 to Dec 2025, costs 0.60 + 0.10 slippage. [PR 2](https://github.com/rudolphkritzinger/TradingBot1.0/pull/2) | **Failed:** 0 of 24 passed. Best: 30-min box, time exit, stop at the other side, profit factor 1.16, +23R, but only +1.0R in 2025. All 5- and 15-min box settings lost money in 2024. | Longer boxes do better, but the edge is too small to survive costs. No further tuning, to avoid overfitting. Next: gap fade. 2026 was not used by this test. Claude ran one 2026 check while building the stress tester (30-min box, profit factor 0.97). |
| Before Dec 2026 | Brent Trend Bot (martingale grid, no stop-loss) on oil | **Failed:** account wiped in every test | One long move against the grid wipes the account. Always use hard stops. |
