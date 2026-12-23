# US500 gap fade held for days, refining round (v2): plan

Written 2026-12-23, committed before any version was run on the older prices. Rudolph agreed to the three grades and to starting
with this idea (18:14 UTC). This is its **one** refining round. Grade rules: [three grades](2026-12-23_Three_Grades_plan.md).
Every choice below is Claude's.

**In plain words:** when the US500 opens far from yesterday's close, we bet it comes partly back and hold up to 5 days. It looked
good on two years of prices. Here we try a few repairs on 2005 to 2015, pick one, lock it, and run it once on 2016 to 2023.

## The lead and its weaknesses
Gap fade, gap of 0.25 ATR or more, enter 9:45 New York, stop 1.0 ATR, exit at the close of the 5th session or before the weekend
([v1 result](../2026-12-15_US500_MultiDayHolds_v1.md)): PF 1.42 on 101 trades, beats 90% of random, +22.2R against +21.6R always long.
(ATR = the average daily range of the last 20 sessions. PF, profit factor = money won divided by money lost.)
1. Too few trades (two years only).
2. Hardly better than always buying, so the short side may add nothing.
3. The stop is about one day's range, but the trade lasts several days.

## Changes, each with its reason (12 versions, 3 x 2 x 2)
| Rule | Options | Reason |
|---|---|---|
| Direction | both (as now) / only with the 200-session average (buy gaps down above it, sell gaps up below it) / buy only | Weakness 2: shorting a market that drifts up has to beat the drift first |
| Stop | 1.0 ATR (as now) / 2.0 ATR | Weakness 3: over about 4 sessions a normal move is roughly 2 daily ranges, so 1.0 gets hit by noise |
| Smallest gap | 0.25 ATR (as now) / 0.50 ATR | A bigger overnight jump is more likely an overreaction |

Unchanged: entry time, 5-session hold, flat before weekends and holidays, one trade at a time, skip if the gap has already closed.
The average uses closes up to the day before. All versions start after 200 sessions, so they cover the same dates.

## Prices
| Part | Dates | Source | Used for |
|---|---|---|---|
| Seen | Dec 2023 to 2025 | Exness US500m | Where the lead came from. Not used to pick |
| Refining | 2005 to 2015 | Oanda SPX500 1-minute, from github.com/FutureSharks/financial-data | Pick one version |
| **Unseen check** | 2016 to 13 Dec 2023 | SPY fund 1-minute, Alpaca, dividends adjusted | One run of the picked version |
| 2026 | 2026 | Exness US500m | Only if the check passes. Once |

No gap fade was ever run on 2005 to 2023. Other ideas have used S&P 500 daily prices from those years.
Data check first: SPY has to reproduce the lead's own result on the seen dates (same trades and similar R), otherwise stop.

## Costs
Exness costs as a share of price, because the index was near 1,200 in 2005 and near 5,500 when they were measured:
spread 0.011% per trade and slippage 0.0018% per side (0.60 and 0.10 points at 5,500). No overnight fee in the main case (Rudolph's
account is swap-free). Shown second: 0.02% a night, and double costs.

## Random comparisons (2,000 runs each)
- **Random direction:** same trades, coin-flip side.
- **Random days:** same number of trades, same stop and hold, entered at 9:45 on random days with the same mix of buys and sells
  (for the 200-session version, the side its average allows). This shows whether the gap adds anything beyond the market's drift.

## Step 1: pick on 2005 to 2015
A version qualifies if PF is above 1.0, it beats 80% of **both** random comparisons, half or more of its neighbours (one rule
different) have PF above 1.0, and it trades 21 or more times a year (or the check can't reach 150 trades).
Pick the qualifier with the best median PF of itself and its neighbours. **None qualifies: Drop, and the unseen prices stay unused.**

## Step 2: the check on 2016 to 2023, once. All must be true (Candidate)
1. PF 1.2 or more
2. 150 or more trades
3. Worst drop 15R or less
4. Beats 95% of random directions
5. Beats 95% of random days
6. Total R above the same trades always long (not applicable to buy only; check 5 covers it)
7. Three quarters of the years profitable, rounded up (years with 6 months or more)

A miss is a **Drop**, with no second round. The original version is shown beside it for information and can't pass.

## Traps
- **Tries:** 412 before, 424 after. Picking the best of 12 flatters step 1; only step 2 counts.
- **Look-ahead:** every filter uses prices known before 9:45.
- **SPY has no trades from 20:00 to 4:00 New York,** so a stop hit then fills at the next price, which can be worse.
- **What would hurt first at 10 to 100 times the size:** nothing in the US500 itself; the stop slippage at the open and overnight.
