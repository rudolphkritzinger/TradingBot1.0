# Bitcoin Mondays, refining round (v2): plan

Written 2026-12-24, committed before any new version was run and before any other coin was looked at for this idea. Rudolph chose
"Plan A and B combined" (09:55 UTC), which includes this. It is the idea's **one** refining round under the
[three grades](2026-12-23_Three_Grades_plan.md). Every choice below is Claude's.

**In plain words:** if Bitcoin rose over the weekend, buy it late on Sunday and sell a day later. If it fell, do the opposite. That made a
little money. Here we try a few repairs on Bitcoin, pick one, lock it, and run it once on 16 other coins.

## The lead and its weaknesses
Compare the price on Sunday 23:00 UTC with Friday 20:00 UTC, trade in that direction for 24 hours, stop 2.0 ATR
([v1 results file](../runs/2026-12-15_BTC_BTCMONDAY_v1.json)): profit factor (PF, money won divided by money lost) 1.29, 409 trades,
+15.3R, worst drop 4.2R, better than 100% of random directions. PF 1.34 without the overnight fee.
(R = the amount risked on one trade. ATR = the average daily range of the last 20 days.)
1. Tiny gain per trade (0.04R); PF falls to 1.14 at double costs.
2. Selling added almost nothing: +1.4R on 176 sells, +13.9R on 233 buys.
3. It lost in 2021 and 2025, and most of the profit came from 2023 and 2024.

## Changes, each with its reason (12 versions, 3 x 2 x 2)
| Rule | Options | Reason |
|---|---|---|
| Smallest weekend move | none (as now) / 0.5 ATR / 1.0 ATR | Weakness 1: a tiny weekend move is noise, but costs the same to trade |
| Direction | both (as now) / only on the side of the 200-day average | Weaknesses 2 and 3: a move against the long trend is more likely to fade |
| Stop | 2.0 ATR (as now) / 1.0 ATR | Weakness 1: the 2.0 stop was hit in 5 of 409 trades, so it mostly makes each trade small |

Unchanged: entry Sunday 23:00 UTC, out 24 hours later, one trade a week per coin.
Averages use only days finished before the entry. The two versions with no filter were run in v1, so 10 versions are new.

## Prices
| Part | Prices | Used for |
|---|---|---|
| Refining | Bitcoin, Exness 1-minute, 5 March 2018 to 2025. Days before February 2018 come from Binance, only to warm up the averages | Pick one version |
| **Unseen check** | ETH EOS XRP TRX ADA ETC NEO BNB LTC QTUM IOTA XLM ICX ONT VET LINK, Binance 1-minute, 2018 to 2025 | One run of the picked version |
| 2026 | Bitcoin, Exness, 2026 | Only if the check passes. Once |

- All 16 coins were used by the trend tests, never by this idea. The list is every coin those tests loaded, so none was chosen for this.
- Each coin starts once it has 200 finished days.
- 2026 Bitcoin prices were used once, by the trend bot. This idea has not seen them.
- **The coins move with Bitcoin**, so this is a weaker test than truly separate prices. To show how much is new, I also report
  the weekends when a coin moved the other way from Bitcoin. That is information, not a pass line.

## Costs
Bitcoin: Exness's recorded spread (0.10% before 2021) plus 0.01% slippage per side. Other coins: 0.10% spread plus 0.02% slippage per side, an
assumption that is probably too kind to the small coins. No overnight fee in the main case (swap-free account).
Shown second: the listed Exness fee, and double costs.

## How the 16 coins are scored
As one basket: the risk is split equally over the coins that have prices that week, and each week counts as one trade. Otherwise 16 copies of the
same weekend would look like 16 separate trades.

## Random comparisons (2,000 runs each)
- **Random direction:** the same trades with a coin flip for the side. In the basket, one flip per week for all coins together.
- **Other nights:** the same rule at 23:00 UTC on the other six nights (following the last 51 hours), the same number of trades drawn at random. It
  shows whether the weekend is special.

## Step 1: pick on Bitcoin
A version qualifies if PF is above 1.0, it beats 80% of **both** random comparisons, half or more of its neighbours (one rule different, one step
away) have PF above 1.0, and it trades 20 or more times a year (or it can't reach 150 trades).
Pick the qualifier with the best median PF of itself and its neighbours. **None qualifies: Drop, and the other coins stay unused.**

## Step 2: the check on 16 coins, once. All must be true (Candidate)
1. PF 1.2 or more
2. 150 or more trading weeks
3. Worst drop 15R or less
4. Beats 95% of random directions
5. Beats 95% of other nights
6. Total R above the same trades always long
7. Three quarters of the years profitable, rounded up (years with 6 months or more)

A miss is a **Drop**, with no second round. The original version is shown beside it for information and can't pass.
**If all pass:** 2026 on Bitcoin, once: profitable with PF 1.1 or more.

## Data check first
The new script has to reproduce v1's 409 trades and its PF of 1.342 without the fee. Otherwise stop.

## Traps
- **Tries:** 10 new versions. Picking the best of 12 flatters step 1; only step 2 counts.
- **Coins that survived:** the list holds coins that were big enough to have long histories. A rule that also sells is less exposed to that.
- **What would hurt first at 10 to 100 times the size:** Sunday night is the thinnest time of the week, so spread and slippage on the small coins.

## Added after step 1, before the check on other coins
- **Data check:** 408 of v1's 409 trades came back, with identical results. The missing one is 5 March 2018, one day short of the 200 days the new average needs.
  PF without the fee is 1.340 against 1.342. Accepted as passed.
- **Picked: `m0_trend_s2`** (any weekend move, only with the 200-day average, stop 2.0 ATR). It tied exactly with the same rule at stop 1.0
  (both score 1.539), and the plan had no tie rule. I kept the one that changes less from the original.
- The versions that skip small moves scored higher but trade only 4 to 16 times a year, under the 20 the plan asks for.
