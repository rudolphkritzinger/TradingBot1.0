# BTC trend bot: Safe, Balanced and Bold risk profiles (plan, written before the run)

Written 2026-12-24, committed before the run. Rudolph asked for a risk profile they can adjust easily, and chose Plan A
and Plan B combined, which includes three risk profiles.

**In plain words:** the bot's trades stay exactly the same. Only the size of each bet changes. We replay thousands of
possible three-year stretches to see how deep the falls get at each size, and use that to set each profile's brakes.
Like a car: same road, three speeds, and the brakes must match the speed.

## What is NOT touched
- The strategy rules (`n20_k4_sma200`, frozen), the running demo bot, and its `BTC_trend.set`.
- 2026 prices. Only the 2026 average result already on file (+8.2R / 62 trades,
  [holdout_log.json](../holdout_log.json)) is used, to define the "weaker edge".
- No new strategy settings, so the tries count does not change.

## Risk per trade (fixed now, not searched)
Safe 0.25% (today's rules, unchanged), Balanced 0.5%, Bold 1%. 2% is reported only, as a warning.

## What is better than the two earlier estimates
| | Quick table in chat | Step 7 | This run |
|---|---|---|---|
| Length | 165 trades (3 years) | 427 trades (7.85 years) | 3 calendar years |
| Order | blocks of 8 trades | every trade on its own | blocks of 8 trades (single trades as a check) |
| Falls while a trade is open | left out | left out | **included, hour by hour** |
| Daily, weekly, streak, kill rules | left out | left out | **included, as coded in `PortfolioGuard.mqh`** |
| Overnight fee | old fee | old fee | none (swap-free account); old fee as a check |

The first job is to reproduce both estimates and show which difference explains the gap.

## Four edges
1. Backtest (2018 to 2025). 2. Unseen years 2021 to 2025: +69.8R / 283 trades
([step 7](../2026-12-20_BTC_TrendH4_step7.md)). 3. Weak, like 2026: +0.132R a trade. 4. No edge: 0R a trade.
For 2 to 4 the winning trades are shrunk until the average matches; losses stay full size.

## Rules for choosing the brakes (fixed now)
Balanced and Bold only. Safe keeps its confirmed limits.
1. **Daily cap** from 2, 3 or 4 full losses and **weekly cap** from 4, 6, 8 or 12 full losses: the tightest pair (weekly
   first, then daily) that costs at most 5% of the median yearly growth compared with no caps, on the backtest edge.
2. **Kill switch** from 12, 15, 20, 25, 30, 35 or 40%: the lowest that fires in at most 10% of three-year runs on the weak
   edge and at most 1% on the backtest edge. A brake that keeps stopping a healthy bot is no use; one that is too loose
   costs money when the bot is broken.
3. **Bold is only offered** if it still makes money in the median run on the weak edge with all its brakes on.

10,000 runs each, seed 7, same random draws for every profile.

## Traps and limits (written before the run)
- The backtest edge is optimistic (best of 18 settings). Judge the profiles on the weak-edge rows.
- No profile creates an edge. With no edge, all of them lose, and Bold loses fastest.
- Skipped trades are simply lost here; the real bot might enter later in the same trend.
- Not simulated: news pause, spread filter, lot rounding, stops filled far past their price in a crash.

## Addition, 2026-12-24 (written before the Extra Bold run)
Rudolph approved Balanced and Bold and asked for an **Extra Bold** profile. It gets **2%** a trade, the size reported above only as a warning.
- Same data, runs and rules for choosing its caps and kill switch. The kill switch list is extended for this profile to 45, 50, 55, 60 and 65%, because
  the no-brakes run already showed drops past 40%.
- Trades bigger than 3x the account are refused by the bot, so the run now skips them for every profile.
- Safe, Balanced and Bold keep their approved limits.
- Known before the run: at 2% with a weak edge and no brakes, 1 run in 20 fell more than half.

## Second addition, 2026-12-24 (written before the Extreme run)
Rudolph asked for an **Extreme** profile, "with maybe double the risk and gains of the extra bold". It gets **4%** a trade.
- Same data, runs, seed and rules for choosing its caps and kill switch. Its kill switch list is extended to 70, 75, 80, 85 and 90%.
- The four approved profiles keep their limits, and their numbers must come out unchanged.
- The bar for offering it is the one Bold had: the median run on the weak edge still makes money with all brakes on. If no kill switch meets
  the rule, it gets none by rule, and the report says so.
- Two extra numbers for every profile: how often the account falls by half or more, and the growth each profile adds for each extra point of bad-luck drop.
- Expected before the run: less than double the growth of Extra Bold, because after a deep fall the bets are smaller and the way back is longer.
  Trades the bot refuses for being bigger than 3x the account will also cost growth.
