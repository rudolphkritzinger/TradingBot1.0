# Search round 16: selling insurance on Bitcoin's and ETH's swings. It lost money, dropped

25 December 2026. [Plan](plans/2026-12-25_Search_Round16_plan.md) · scripts `backtests/deribit_data.py`, `backtests/option_round16.py` · [all numbers](2026-12-25_Search_Round16_practice.json) · extra looks: `research/option_round16_details.py`

## In plain words
We sold tickets that pay out when Bitcoin or ETH moves a lot, and hoped that buyers pay too much for them. They didn't. On real prices from September 2017 to 2021, five of the six players lost money, and the sixth earned almost nothing. Nothing was good enough, so 2022 to 2025 stays unopened for options.

## The six players, September 2017 to 2021
Main setting, each sale risking 2.5% of the account at most.

| Player | Sales | Won | Growth a year | Gain for the risk | At double costs |
|---|---|---|---|---|---|
| Crash insurance, monthly | 72 | 92% | 0.8% | **0.45** | 0.21 |
| Crash insurance, weekly | 312 | 88% | -0.7% | -0.17 | -0.75 |
| Standing still, weekly | 293 | 54% | -6.3% | -0.79 | -1.64 |
| Rise tickets, weekly | 319 | 85% | -4.3% | -1.09 | -1.51 |
| Rise tickets, monthly | 72 | 74% | -2.6% | -1.20 | -1.30 |
| Standing still, monthly | 72 | 49% | -4.9% | **-1.63** | -1.94 |

Needed: 1.0 for a partner, or 1.1 times holding for a star. Holding the Nasdaq fund grew 17.2% a year at a 20% drop.

**Winning often isn't earning.** Crash insurance won 9 times out of 10 and still made almost nothing, because one bad month eats many good ones.

## Why it lost
The tickets were not too dear. For "standing still, monthly" the two sold Bitcoin options brought in 16.6% of the coin's price on average, and paid out 18.9%. For ETH it was 19.1% in and 23.9% out.

## What was checked
- Hiding the future changes nothing in the past. The end result of every "standing still" sale, worked out by hand, matches the engine.
- No sale lost more than its limit.
- 0 of 40 searches with players that earn nothing locked a team. _Counted again the same day after a mistake, with the same outcome, see [round 17](2026-12-25_Search_Round17.md)._
- Not in the test: real quotes (only trades were available), and money held in coins instead of dollars.

## What it means
**Grade: Drop.** Still four teams.

**One clue:** if selling these tickets lost in every year, buying them may have paid. That is a new idea that came out of these same years, so it needs its own plan and its own check on 2022 to 2025. That is round 17.
