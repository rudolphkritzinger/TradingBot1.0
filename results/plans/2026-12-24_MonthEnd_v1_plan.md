# Month end, US stocks and bonds (ideas 1 and 2): test plan

Written 2026-12-24, before any version was run. Rudolph chose this idea; every number below is Claude's choice.
From the [ranked list](../2026-12-24_Pattern_ideas.md).

**In plain words:** at month end, big funds sell whichever did better, stocks or bonds, to get back to their fixed mix. We buy the one that
lagged and hold it for the last few days. We also test simply holding bonds then.
**What would prove it wrong:** the same trade on other days of the month, or a coin flip between the two, does as well.

## Versions (6)
Signal: return of stocks against bonds from the last month end to the close before entry. Buy at that close, sell at the month's last close.

| | Rule |
|---|---|
| A1 | Buy the laggard for the last 5 trading days |
| A2 | Buy the laggard for the last 3 |
| A3 | Buy the laggard and sell the leader, last 5 |
| A4 | A1, only when the gap is 2 percentage points or more |
| B1 | Buy bonds for the last 5, no signal |
| B2 | Buy bonds for the last 3, no signal |

Hard stop: 4 times the average daily move of the last 20 days. That distance is 1R (the amount risked). On 1998-2015 only closing prices exist, so stops are checked at the close.

## Prices
| Part | Years | Source |
|---|---|---|
| Pick one A and one B | 1998 to 2015 | S&P 500 and 20-year US bond futures, daily, [pysystemtrade](https://github.com/robcarver17/pysystemtrade) |
| Check, once | 2016 to 2025, 120 months | SPY and TLT, daily, with dividends, Alpaca |
| 2026 | locked | |

"Unseen" is weak here: published tests already used most of these years. A bad result counts fully; a good one still needs 2026.

## Costs, comparisons and scoring
- Costs: 0.02% of price per side; then double.
- Random (2,000 runs each): the same holding time on other days of the month; a coin flip between stocks and bonds (A only).
- Pick: the best median profit factor of a version and its siblings in A, or in B.
- A and B trade the same days, so they are reported as one bet, not two wins.

## Open before a demo
It holds over weekends, against the current rule, and needs a market in US bonds, which is not confirmed at Exness.
At 10 to 100 times the size: no problem, these are very busy markets.

## How it is judged
The proposed [score from 0 to 100](../2026-12-24_Pattern_ideas.md) on the check years: profit factor (money won divided by money lost) 30, hardest random comparison 30,
profitable years 20, profit factor at double costs 20. **60 or more: dig deeper. 35 to 59: shelf. Under 35: set aside.** Under 100 trades: 60 at most.
The old grade (Drop, Potential, Candidate) is shown beside it. A good score leads to more research, never straight to the demo; the Candidate bar still guards that.
**Tries:** every version in the table counts in STATUS.md.
