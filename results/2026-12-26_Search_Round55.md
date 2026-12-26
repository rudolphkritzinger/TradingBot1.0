# Search round 55: a volume knob for the teams. No knob helped in both periods, Drop

26 December 2026, Rudolph's go-ahead. Plan: [round 55](plans/2026-12-26_Search_Round55_plan.md) · script `backtests/knob_round55.py` · numbers: [all teams and knobs](2026-12-26_Search_Round55.json)

## In plain words
We turned each player's volume up or down once a month, and never benched anybody. Turning down the wild ones helped in 2023 to 2025 and hurt in 2020 to 2022. Turning up the ones that did well lately did about nothing, then hurt. So the teams stay as they are.

## The middle team of the six
Growth at the same 20% worst drop, as a multiple of the team as it is now. 1.10 was needed in both periods.

| Knob | July 2020 to 2022 | Better in | 2023 to 2025 | Better in | Beats the knob at random times (95% needed) |
|---|---|---|---|---|---|
| Less when wild | **0.95** | 2 of 6 teams | 1.096 | 6 of 6 | 36%, then 86% |
| More when doing well | 1.01 | 3 of 6 | **0.94** | 2 of 6 | 64%, then 46% |
| Both | 1.03 | 4 of 6 | **0.98** | 3 of 6 | 59%, then 67% |

## Team C and the version without fees
| Growth a year at the same drop | 2020 to 2022 now | Less when wild | 2023 to 2025 now | Less when wild |
|---|---|---|---|---|
| Team C | 47.1% | 55.8% | 67.8% | 71.3% |
| Team C without fees | 30.3% | 38.2% | 57.5% | 62.6% |

Here the knob was better in both periods. **Not a reason to use it:** these are two of six teams and nearly the same team, picked out afterwards, and the lead held in only 55% to 66% of reshuffled histories (80% needed).

## The slow knob the teams already have
Every month each player gets an equal share of the risk of the past year. Shares that never change did better in 2020 to 2022 in all six teams, and worse in 2023 to 2025 in all six. So sizing by wildness is not a clear gain in either form. The teams in the paper race are locked and don't change.

## What we learn
- **How well a player did lately says nothing about the coming month.** Leave that alone.
- Sizes are not where the gain is. New earners are.
- The years were all seen before, so even a pass would only have led to the paper race.
