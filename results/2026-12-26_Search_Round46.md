# Search round 46: country funds while their own market sleeps. Real before costs, lost after them, dropped

26 December 2026. Plan: [round 46](plans/2026-12-26_Search_Round46_plan.md) · script `backtests/country_round46.py` · numbers: [July 2005 to October 2017](2026-12-26_Search_Round46_practice.json)

## In plain words
American mood did push these funds too far, and the push was taken back afterwards. But the gain was small, it shrank after 2010, and trading every day cost more than it brought in. Nothing met the bar, so 2018 to 2025 was not downloaded.

## Results, main settings
Gain for the risk.

| Player | 2005 to 2010: no costs | after costs | 2011 to October 2017: no costs | after costs |
|---|---|---|---|---|
| Whole: fade the moves of day and night | 1.58 | **0.29** | 0.53 | **-0.99** |
| Daytime: fade the moves of the day | 0.95 | -0.36 | -0.03 | -1.56 |
| Night: follow the moves of the night | -0.94 | -2.18 | -0.51 | -2.08 |

0.70 was needed on each stretch, after costs.

- The nights were taken back too, so following them was simply wrong.
- Costs were about 6 to 13% a year per dollar. 2008 brought most of the profit of the first stretch.
- **Luck:** 0 of 40 searches with random dates locked a team. Hiding the future changes nothing, for all 9 versions.

## What it means
**Grade: Drop**, 9 versions. Still four teams. Quick bets between funds don't pay at our costs.
