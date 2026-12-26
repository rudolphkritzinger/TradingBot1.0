# Plan: search round 54, bet against freshly launched theme funds

Written 26 December 2026, before any result was seen. Script: `backtests/themes_round54.py`.

**In plain words:** a fund company launches a robot fund when everybody talks about robots. By then the shares are often dear, and the buyers come in near the top. We bet against young theme funds, and own the S&P 500 fund against it so that the market's direction matters little.

**Why it could last:** fund companies earn from launching what is popular, so they will keep doing it. Our new-coins helper lives on the same habit in coins ([round 12](../2026-12-25_Search_Round12.md)). Researchers have described it for US theme funds, so it is not a secret.

**First choice dropped:** coins with planned releases. I found no free list of past release dates, only of coming ones. The stock version, new companies when insiders may first sell, failed in [round 20](../2026-12-25_Search_Round20.md).

## The players
| Player | What it does | Settings (main first) |
|---|---|---|
| Young | Bet against all theme funds between 3 months and this age | 36 months; 24, 48 |
| Young against old | The same, and own theme funds older than 4 years instead of only the S&P 500 | 36; 24, 48 |
| Crowded | Bet against theme funds, of any age, whose daily trading grew most in a year | top 33%; 20%, 50% |

A theme fund: moves with the market (0.5 to 2.5 times), has at least 10% a year of swing of its own, and trades at least $1 million a day. Closed funds are included. At least 5 funds, at most 10% of the account each. Changed once a month, a day after month end. Costs 0.10% a side, borrowing 5% a year. 9 versions, 7 teams.

## Years
Old: 2017 to 2018 and 2019 to 2020. Kept aside: 2021 to 2025, only for a locked team. 2026 stays closed.
**An honest note:** while looking for data today I saw total price changes for 2016 to 2025 of about 25 raw material and currency funds. They are not theme shares, but uranium (URA) could count as one. Everybody also knows that some hot theme funds crashed in 2022, so the check is friendlier than it should be.

## The bar on old prices (unchanged, `judge_together`)
- **Helper:** gain for the risk at least 1.1 (2.2 divided by the root of four years), at least 0.5 at double costs, moves with the S&P 500 at 0.30 or less.
- **Star:** gain for the risk 0.7, at least 1.1 times holding at the same worst drop, at least 10% a year, ahead at double costs.
- Always: each stretch 0.3, 0.35 when a day late, neighbours 80% as good, 60% good years, beats 95% of theme funds drawn by chance. At most two locked.

**The one check, unchanged:** helper 0.7, 0.5 at double costs, 0.30 or less with market and bot, helps the bot; always 0.35 late, 60% good years, beats 90% of random draws.

## Traps
- Few young funds at a time: often only 5 to 15, and in some months too few to trade. A count of the funds, without any result, showed that a 24-month limit would leave most of 2019 empty, so the main setting is 36 months.
- In wild months such as spring 2020 the list also lets in ordinary new funds that follow no theme.
- Young funds can be hard or dear to borrow. 5% is my guess.
- 2020 was the best year ever for theme funds, so this bet should have hurt then.
