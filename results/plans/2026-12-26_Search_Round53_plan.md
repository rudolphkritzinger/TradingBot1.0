# Plan: search round 53, what else can stand beside the Nasdaq fund and the bot

Written 26 December 2026, before any result was seen. Script: `backtests/beside_round53.py`. It follows [change 2 of the search method](../../docs/search-scorecard.md): start from something that already works and add to it.

**In plain words:** [round 51](../2026-12-26_Search_Round51.md) let one horse run beside the fund. Now we see if a second one helps too.

## What is added
The whole account stays in the Nasdaq fund. Beside it runs the Bitcoin bot at 0.43% risk a trade, as in round 51. On top of that:
| Addition | Size, fixed now | Neighbours |
|---|---|---|
| ETH bot | 0.43% risk a trade | half, one and a half times |
| Bitcoin and ETH funding fees | half the account. The coins are bought with borrowed money at 1% a year above cash | same |
| New-coins helper (round 12) | half the account, long and short together | same |
| All three | the same sizes together | same |

Four versions, and the same four **without the Bitcoin bot**, to see what leans on it. Eight in total. No choice of sizes by fitting.

## Bar
In **both** stretches, July 2020 to 2022 and 2023 to 2025, against the same mix without the addition:
- at least 1.1 times the growth at the same 20% worst drop;
- ahead at double costs, with half the fees, and at both neighbouring sizes;
- ahead in 80% of reshuffled histories.

## What a pass means
**All these years were seen before,** and these players were chosen with them in view. So a pass earns a place in the paper race on 1 January, nothing more. It doesn't count to the 5 to 10 teams. 2026 stays closed.

## Traps
- Eight versions on seen years: one could pass by luck.
- The Nasdaq fund brings most of the risk. A good addition can look small beside it.
- More earners need more borrowed money and more accounts. The margin for all of them at once isn't tested here.
- Fees and new coins need a crypto exchange, which can fail.
