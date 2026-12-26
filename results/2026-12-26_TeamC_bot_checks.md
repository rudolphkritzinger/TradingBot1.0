# Team C's demo bot: index dips failed, the shared brakes passed

**Update, later the same day:** Rudolph chose a bot on Bybit instead. The MT5 bot of parts 3 and 4 is shelved and not merged; its code and settings are in [PR 136](https://github.com/rudolphkritzinger/tradingbot1.0/pull/136), and `backtests/team_c_bot_check.py` needs them to run.

26 December 2026, on Rudolph's request for a team C demo bot. [Plan and bars](plans/2026-12-26_IndexDips_v2_and_TeamC_guard_plan.md), written before the runs · scripts `backtests/index_dips_v2.py`,
`backtests/team_guard_sim.py` · numbers: [index dips](2026-12-26_IndexDips_v2.json), [brakes](2026-12-26_TeamC_guard.json). 2026 prices were not read.

## In plain words
Buying the index after a small fall looked fine on the years it was found on. On 18 older years, it did little better than buying on any other day. With our own rule of
nothing open over a weekend, it earned almost nothing. So index dips should not go into the bot. Without it and without the fees, team C is the Bitcoin rules
plus the ETH rules on one account, and your confirmed safety limits fit that team without any change.

## Part 1. Index dips on 2000 to June 2018
Nasdaq 100 and S&P 500 together, after costs. R is the amount risked on one trade.

| Line | Needed | A: as raced, may stay open over weekends | B: as our rules allow it |
|---|---|---|---|
| Won for every 1 lost (profit factor) | 1.2 | 1.197, **missed** | 1.03, **missed** |
| Trades | 150 | 523 | 542 |
| Profitable years | 14 of 18 | 10 of 18, **missed** | 8 of 18, **missed** |
| Worst drop | 15R or less | 11.1R | 16.4R, **missed** |
| Beats random days | 95% | 87%, **missed** | 65%, **missed** |
| Profit factor at double costs | above 1.0 | 1.11 | 0.95, **missed** |
| Neighbouring settings that earn | 6 of 8 | 8 of 8 | 6 of 8 |
| 95% of reshuffled drops, at 0.25% risk | below 12% | 5.3% | 7.8% |
| **Verdict** | | **Failed** (3 lines) | **Failed** (5 lines) |

- **The weekend is where it earns.** Leaving on Friday cuts the total from +29.8R to +4.6R.
- **The good years were the ones it was found on.** On 5-minute prices A made a profit factor of 1.35 from July 2018 to 2025, and 0.93 from 2016 to June 2018. B on the bot's exact clock: 1.14 and 0.93.
- A came very close on profit factor. That doesn't rescue it: a random pick of days did as well in 13 of 100 tries.
- **Grade: Drop.** It was Potential, and this was its one round on unseen years. The locked team C keeps it in the paper race, because runners don't change.

## Part 2. One set of brakes for the team
10,000 random three-year stretches in blocks of eight calendar weeks, 2018 to 2025, no overnight fee, every trade at 0.25% risk. Brakes: 1% a day, 3% a week, kill switch 12%, all counted over the whole
account, and a pause for the day after 4 losses in a row per player.

| | Growth a year, middle | Worst drop, 95% stay below | Kill switch fires | The same with an edge one third as strong |
|---|---|---|---|---|
| Bitcoin rules alone | 4.7% | 6.3% | 0% | 1.6%, drop 8.0%, kill 0.2% |
| **Bitcoin + ETH rules** | **10.5%** | **8.6%** | **0.25%** | 3.3%, drop 11.5%, kill 3.9% |
| Bitcoin + ETH + index dips A | 10.8% | 8.0% | 0.06% | 3.5%, drop 11.1%, kill 2.9% |
| Bitcoin + ETH + index dips B | 10.1% | 8.5% | 0.12% | 3.1%, drop 11.8%, kill 4.4% |

- **The confirmed limits are good enough unchanged.** The two caps cost nothing measurable for the coins (5% allowed), and the kill switch stays under its lines (1%, and 10% with the weak edge).
- **One limit has to give:** the step 1 rule allows one open trade over Bitcoin and US500, and the ETH bot counts ETH there too. With only one coin trade at a time, growth falls from 10.5% to 6.5% a year. The team needs one trade
  per coin, two at most.
- **Index dips would add about 0.3 points a year** even on the years it liked best. The team doesn't miss it.

## Part 3. The bot's real code on old prices
MetaTrader can't run here, so `backtests/mql5_shim/` translates the bot's own code into a program and plays the broker, tick by tick. Script `backtests/team_c_bot_check.py`, bars written in it before the first full run,
[numbers](2026-12-26_TeamC_bot_replay.json). April 2018 to 2025. **Passed.**

| | Bitcoin | ETH |
|---|---|---|
| Trades the rules should take | 403 | 389 |
| The bot took the same ones (95% needed) | 398, 98.8% | 384, 98.7% |
| Extra trades (5% allowed) | 12 | 8 |
| Trades both coins together cost, compared with each alone | 8 | 4 |
| Most risked on one trade | 0.25% | 0.25% |
| Trades without a stop | 0 | 0 |

- **The brakes were pushed on purpose, and all did their job:** refuses a live account, the Bitcoin bot's account and the ETH bot's account; refuses high leverage; waits when the news calendar is down or news is due;
  daily cap and kill switch close both coins; four losses pause only the coin that lost.
- **The two running designs don't change.** The shared code got one additive option, off by default. The Bitcoin and ETH bots gave exactly the same logs, line for line, with the old and the new code (2022 to 2025).
- **The daily cap sometimes waits for the first trade.** A running winner's distance to its stop counts as money at risk, so the second coin can be refused for a while. That explains all 12 trades lost.
- **A day can still end about 1.2% lower** than it started (worst of each two-year run: 1.0% to 1.2%). The cap counts from the closed balance, so profit an open winner gives back is not a loss to it.
- **Not covered:** MetaTrader's own compiler, real fills, slippage and real spreads. The demo covers those. These are years the rules were seen on, so the profits here prove nothing new.

## Part 4. What each player adds to the profit
Rudolph asked what leaving players out costs. Growth a year on July 2020 to 2025 at the same 20% worst drop, above cash. Script `research/team_c_players.py`, [numbers](2026-12-26_TeamC_players.json). **A description, not a test: every one of these years was seen before,**
and the players were chosen on them. A 20% drop is also far more risk than the demo bot takes.

| Team C | Growth a year |
|---|---|
| All five | 47.5% |
| Without Bitcoin and ETH fees | 49.1% |
| Without other coins' fees | 51.9% |
| Without both fees | 40.0% |
| Without index dips | 30.6% |
| **Bitcoin and ETH bots only (the demo bot's players)** | **24.9%** |

- **One kind of fee is enough.** The two do much the same job: taking out either one alone costs nothing, taking out both costs 7.5 points.
- **Index dips looks like the best helper here, but these are the years it was found on.** Next to the two bots it adds 15.1 points. A made-up dips player that earns nothing already adds 4.0, which is only luck in the timing. With the smaller gain per trade
  of 2000 to 2018 it adds 9.9, so about 6 points of real help. With nothing open over weekends too, it adds 4.8, hardly more than the player that earns nothing.
- **At the demo's size it hardly matters:** 0.25% a trade gives 10.5% a year without dips and 10.8% with it (part 2). The team above gives every player an equal share of the risk, which makes dips much bigger.
- **In 2026 the fees brought 1.1 and index dips 2.6 of team C's 23.4 points** ([the 2026 check](2026-12-26_Four_teams_2026.md)).

## What this can't tell
- These growth numbers come from years the rules were seen on. Expect less.
- The Bitcoin and ETH bots already run these same rules. A third account shows whether the shared brakes work; it does not give a second proof of the edge.
- The simulation skips a signal the brakes refuse. The live bot tries again while the breakout lasts (part 3 does this too).
- Funds stood in for Exness's index products.

## The override
Rudolph asked for the bot while index dips still had steps 5 to 7 open. They are done now, and it failed them.

## If this ran 10 to 100 times bigger
Bitcoin and ETH often stop out on the same day. The shared daily cap handles the count, but at 100 times the size both stops would be filled at worse prices in the same minutes.
