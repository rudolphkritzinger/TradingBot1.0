# Search round 27: linked raw materials. Too weak, dropped

25 December 2026. [Plan](plans/2026-12-25_Search_Round27_plan.md) · script `backtests/linked_round27.py` · [all numbers](2026-12-25_Search_Round27_practice.json) · extra looks: `research/linked_round27_details.py`

## In plain words
We bet on the gap between linked goods, such as beans and the oil pressed from them. The best-known idea, that a large gap closes again, lost money even without costs: gaps more often kept growing. Two players earned a little, far too little for the risk. Nothing was locked, so 2010 to March 2024 stays unopened for this kind of bet.

## The four players, 1990 to 2009
Gain for the risk taken. A partner needed 1.0 with costs, a star 0.70.

| Player | Without costs | With costs | Double costs | Neighbours, with costs |
|---|---|---|---|---|
| Time of year | 0.64 | **0.21** | -0.22 | 0.14; 0.17 |
| Own the scarcer | 0.64 | 0.12 | -0.39 | 0.32; -0.02 |
| Follow the gap | 0.38 | -0.17 | -0.70 | -0.22; -0.12 |
| The gap closes | -0.44 | -0.92 | -1.40 | -1.18; -0.83 |

No player earned at double costs, so no team was formed. The best version of all 12, own the scarcer over 20 days, had 0.32 and grew 2.0% a year at a 20% worst drop.

- **Costs are not the only problem.** Without any costs the best main settings reach 0.64, still below the 1.0 of a partner.
- **Not steady:** the time-of-year player earned nothing in the 1990s (-0.03 without costs) and all of it in the 2000s (1.19).

## What was checked
- Hiding the future changes nothing in the past, for all four players.
- 0 of 40 searches with players that earn nothing locked a team.
- Costs were worked out before any result, and the design was made cheaper because of it: two pairs and one player were left out. They have not been tested.
- **Costs are a guess:** half the spread of 2024, doubled.

## What it means
**Grade: Drop**, 12 versions. Still four teams.

This is the fifth round that sets futures against each other or against their own past (14, 21, 25, 26 and 27), and the best single version of any of them had 0.52 after costs on 1990 to 2009 (round 14), where a partner needs 1.0. So I leave hedged bets between futures alone from now on.
