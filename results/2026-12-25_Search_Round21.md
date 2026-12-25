# Search round 21: bonds and share indices of different countries. Too weak, dropped

25 December 2026. [Plan](plans/2026-12-25_Search_Round21_plan.md) · script `backtests/rates_round21.py` · [all numbers](2026-12-25_Search_Round21_practice.json) · extra looks: `research/rates_round21_details.py`

## In plain words
We owned the government bonds and share indices that looked best and sold the ones that looked worst. The gains were tiny. Even without any costs, no player came close to the bar, so nothing was locked and 2010 to March 2024 stays unopened.

## The players, 1990 to 2009
Gain for the risk taken, main setting. A partner needed 1.0 with costs, a star 0.70.

| Player | Without costs | With costs | Double costs |
|---|---|---|---|
| Strong against weak bonds | 0.51 | **0.29** | 0.06 |
| Share indices that fell behind | 0.17 | 0.06 | -0.04 |
| Bonds that pay most for waiting | 0.25 | 0.03 | -0.20 |
| Short-term against long-term bonds | 0.27 | 0.01 | -0.25 |
| Share indices that pay most for waiting | 0.10 | -0.02 | -0.14 |
| Strong against weak share indices | 0.08 | -0.15 | -0.37 |

Only strong against weak bonds earned at double costs, so it was the only "team". It grew 1.1% a year at a 20% worst drop. Holding the S&P 500 future grew 1.3% a year above cash, with a gain for the risk of 0.27. Its two neighbours reached only 0.09 and 0.11, so the main setting looks lucky.

## What was checked
- Hiding the future changes nothing in the past. A second calculation of the bond player in plain loops gives the same daily results.
- 0 of 40 searches with players that earn nothing locked a team.
- **Costs are a guess:** half the spread of 2024, doubled. They eat a lot here because short-term rates need big positions. The bond players trade 171 to 195 times the account a year, mostly moving from one contract to the next. But without any costs the best is 0.51, still short of both lines.
- **Few markets:** 7 to 10 bonds and rates, and 3 to 9 share indices. With more countries the ideas might do better. Our free prices don't have them that far back.

## What it means
**Grade: Drop**, 18 versions. Still four teams. Together with [round 14](2026-12-25_Search_Round14.md) this covers raw materials, currencies, bonds and share indices against each other: none was strong enough to help.
