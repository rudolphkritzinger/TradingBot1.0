# Search round 33: preferred shares that fall behind their twins. A real pattern, too weak after costs, dropped

26 December 2026. Plans: [first pass](plans/2026-12-26_Search_Round33_plan.md), [refining round](plans/2026-12-26_Search_Round33b_plan.md) · scripts `backtests/preferred_round33.py`, `backtests/preferred_data.py` · numbers: [first pass](2026-12-26_Search_Round33_practice.json), [refining round](2026-12-26_Search_Round33b_practice.json) · extra looks: `research/preferred_round33_details.py`

## In plain words
Preferred shares pay a fixed dividend and trade at about $25. When one falls behind the papers most like it, it tends to catch up. That earned in both old stretches and in eight of nine years. But trading these small papers costs a third of the gain or more, and what is left was too bumpy in 2017 to 2020. One refining round didn't help. So nothing was locked, and 2021 to 2025 stays unopened.

## First pass
Gain for the risk taken, after costs, main setting. A helper needed 1.0 on 2017 to 2020, a star 0.70 and a clear lead over holding.

| Player | 2017 to 2020 | Without costs | One more day late | 2012 to 2016 |
|---|---|---|---|---|
| Rebound | **0.56** | 0.82 | 0.53 | 1.07 |
| Cheap | 0.54 | 0.61 | 0.55 | 0.29 |
| January | 0.41 | 0.67 | 0.29 | 0.20 |
| Twin | 0.40 | 0.82 | 0.31 | 0.05 |
| *Owning all of them* | *0.33* | *0.37* | *0.34* | *0.34* |

The best team (Cheap and January) scored 0.80, with 0.68 for the middle neighbour.

## The refining round
Rebound with three time windows averaged, and less money in wild papers.

| Buys | 2017 to 2020 | Double costs |
|---|---|---|
| The fifth that fell behind most (main) | **0.42** | 0.18 |
| The tenth | 0.54 | 0.34 |
| The third | 0.44 | 0.16 |

That is lower than before. In 2012 to 2016 it scored 1.08, about the same as before.

## What else I saw, on the same years
- **March 2020 hurt, but isn't the whole story.** Without February to June 2020 the refined version scores 0.80, still short of 1.0.
- **The January idea earned again,** as in [round 31](2026-12-26_Search_Round31.md), and again too little.

## What was checked
- Hiding the future changes nothing in the past, for all players.
- 0 of 40 searches with players that earn nothing locked a team, in either pass.
- **Costs are a guess,** 0.15% per dollar traded. In March 2020 the real gap was far wider.
- **2012 to 2016 flatters buying losers,** because papers that died before 2017 are missing.

## What it means
**Grade: Drop**, 15 versions (12 and 3). Still four teams.

The pattern looks real but belongs to whoever trades cheapest, such as dealers who wait with a standing order. Our daily closing prices can't show if we could do that.
