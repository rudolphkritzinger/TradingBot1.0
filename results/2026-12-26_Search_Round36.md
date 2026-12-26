# Search round 36: be the shop, not the customer. We only got filled when we were wrong, dropped

26 December 2026. Plan: [round 36](plans/2026-12-26_Search_Round36_plan.md) · scripts `backtests/shop_round36.py`, `backtests/odds_data.py` · numbers: [search](2026-12-26_Search_Round36_practice.json) · extra looks: `research/shop_round36_details.py`

## In plain words
We waited with standing orders on Kalshi, like a shop with price tags. But a shop that checks its tags once an hour gets emptied when news comes: the others buy exactly what we priced wrong. What we bought at 74 cents came true only 67 times in 100. Every version lost, in every year. So nothing was locked, and 2024 and 2025 stay unopened.

## The search, July 2021 to 2023
| Waits to buy | Orders | Filled | Won | Price paid | Gain for the risk |
|---|---|---|---|---|---|
| Long shots, 15 cents or less | 34,370 | 8,255 | 5.6% | 7.6 cents | -3.86 |
| What fell 5 cents within the hour | 21,021 | 9,848 | 34.7% | 40.1 cents | -4.82 |
| The likely side, 50 cents or more | 76,684 | 16,338 | 66.7% | 73.8 cents | -11.85 |
| *Everything* | 151,978 | 23,426 | | | *-8.08* |

The neighbours scored between -3.33 and -12.20.

## Was my rule for filled orders too strict?
I only counted an order when a later trade went *through* our price, which picks the bad moments. So I also looked at the kindest case: filled as soon as the price touches ours, first in the queue, no fee. **It still loses,** with every player: between -1.07 and -10.62 for the risk. The truth lies between the two, and both lose.

## What was checked
- Hiding the future changed 0 of 50,496 decisions.
- The luck count wasn't run, because no version earned anything.

## What it means
**Grade: Drop**, 15 versions. Still four teams.

The cent that hurried buyers pay goes to shops that change their price tags within seconds. An order that waits an hour can't earn it. A faster shop would need live order books and a program that competes with professionals, and little money fits in these markets. I'd leave Kalshi alone.
