# Index dips and the team C bot: plan and pass bars (written before any run)

26 December 2026. Rudolph asked for a demo bot for the winning team, team C, next to the Bitcoin and ETH bots. Index dips is the one player
without a written spec (step 5), a full backtest (step 6) and stress tests (step 7). Building before those are done is an override of the soft
block, on Rudolph's request. These checks run alongside the build.

**In plain words:** first we check whether "buy the index after a small fall" holds up on 18 years nobody here has used for it, with the exact
rules a bot can follow. Then we check how tight the shared safety brakes can be without choking the team. The lines are drawn now, before we look.

## Part 1. Index dips

### The rule (from round 4, plus what our own risk rules force on it)
| Part | Rule |
|---|---|
| Markets | Nasdaq 100 (USTECm) and S&P 500 (US500m), each on its own |
| Bars | US market hours only, 09:30 to 16:00 New York |
| Signal | A Monday, Tuesday or Wednesday close that is the lowest of the last 5 closes and above the average of the last 200 |
| Entry | The next trading day |
| Stop | Entry minus 1.5 x ATR (average daily range of 14 days, known at the signal). Never moved |
| Exit | At the close of the first day that ends above its 5-day average, the entry day included |

Two versions, nothing else:
- **A, as raced:** entry at 09:30, may stay open over a weekend. This is the player that is in team C.
- **B, as the bot must trade it:** no entry in the first 15 minutes after the US opening, and flat before the weekend. Both are confirmed step 1
  rules for US500. On daily prices B enters at the opening and leaves at Friday's close; the 5-minute prices use 09:45 and Friday 19:00 UTC.

### Prices
| Set | Years | Seen before by this idea? |
|---|---|---|
| **Judge:** QQQ and SPY daily, split-adjusted | 2000 to June 2018 | **No.** SPY and Nasdaq years were used for other ideas |
| Report: QQQ and SPY, 5-minute bars (Alpaca) | 2016 to 2025 | From July 2018 yes |

2026 is not read. Costs: 0.02% per side as in round 4, no overnight fee (the account is swap-free); 0.02% a night is reported beside it.
Buying dips above the 200-day average became well known around 2008 in books that used the earlier years. So 2009 to June 2018 is also shown alone.

### Pass bar for B, on the judge years, both indices together (the project's fixed bar)
1. Profit factor 1.2 or more after costs
2. 150 or more trades
3. At least three quarters of the years profitable (2000 to 2018 counted as calendar years, years without trades left out)
4. Worst drop 15R or less
5. Better than 95% of 200 random runs: same number of trades, random Monday to Wednesday closes above the 200-day average, same stop and exits

**Stress tests (step 7), same years:**
6. Profit factor above 1.0 with double costs
7. At least 6 of 8 neighbours make money: low of 4 or 6 days, average of 150 or 250, stop 1.0 or 2.0, exit average of 4 or 6 days
8. 10,000 shuffles of its trades at 0.25% risk: 95% of worst drops below 12%

A gets the same lines, for information. If B misses and A passes, the weekend rule is Rudolph's choice. If both miss, I say so plainly and recommend
building the team without index dips. The neighbours only test the rule; none of them can be picked.

## Part 2. The shared brakes for three players on one account

Players: Bitcoin rules, ETH rules, index dips B (if it stays). 2018 to 2025 prices, 1-minute paths for the coins, hourly for the indices, the bot's own brakes in the
order the bot applies them. 10,000 random three-year stretches in blocks of real calendar weeks, so that players that lose together stay together.
Edges: as in the backtest, and "weak" (winners shrunk until each player earns one third of its backtest average).

**Start point:** the confirmed step 1 limits: 0.25% a trade, 1% a day, 3% a week, kill switch 12%, 4 losses in a row per player.
What the team can't do without: Bitcoin and ETH open at the same time, so more than one coin trade, and up to 4 open trades.

**A set of limits is good enough when** (the same lines as for the Bitcoin risk profiles):
- the daily and weekly cap together cost 5% or less of the growth without caps
- the kill switch fires in 1% or less of the runs with the backtest's edge, and 10% or less with the weak edge

If the start point is good enough, I propose it unchanged. If not: daily cap 1.5%, then 2%; weekly 4%, then 5%; kill switch 15%, then 20%; the tightest set that
meets the lines. Rudolph decides on all of them.

## Traps
- The team's 2026 result is mostly the two coin bots; this plan can't make it stronger proof.
- Funds are not CFDs: Exness spreads, dividend adjustments and trading breaks differ. The demo has to show that.
- Without funding fees this is not the team that passed on 2026. The thread that ranks the teams works out that version.
