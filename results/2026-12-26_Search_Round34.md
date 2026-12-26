# Search round 34: one team of the near misses. Better together, still not enough, dropped

26 December 2026. Plan: [round 34](plans/2026-12-26_Search_Round34_plan.md) · script `backtests/near_miss_round34.py` · numbers: [search](2026-12-26_Search_Round34_practice.json) · extra looks: `research/near_miss_round34_details.py`

## In plain words
We put three small edges in one boat: funds that must rebalance, blank-cheque companies, and preferred shares. A rule written in advance chose them. Together they scored 0.84 for their risk on 2012 to 2020, where 1.0 was needed. Most of it came from one member in one good half-year. So the team isn't locked, and 2021 to 2025 stays unopened.

## The first step, 2012 to 2020
| | Result | Needed | |
|---|---|---|---|
| Gain for the risk | **0.84** | 1.0 | miss |
| At double costs | 0.69 | 0.7 | miss |
| One more day late | 0.73 | 0.5 | ok |
| Years with a profit | 56% | 60% | miss |
| Alike with the S&P 500 | 0.21 | 0.30 at most | ok |

## The members in those years
| Member | Gain for the risk |
|---|---|
| Blank-cheque companies (from July 2017) | 1.49 |
| Preferred shares: cheap and January | 0.41 |
| Funds that must rebalance (to 2014) | -0.03 |

They do move differently: -0.20 between rebalancing and preferred shares, 0.22 between preferred shares and blank-cheque companies, week by week.

## The one thing that speaks for it
The team was idle for 31% of the days, mainly 2015 and 2016, because fewer than two members had tested years then. Idle days pull the score down. Counting only days with money at work it scores **1.01**, just over the line.

**I don't count that as a pass.** The bar was written for all days. And without the second half of 2020, the boom in blank-cheque companies, the same days score only 0.61. Changing the count after seeing the result is how luck gets in.

## What was checked
- 0 of 400 teams built from the same members with their gain taken out reached 1.0.
- Each member ran with exactly its old settings and costs.

## What it means
**Grade: Drop**, 1 version. Still four teams.

Combining does help when the members are good. Here only one was, and it was good for half a year. Rebalancing had already stopped earning in 2012 to 2014.
