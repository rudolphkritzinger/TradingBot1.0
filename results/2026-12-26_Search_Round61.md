# Search round 61: the Bitcoin bot's signals with options. Far worse than the bot itself, Drop

26 December 2026. Plan: [round 61](plans/2026-12-26_Search_Round61_plan.md) · script `backtests/ticket_round61.py` · numbers: [old prices](2026-12-26_Search_Round61_practice.json)

## In plain words
The tickets did cap every loss, but they cost so much that most of the bot's gain went to whoever sold them. The bot's plain way, buy and set a stop, is much cheaper. The option prices of 2022 to 2025 stay unopened.

## Growth a year at the same 20% worst drop
| | March 2018 to March 2020 | April 2020 to 2021 |
|---|---|---|
| **The bot as it is** | **77.6%** | **38.5%** |
| Tickets near the price, alone | 15.7% | -5.9% |
| Tickets further away, alone | 16.7% | -1.3% |
| Bot and near tickets, half each | 48.1% | 7.5% |
| Bot and further tickets, half each | 60.4% | 13.0% |

- 1.1 times the bot was needed in both periods. No version came near, and no neighbour did either.
- In reshuffled histories the best version was ahead of the bot at most 5% of the time (80% needed).
- Nothing was locked, so there was no check and no luck count.

## What we learn
- The stop is the cheaper insurance. A stop costs nothing until it is hit, a ticket costs money every day.
- The bot holds for about 3 days (middle trade). A ticket for a month is bought and sold again long before it can pay off, so its price gap is paid too often.
- This also answers round 17 from the other side: a good signal doesn't rescue dear options.

## Traps
- 188 of the 196 trades had a usable near ticket, 187 a further one. The missing ones are mostly in 2018 and count as no trade.
- Before writing the plan I had seen, while testing the program, that the swings the options were priced for were larger than the swings that came. So I expected tickets to be dear. No profit figure was seen.
- The growth figures of the bot are at a size fitted to a 20% worst drop afterwards, not what the demo account would earn.
