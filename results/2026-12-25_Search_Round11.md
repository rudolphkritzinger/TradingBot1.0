# Search round 11: buy some US stocks, sell others short. Nothing came close

25 December 2026. [Plan](plans/2026-12-25_Search_Round11_plan.md) · script `backtests/stock_round11.py`, data `backtests/stock_data.py` · [numbers](2026-12-25_Search_Round11_practice.json)

## In plain words
We bet on differences between big US companies instead of on the market's direction. That worked in one sense: the results hardly moved with the stock market. But they hardly earned anything either. For big, heavily traded companies, these well-known patterns were too weak to pay for the trading, or swung wildly from year to year.

## Result, 2017 to 2020
Main settings. Growth a year above cash; "risk pay" is gain divided by swings.

| Player | Growth at a 20% worst drop | Risk pay | Risk pay at double costs | Best and worst year, $1 on each side |
|---|---|---|---|---|
| Strong against weak | 3.2% | 0.27 | 0.21 | +35% / -18% |
| Near against far from the year's high | 2.6% | 0.29 | 0.21 | +11% / -5% |
| A week's losers, without big news | 0.6% | 0.12 | -0.33 | +15% / -12% |
| No jumps against big jumps | 0.3% | 0.08 | -0.08 | +24% / -29% |
| A week's losers against winners | -0.2% | 0.01 | -0.42 | +9% / -12% |
| Calm against wild stocks | -0.9% | -0.13 | -0.21 | +32% / -43% |
| A month's losers against winners | -2.6% | -0.18 | -0.33 | +4% / -22% |
| Ride big news for weeks | -4.0% | -0.43 | -0.77 | +1% / -7% |
| **Best team** (strong + near the high) | **3.4%** | 0.31 | 0.24 | |
| Holding SPY | 8.1% | 0.78 | | |
| Holding the Nasdaq fund | **18.2%** | 1.14 | | |

Only two of the eight players still earned money at double costs, so there were 3 teams to judge. **0 beat holding, 0 over the bar, 0 good enough as a partner for the bot** (needed: 1.0 for the risk taken). Nothing was locked, so **2021 to 2025 was not opened**.

## Why
1. **Costs eat the fast ideas.** The weekly player trades about 0.69 dollars a day for each dollar on a side. That costs almost 9% a year.
2. **2020 broke "calm against wild".** It made 32% in 2017, then lost 43% in 2020, when wild stocks such as electric cars and vaccine makers ran away.
3. **Riding big news lost in three of the four years.** Big companies' news seems to be priced in at once.

## What was checked
- Hiding the future changes nothing in the past, and a second calculation with plain loops agrees.
- 174 spin-off nights, a day with wrong opening prices and two failed banks were corrected before any result was seen.
- The 40 luck searches were not run, because there was nothing locked to compare them with.
- The results move with stocks by at most 0.14 in either direction, so the hedge works.

## Limits
- Four years is short. A free set of S&P 500 companies back to 1970 exists on GitHub, but its price file can't be downloaded from here. These players are far from the bar, so more years would probably not rescue them.
- The two losing kinds (a month's losers, big news) might look like winners turned around. That is hindsight, so it was not tested.

**Grade: Drop.**
