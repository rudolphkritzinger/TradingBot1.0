# Tokyo payday dollars v2: test plan (its one refining round)

Written 2026-12-24, before any version below was run. **Nothing runs until Rudolph approves it.** Every number is Claude's choice.
Why these changes: [real costs](../2026-12-24_Tokyo_real_costs.md). First test: [round 1](../2026-12-24_Pattern_round1.md).

**In plain words:** the pattern survived real costs, but the costs showed two weak spots. We fix only those two, choose on old years, and check the choice once on
Exness's own prices.
**What would prove it wrong:** on Exness's prices, ordinary nights do nearly as well.

## Versions (4, of which 3 are new)
All buy dollar-yen at 17:55 SA time before a payday and sell at 02:55, as before.

| | After a weekend | Stop | Reason |
|---|---|---|---|
| R1 (the original) | Trade | 0.5% | Yardstick |
| R2 | **Skip** | 0.5% | The spread after a weekend is about 12 times higher |
| R3 | Trade | **1.0%** | The overnight spread jump gets almost halfway to the 0.5% stop |
| R4 | **Skip** | **1.0%** | Both |

"After a weekend" means the market was closed 9 hours before the rate.

## Steps
| Step | Prices | What happens |
|---|---|---|
| 1. Pick | 2005 to 2021, Oanda minutes | Highest middle profit factor of a version and its two neighbours; its own profit factor breaks a tie. Cost: 0.008% a trade, 0.050% after a weekend |
| 2. Check, once | 2022 to 2025, Exness ticks (`USDJPYm`) | Buy at the real ask, sell at the real bid, stop on the bid, plus 0.005% slippage a side |
| 3. 2026 | Locked | Only if step 2 passes, and only after Rudolph says yes separately |

Honest limit: we already know the original did well on 2022 to 2025, so step 2 mainly tests Exness's prices and the two changes. Only 2026 is truly unseen.

## Pass bar for step 2 (the strict bar, all needed)
- Profit factor 1.2 or more after costs, and 150 trades or more
- Worst drop 15R or less
- Better than 95% of 2,000 random runs in both comparisons: ordinary nights with the same weekdays, and coin-flip directions
- At least 3 of 4 years profitable

The 0 to 100 score is shown beside it. For information only: buying 5 minutes late, and selling 1 minute late.
**Pass:** I ask for the 2026 check (needs a total above zero and a profit factor of 1.1 or more). **Miss:** Drop, no second round.

## Open before a demo
- It holds through the daily rollover, against the current rule. Rudolph would have to allow an exception.
- It trades at 02:55 SA time, so the PC must stay on.
- Expected size: about 70 trades a year at most, about 60 if weekends are skipped. In round 1 it made about 5R a year, or 1.3% at 0.25% risk.
- At 10 to 100 times the size: the price at 02:55 gets worse first, because many others trade that minute.

**Tries:** 3 new, 464 in total after the run.
