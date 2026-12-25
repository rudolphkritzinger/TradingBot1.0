# Plan: search round 17, buying tickets on Bitcoin's and ETH's big moves

Written 25 December 2026, after [round 16](../2026-12-25_Search_Round16.md) and before any version was run. Script: `backtests/option_round17.py`.

## In plain words
Round 16 sold tickets on big moves and lost, year after year. So this round buys them. A ticket costs a small amount, and that is all we can ever lose. Most tickets end worthless. A few pay many times their price.

## Where the idea comes from, and why that matters
It came out of the results of September 2017 to 2021. So a good result on those years proves nothing: we already half know it. **The only real test is the check on 2022 to 2025,** which no option test has touched.

Is there a reason it should work? Coins move in jumps, and in 2017 to 2021 the sellers of options may not have asked enough for that. Against it: in most markets option buyers lose over time, and by 2022 far more professionals were selling. So I expect it to be weaker in the check.

## Six players, three settings each (18 versions)
| Player | Buys | Settings: distance from the price |
|---|---|---|
| Any big move, monthly | A put and a call | 0, 0.4, 0.8 |
| Big rise, monthly | A call | 0.5, 0, 1.0 |
| Big fall, monthly | A put | 0.5, 0, 1.0 |
| The same three, weekly | | same |

Distances, prices, costs, dates and coins are those of [round 16](2026-12-25_Search_Round16_plan.md). Every purchase costs at most 2.5% of the account, shared equally between Bitcoin and ETH. Always held to the end.

## Pass bar
The same as in round 16, for the search (September 2017 to 2021) and for the one check (2022 to 2025), with two additions that only make it harder:
- A locked team must keep a gain for the risk above 0 in the search **without its best 3 months**. Otherwise it is one lucky jump.
- For a team that passes the check I also show how it moves with the Bitcoin bot. The bot lives off big moves too, so a team that only copies it adds nothing (0.30 or less for a partner, 0.60 for a star).

## Traps
- **Few big winners decide everything.** About 50 months is a small sample for that.
- The real gap between buying and selling is a guess, and buyers of far-away tickets pay the most for it.
- Can a South African resident trade options at Deribit? Checked first if something passes.
- 2026 stays locked.
