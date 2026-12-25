# Search round 25: what producers and big funds hold. Too weak after costs, dropped

25 December 2026. [Plan](plans/2026-12-25_Search_Round25_plan.md) · script `backtests/holders_round25.py` · [all numbers](2026-12-25_Search_Round25_practice.json) · extra looks: `research/holders_round25_details.py`

## In plain words
Taking over the producers' risk did pay a little, as the old theory says: you earn something for owning what farmers and miners have sold. But it's too little for the risk, and costs took a third of it. Following producers, betting against small traders and following big funds earned nothing after costs. Nothing was locked, so 2010 to March 2024 stays unopened for this kind of idea.

## The four players, 1990 to 2009
Gain for the risk taken. A partner needed 1.0 with costs, a star 0.70.

| Player | Without costs | With costs | Double costs | Neighbours, with costs |
|---|---|---|---|---|
| Paid for taking over the producers' risk | 0.73 | **0.46** | 0.18 | 0.41; 0.16 |
| With the big funds when they move in | 0.39 | 0.01 | -0.37 | -0.40; -0.29 |
| Against the small traders | 0.21 | -0.12 | -0.44 | 0.00; -0.15 |
| With the producers | -0.52 | -0.83 | -1.14 | -0.80; -0.69 |

Only the first one earned at double costs, so it was the only "team". It grew 3.1% a year at a 20% worst drop, against 1.3% for holding the S&P 500 future. It had good years (56.6% in 2003 at that size) and bad ones (-19.0% in 2008).

**Producers are not clever traders.** They buy when prices fall and sell when they rise, and in these 20 years following them lost money. The opposite bet would have had only 0.20 after costs.

## What was checked
- Hiding the future changes nothing in the past. A first version left a market one step too early when its reports paused, which used later knowledge. I fixed that before looking at any result.
- 0 of 40 searches with players that earn nothing locked a team.
- 40 markets, about 34 held at once by the first player.
- **Costs are a guess:** half the spread of 2024, doubled.

## What it means
**Grade: Drop**, 12 versions. Still four teams. A longer average made the first player worse (0.16), so there's no clear reason for a refining round.
