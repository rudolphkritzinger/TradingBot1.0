# Plan: the one refining round for forced month-end trades

Written 26 December 2026, after the [first pass of round 30](2026-12-26_Search_Round30_plan.md) on 1997 to 2014 and before any result of the new versions. Script: `backtests/rebalance_round30.py --refined`.

## Why it gets a refining round
Nothing reached the bar, so 2015 to March 2024 is unopened. But the three calendar players together had a gain for the risk of 0.69 where 1.0 was needed, moved 0.02 alike with the S&P 500, and made money in 8 of the 10 years from 2005 to 2014. The other three players earned nothing after costs. [Raw numbers](../2026-12-26_Search_Round30_practice.json).

## What changes, and the reason for each
1. **Three players are dropped:** drift in the US, drift abroad, and wild markets. They lost at double costs.
2. **Month end and the days after it now run in the US, the UK and Germany.** The same promise forces the same trades there. More bets on one cause should make the result steadier.
3. **The currency player looks at both sides.** British owners of US shares and American owners of British shares both hedge. So the pound and the euro use US shares against their own. The other four currencies have no share market in our files and keep the old rule.
4. **No single best number of days.** The first pass did better at 2 days for currencies and 5 for shares, which may be chance. The bet is now the average of three windows: 3, 5 and 7 days for shares and bonds, and 2, 4 and 6 for currencies. Neighbours shift all three windows by 1 day shorter or 2 days longer.

That is 9 versions, and costs are 0.2% to 0.6% a year. Everything else, the pass bar and the check included, stays as in the first plan. It was not lowered.

**Any miss means Drop.** No second refining round.

## Trap
I have seen the first result on these same years, so a better number is partly expected. Only the check on 2015 to March 2024 counts as proof, and even that is weakened by the published study.
