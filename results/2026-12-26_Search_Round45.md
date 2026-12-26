# Search round 45: one coin against Bitcoin. Strong up to 2022, nothing since, dropped

26 December 2026. Plan: [round 45](plans/2026-12-26_Search_Round45_plan.md) · scripts `backtests/ratio_round45.py`, `backtests/ratio_data.py`, `backtests/two_stretch.py` · numbers: [2018 to 2022](2026-12-26_Search_Round45_practice.json), [check](2026-12-26_Search_Round45_check.json) · extra looks: `research/ratio_round45_details.py`

## In plain words
Betting on which coin beats Bitcoin worked in every version from 2018 to 2022, and it hardly noticed whether the market rose or fell. It was one of the best-looking ideas of the whole search. Then came the check: from 2023 to 2025 it earned about nothing. The race still has winners, but they no longer keep winning long enough to pay us.

## The three locked teams
Gain for the risk, after costs.

| Team | 2018 to June 2020 | July 2020 to 2022 | **Check: 2023 to 2025** | Growth a year on the check, at a 20% worst drop |
|---|---|---|---|---|
| Breakout + Average | 1.30 | 1.03 | **-0.01** | -1.2% |
| Breakout + Push | 1.40 | 0.87 | **-0.19** | -3.3% |
| Average + Push | 1.31 | 0.79 | **0.32** | 5.1% |
| *Needed* | *0.70, and 1.0 on average* | *0.70* | *0.70* | |
| *Holding Bitcoin* | *0.21* | *0.69* | *1.42* | *42.1%* |
| *The Bitcoin bot* | | | *1.21* | *42.6%* |

All three missed on the gain for the risk, double costs, trades a day later, random dates and helping the bot. They beat only 11% to 41% of the copies with random dates.

## What was checked
- Hiding the future changes nothing in the past, for all 9 versions.
- **Luck:** 0 of 40 searches with random dates locked a team. So 2018 to 2022 was probably no accident. **The luck count can't see an edge that later fades.**
- It wasn't one coin: up to 2022, two thirds of the coins earned, and leaving out the two best still left 0.42 to 1.15.
- A plain recalculation of Average came out nearly the same (0.96 alike, where 1 is identical).
- In 2018 to June 2020 nearly all of the profit came from betting **against** coins, which was hard to do for real at that time.

## What it means
**Grade: Drop**, 9 versions. Still four teams. It joins a row of coin ideas that looked good up to 2022 and then failed: rounds [7](2026-12-25_Search_Round7.md), [15](2026-12-25_Search_Round15.md), [22](2026-12-25_Search_Round22.md), [29](2026-12-25_Search_Round29.md) and [42](2026-12-26_Search_Round42.md). **From now on, a new coin idea needs a reason why it would still work after 2022, written down before the test.**
