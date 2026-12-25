# Search round 26: the same raw material for two delivery months. Costs eat it, dropped

25 December 2026. [Plan](plans/2026-12-25_Search_Round26_plan.md) · script `backtests/months_round26.py` · [all numbers](2026-12-25_Search_Round26_practice.json) · extra looks: `research/months_round26_details.py`

## In plain words
Owning one delivery month and selling the other did earn something before costs. But the gain on each bet is tiny, both sides cost money, and we must move to new months several times a year. After costs all 15 versions lost money. Nothing was locked, so 2010 to March 2024 stays unopened for this kind of bet.

## The five players, 1990 to 2009
Gain for the risk taken. A partner needed 1.0 with costs, a star 0.70.

| Player | Without costs | A quarter of the costs | With costs | Neighbours, with costs |
|---|---|---|---|---|
| Own the later month | 0.72 | 0.44 | **-0.41** | -0.51; -0.24 |
| Against the extreme | 0.59 | 0.23 | -0.83 | -1.07; -0.70 |
| Time of year | 0.40 | 0.01 | -1.10 | -0.97; -1.00 |
| Follow the difference | 0.38 | -0.13 | -1.61 | -1.87; -0.62 |
| Own the dearer month | 0.21 | -0.14 | -1.18 | -1.50; -1.06 |

**Why costs matter so much:** at normal size, the first player made 6.4% a year before costs and paid 10.1% in costs. It holds about $6 on each side for every $1 of account and trades that amount many times a year.

**The famous effect is there, but recent.** Owning the later month earned nothing in the 1990s (-0.25 without costs) and a lot in the 2000s (1.54), when index funds grew. That fits the story of crowded index funds. It also means that it hangs on them.

## What was checked
- Hiding the future changes nothing in the past, for all five players.
- 0 of 40 searches with players that earn nothing locked a team.
- White sugar has wrong prices from 1990 to 1993. Those days were removed before any result was seen.
- **Costs are a guess, and probably on the high side:** the spreads are those of 2024, set against the lower prices of the past, and an order for both months at once is often cheaper than two orders. But even at a quarter of the costs the best player reaches only 0.44, and without any costs 0.72, still below the 1.0 of a partner.

## What it means
**Grade: Drop**, 15 versions. Still four teams. No refining round: even free trading wouldn't make this a partner.
