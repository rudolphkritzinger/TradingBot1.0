# Search round 44: Bitcoin trades within one day. A small push is there, but costs eat it, dropped

26 December 2026. Plan: [round 44](plans/2026-12-26_Search_Round44_plan.md) · script `backtests/daytrade_round44.py` · numbers: [2013 to 2022](2026-12-26_Search_Round44_practice.json)

## In plain words
Bitcoin does tend to keep walking the way it started the day, on both old stretches. But only by about 0.1 to 0.2% a trade, and getting in and out costs about that much. It's like earning ten cents on every sale and paying ten cents for the bag. Nothing met the bar, so 2023 to 2025 stays unopened for this idea.

## Results, main settings
Average trade before costs, and the gain for the risk after costs (0.70 was needed on both stretches).

| Player | 2013 to March 2018: before costs | after costs | April 2018 to 2022: before costs | after costs |
|---|---|---|---|---|
| Range: leaves the first 7 hours' range | 0.19% | **0.02** | 0.14% | **0.62** |
| Follow a large hour | -0.07% | -0.84 | 0.15% | 0.78 |
| Morning: the first 12 hours | 0.16% | -0.63 | 0.10% | 0.13 |
| US share market opening | 0.02% | -2.24 | 0.14% | 0.44 |
| Fade a large hour | -0.33% | -2.41 | 0.00% | -0.72 |

- Costs were 0.20% a trade on the first stretch and 0.10% on the second.
- **Best team by its weaker stretch: Range alone,** 0.02 and 0.62. It lost 23% in 2021 and 18% in 2022, at our trade size.
- Follow looked fine on 2018 to 2022 (0.78), but lost in five of the six years of the first stretch.

## What was checked
- Hiding later days, or scrambling the rest of the day after the entry, changes no decision, for all 15 versions.
- **Luck:** 0 of 40 searches with coin-toss directions locked a team.
- 23 teams were tried.

## What it means
**Grade: Drop**, 15 versions. Still four teams. The small push in the direction of the day fits what the Bitcoin bot already does: it follows moves too, but holds for days, so it pays the cost once for a much larger move. **I'm leaving trades within one day alone** unless one earns well over 0.2% before costs.
