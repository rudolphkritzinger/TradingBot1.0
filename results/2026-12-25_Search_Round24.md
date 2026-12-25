# Search round 24: US bond auctions. Good for 20 years, missed its check, dropped

25 December 2026. [Plan](plans/2026-12-25_Search_Round24_plan.md) · script `backtests/auction_round24.py` · numbers: [1990 to 2009](2026-12-25_Search_Round24_practice.json), [check](2026-12-25_Search_Round24_check.json) · extra looks: `research/auction_round24_details.py`

## In plain words
From 1990 to 2009, US government bonds rose clearly more in the week after an auction than in other weeks. We locked that player. In 2010 to March 2024 the extra gain was almost gone, and in 2022, when bonds crashed, it lost 20.5%. So it's dropped.

## The players, 1990 to 2009
Gain for the risk taken.

| Player | 5 sessions | At double costs | 3 sessions | 8 sessions |
|---|---|---|---|---|
| **Own after the auction** | **1.12** | 0.97 | 0.98 | 0.79 |
| Sell before the auction | 0.09 | -0.07 | -0.11 | 0.08 |
| Sell before, own the others | -0.41 | -1.37 | -1.07 | -0.40 |
| Own after, sell the others | -0.67 | -1.64 | -0.89 | -0.38 |

The first one met every line, as a star and as a partner: 13.6% a year above cash with a worst drop of 15.8%, against 1.3% for holding the S&P 500 future at a 20% drop. The last two lost, so the whole bond market moved after an auction, not only the bond that was sold.

## The check on 2010 to March 2024

| | Result | Needed |
|---|---|---|
| Growth a year at a 20% drop | **1.0%** | 7.3% (1.1 times holding, 6.6%) |
| The same at double costs | -0.1% | more than 6.6% |
| Gain for the risk | 0.22 | 0.70 for a partner |
| Beside the Bitcoin bot (bot alone 1.30) | 0.82 | better than the bot alone |

It did well in 2010, 2011 and 2020, and earned little or nothing in most other years.

## Was it ever real?

| Gain for the risk | 1990 to 2009 | 2010 to March 2024 |
|---|---|---|
| Own after the auction | 1.12 | 0.22 |
| Always own all four bonds | 0.69 | 0.21 |
| What is left after taking out plain owning | 0.89 | 0.09 |
| Only auctions around month end | 0.87 | **0.61** |
| All other auctions | 0.77 | **-0.19** |
| Share of 60 calendars with moved auctions that it beats | 100% | 98% |

So the old effect was probably real, and it faded. What is left sits around month end, and our first team already uses that ("month-end bonds"). I looked at this table's last column after the check, so it's an explanation, not a new test.

## What was checked
- Hiding the future changes nothing in the past. Nothing is sold before the auction was announced.
- 0 of 40 searches with players that earn nothing locked a team.
- 680 auctions in the search years.

## What it means
**Grade: Drop**, 12 versions, 1 locked, 0 passed. Still four teams. The years 2010 to March 2024 are now used for ideas around US bond auctions.
