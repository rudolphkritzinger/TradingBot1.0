# Plan: one refining round for "the same coin on two futures markets"

Written 25 December 2026, after seeing [round 22](../2026-12-25_Search_Round22_practice.json) on 2017 to 2022 and before any result of this version. Nothing after 2022 has been looked at. Script: `backtests/twin_round22b.py`.

## Why a refining round
In round 22 this player had a gain for the risk of 2.71 and grew 9.4% a year above cash, but it missed one line: at double costs it had 0.56, and 0.70 was needed. By our [three grades](../2026-12-23_Three_Grades_regrade.md), an idea that makes money after costs with one clear weakness gets one refining round, with a reason for each change. There is no second one. The bar is not lowered.

## In plain words
Binance has two futures markets for the same coin. On each one, the crowded side pays the other side a fee. When the fees differ, we take the side that is paid more and the opposite side on the other market. The coin's own price then doesn't matter. What's left is the difference between the fees.

## Four changes, each with its reason
| Change | Reason |
|---|---|
| Start only when the difference is 20% a year (was 10%). Neighbours: 15% and 30% | Costs ate a third of the fees in 2021 and four fifths in 2022 (`research/twin_round22_details.py`). **I have already seen that 20% did better on the old prices**, so a good result there proves little |
| Stop when the difference is below 1% a year (was: zero or the other way round) | Both markets often charge exactly the same standard fee, and then rounding decided when to stop |
| Only coins that trade $1 million a day on the coin-paid market and $5 million on the other, in a usual day of the past 30 | The first version also used coins too small to trade |
| Costs up by 0.06% per dollar of position | The coin-paid market wants coins as a deposit. They must be bought and hedged, and round 22 did not count that |

Everything else stays: decide at one close, trade at the next, at most a fifth of the money in one coin and $3 on each side per $1 of account.

## Prices, bar and check
- **Old prices:** the same as round 22, fees from November 2020 to 2022.
- **Bar:** the partner line of round 22. Gain for the risk 1.0, at double costs 0.7, middle neighbour 0.8, 0.30 or less with Bitcoin and the Nasdaq, at least 5% a year above cash.
- **One check on 2023 to 2025,** only if it meets every line. It passes with a gain for the risk of 0.7, 0.5 at double costs, 0.30 or less with Bitcoin and the Bitcoin bot, a better result beside the bot, and at least two of the three years positive. I will also report whether it still earns 5% a year above cash, because below that it's of no use.
- **Any miss means Drop.** 2026 stays locked.

## Traps
- **Fees shrink.** The plain funding fees were high in 2021 and much lower later. The same can happen here.
- **It can't pass as one of the 5 to 10 teams.** It's a steady helper to put beside other players, not a fast grower.
- **Everything sits at one exchange.** If Binance fails, both sides are lost. The test can't show that.
- **A sharp move** can close one side by force while the other side is winning. With $3 a side per $1 this is a real danger, and daily prices don't show it.
- **Access:** I haven't checked whether a South African can trade the coin-paid market.
- **At 10 to 100 times the size:** the smaller coins on the coin-paid market fill up first.
