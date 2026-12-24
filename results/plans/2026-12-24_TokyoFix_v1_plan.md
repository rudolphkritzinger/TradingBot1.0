# Tokyo payday dollars, dollar-yen (idea 3): test plan

Written 2026-12-24, before any version was run. Rudolph chose this idea; every number below is Claude's choice.
From the [ranked list](../2026-12-24_Pattern_ideas.md).

**In plain words:** Japanese companies pay bills in dollars on the 5th, 10th, 15th, 20th, 25th and 30th, at a rate set at 02:55 SA time.
We buy dollars before they do and sell at that moment.
**What would prove it wrong:** the same trade on ordinary nights does as well.

## Versions (3). Only the first counts; it is the published rule and is not tuned
| | Rule |
|---|---|
| **T1** | Buy dollar-yen 9 hours before the rate (17:55 SA time), sell at 02:55 |
| T2 (information) | Buy 6 hours before |
| T3 (information) | T1, then sell dollar-yen from 02:55 to 05:00 |

A payday on a weekend or Japanese holiday moves to the business day before. If the market is closed 9 hours before, buy at the first price after it opens.
Hard stop 0.5% of price, which is 1R.

## Prices
| Part | Years | Source |
|---|---|---|
| Main check | 2005 to 2017, years no tester I found had used | Oanda dollar-yen minute prices, [free set](https://huggingface.co/datasets/bunqi/OANDA_USDJPY_USDJPY) |
| Known years (information) | 2018 to 2021 | Same |
| Is it still alive? | 2022 to 2025 | Same. Two bloggers already tested these years and disagree |
| 2026 | locked | |

The score is worked out for both checks, and the **lower one counts**.

## Costs and comparisons
- Costs: 0.012% of price for the round trip, my assumption. The real Exness spread around 18:00 and 03:00 SA time must be measured. Then double.
- Random (2,000 runs each): the same trade on random non-payday nights with the same weekdays; the same trades with a coin-flip direction.

## Open before a demo
It stays open through the daily rollover, against the current rule. At 10 to 100 times the size, the price at 02:55 gets worse first.

## How it is judged
The proposed [score from 0 to 100](../2026-12-24_Pattern_ideas.md) on the check years: profit factor (money won divided by money lost) 30, hardest random comparison 30,
profitable years 20, profit factor at double costs 20. **60 or more: dig deeper. 35 to 59: shelf. Under 35: set aside.** Under 100 trades: 60 at most.
The old grade (Drop, Potential, Candidate) is shown beside it. A good score leads to more research, never straight to the demo; the Candidate bar still guards that.
**Tries:** every version in the table counts in STATUS.md.
