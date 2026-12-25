# Search round 22: two prices for the same thing. One near miss, refined, missed its check, dropped

25 December 2026. Plans: [round 22](plans/2026-12-25_Search_Round22_plan.md), [refining round](plans/2026-12-25_Fee_Gap_v2_plan.md) · scripts `backtests/twin_round22.py`, `backtests/twin_round22b.py` · data `backtests/twin_data.py` · numbers: [round 22](2026-12-25_Search_Round22_practice.json), [refined](2026-12-25_Fee_Gap_v2_practice.json), [check](2026-12-25_Fee_Gap_v2_check.json) · extra looks: `research/twin_round22_details.py`, `research/fee_gap_v2_details.py`

## In plain words
Binance has two futures markets for the same coin. When their fees differed, we owned the coin on one and sold it on the other, and kept the difference. Up to 2022 that worked very well. From 2023 the fees on both markets became almost the same, so there was nothing left to collect, and costs turned it into a loss.

## The four players, up to 2022
Main setting, at most $3 a side per $1 of account, growth above cash.

| Player | Trades | Growth a year | Gain for the risk | At double costs |
|---|---|---|---|---|
| The same coin on two futures markets | 472 | **9.4%** | **2.71** | 0.56 |
| Digital dollars below one dollar | 111 | 1.7% | 0.33 | -0.30 |
| Wrapped coins below their usual price | 88 | -0.4% | -0.13 | -1.78 |
| Two kinds of shares of one company | 589 | -3.6% | -1.13 | -3.26 |

A partner needed 1.0, and 0.70 at double costs. The first player missed only that last line. Growth is averaged over all of 2017 to 2022, although it only started in November 2020.

**Digital dollars:** the gap is mostly smaller than the costs, and TerraUSD's fall in 2022 took 3.7% of the account at the normal size. **Shares:** the two kinds do meet again, but by less than it costs to trade both.

## The refining round
It waited for a difference of 20% a year, skipped coins that trade too little and paid for the deposit.

| | Up to 2022 | Check, 2023 to 2025 | Needed in the check |
|---|---|---|---|
| Gain for the risk | 2.58 | **-1.16** | 0.70 |
| At double costs | 0.84 | **-2.86** | 0.50 |
| Moves with the Bitcoin bot | - | 0.02 | 0.30 or less |
| Beside the bot (bot alone 1.21) | - | **0.04** | better than the bot alone |
| Years with a gain | 3 of 3 | **1 of 3** | 2 of 3 |

**Why it stopped working,** in % a year of the money on one side:

| | 2021 | 2022 | 2023 | 2024 | 2025 |
|---|---|---|---|---|---|
| Fees collected | 16.6 | 10.5 | 1.6 | 2.2 | 4.7 |
| Price differences | 0.2 | 4.6 | -0.7 | 0.0 | 2.0 |
| Costs | -6.7 | -8.0 | -3.5 | -3.8 | -3.0 |
| Interest missed on cash | 0.0 | -1.2 | -1.4 | -1.7 | -2.1 |

## What was checked
- Hiding the future changes nothing in the past.
- A second calculation of the round 22 version, coin by coin, differs by at most 0.09% on a single day. The cause I expect is rounding when both fees are exactly equal, because the refined version has a clear stopping line for that.
- Fees before July 2022 were worked out from five-minute prices. Against the real fees of July to December 2022 the middle miss is 0.0017% a day.
- 0 of 40 searches with players that earn nothing locked a team, in both rounds. That count can't see an edge that fades, and this one faded.

## What it means
**Grade: Drop**, 15 versions in all. Still four teams. The years 2023 to 2025 are now used for differences between fees. For the other three players they stay unopened.

**A warning for our four teams:** all of them also collect fees on coins. This is a different fee income, but it shows how fast such money can dry up. The paper race should follow the fees separately.
