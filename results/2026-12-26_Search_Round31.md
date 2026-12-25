# Search round 31: closed-end funds that sell too cheaply. January came close, dropped

26 December 2026. Plans: [first pass](plans/2026-12-26_Search_Round31_plan.md), [refining round](plans/2026-12-26_Search_Round31b_plan.md) · scripts `backtests/closed_round31.py`, `backtests/closed_data.py` · numbers: [first pass](2026-12-26_Search_Round31_practice.json), [refining round](2026-12-26_Search_Round31b_practice.json) · extra looks: `research/closed_round31_details.py`

## In plain words
A closed-end fund is a box of shares or bonds that itself trades on the exchange. We tried to buy boxes that small savers sold too cheaply. Funds that lag simply kept lagging. But in December people sell their losers to save tax, and in January these funds recover. That made money in most years, just short of the bar, before and after one refining round. So nothing was locked, and 2017 to 2025 stays unopened.

## First pass, July 2006 to 2016
Gain for the risk taken, after costs. A helper needed 1.0, a star 0.70.

| Player | Main setting | Double costs | Neighbours |
|---|---|---|---|
| January | **0.64** | 0.56 | 0.78; 0.62 |
| Rebound | -0.07 | -0.34 | 0.15; -0.11 |
| Panic | -0.12 | -0.23 | -0.28; -0.03 |
| Cheap | -0.36 | -0.39 | -0.28; -0.33 |

## The refining round, same years
Only funds that lost money that year, bought in three parts in December.

| How many losers | Gain for the risk | Double costs |
|---|---|---|
| Worst fifth (main) | **0.67** | 0.60 |
| Worst tenth | 0.60 | 0.54 |
| Worst third | 0.68 | 0.61 |

At a 20% worst drop it grew 4.9% a year, against 2.3% for holding the S&P 500 above cash. It missed the star line of 0.70 by 0.03, and the helper line of 1.0 by far.

## What else I saw, on the same years
- **It's a December effect.** The same rule started in the middle of any other month scored between -0.62 and 0.19. December scored 0.57.
- **Most of it came from two winters.** Eight of ten full winters gained, 0.2 to 9.5% per dollar, and the largest were 2007/08 (9.5%) and 2008/09 (7.2%). The average of the ten is 2.5%.
- **Picking losers wasn't needed.** Owning *all* these funds in the same weeks scored 0.80, better than the losers alone. I noticed this only after the refining round, so it doesn't count as a pass.

## What was checked
- Hiding the future changes nothing in the past, for all five players.
- 0 of 40 searches with players that earn nothing locked a team, in either pass.
- A plain calculation without index funds and costs: the losers beat the average fund in 6 of 10 winters.
- **Missing funds:** those that closed before 2017 aren't in these years. I can't tell which way that pushes the result.
- **Costs are a guess,** 0.10% per dollar traded, and too low for the panic of 2008, when the best winters happened.

## What it means
**Grade: Drop**, 15 versions (12 and 3). Still four teams.

The plan said that any miss means Drop, and it stands. The simpler version, owning all of these funds from mid-December to the end of January, could still be checked once on 2017 to 2025. That is a new idea found by looking, so it needs Rudolph's yes first.
