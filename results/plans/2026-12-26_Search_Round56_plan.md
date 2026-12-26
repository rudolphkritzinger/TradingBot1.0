# Plan: search round 56, companies thrown out of an index

Written 26 December 2026, before any result was seen. Script: `backtests/index_round56.py`.

**In plain words:** when a company is thrown out of the S&P 500, thousands of funds must sell it within a day, whatever the price. It's like a shop that has to clear a shelf tonight. We buy a day later and wait for the price to recover.

**Who keeps paying:** index funds. They may not choose: they must hold what the index holds. That is still true today, and these funds have only grown.

**Why this isn't an old idea again:** single US companies failed in rounds 11, 18, 20 and 50, but there nobody was forced to trade. The idea is well known, though: researchers wrote about it, and the effect for companies that join the S&P 500 has shrunk since the 1990s.

## Data
- Changes in the S&P 500 and the S&P 400 (middle-sized companies) from Wikipedia, read on 26 December 2026.
- Prices of US companies, dead ones included. Of 590 changes between April 2016 and 2020, 463 can be used: 165 companies out, 298 in. The rest were mostly bought by another company, or have no matching price.
- A company that moves up from the 400 to the 500 doesn't count as thrown out, and one that moves down doesn't count as new.

## The players
| Player | What it does | Held for (main first) |
|---|---|---|
| Out | Buy each company thrown out, at the close of its first day out | 126 trading days; 63, 252 |
| New | Bet against each company that joins, same moment | same |
| Both | The two together | same |

Each position is 2% of the account, all together at most 100%. The market is hedged with a fund of small companies (IWM). Costs 0.10% a side, borrowing 1% a year. 9 versions, 7 teams.

## Years
Old: July 2016 to September 2018, and October 2018 to 2020. Kept aside: 2021 to 2025, only for a locked team. 2026 stays closed.

## The bar on old prices (unchanged, `judge_together`)
- **Helper:** gain for the risk at least 1.04 (2.2 divided by the root of four and a half years), at least 0.5 at double costs, moves with the S&P 500 at 0.30 or less.
- **Star:** gain for the risk 0.7, at least 1.1 times holding at the same worst drop, at least 10% a year, ahead at double costs.
- Always: each stretch 0.3, 0.35 when a day late, neighbours 80% as good, 60% good years, beats 95% of companies of similar size drawn by chance on the same days. At most two locked.

**The one check, unchanged:** helper 0.7, 0.5 at double costs, 0.30 or less with market and bot, helps the bot; always 0.35 late, 60% good years, beats 90% of the chance draws.

## Traps
- Companies thrown out are often in trouble. Some go to zero, and there is no hard stop here.
- 2020 can carry everything: fallen companies jumped after the crash. I look at the years one by one.
- Wikipedia's list for the S&P 400 has gaps, and it was written afterwards.
