# Plan: search round 33, preferred shares that fall behind their twins

Written 26 December 2026, before any result was seen. Script: `backtests/preferred_round33.py` (engine of round 31, `backtests/closed_round31.py`), data: `backtests/preferred_data.py`. Every number here is Claude's choice unless it links to a source.

## In plain words
A preferred share pays a fixed dividend, like a bond that trades on the exchange at about $25. One bank can have ten of them that are nearly the same. Small savers own most of these papers, and when one of them is in a hurry, a paper can fall while its twin doesn't. It's like two identical tins of beans on different shelves, one of them marked down. We buy the marked-down tin and bet against index funds, so that the market's direction matters little.

## The four players

| Player | Buys | Main setting | Two neighbours |
|---|---|---|---|
| Twin | the fifth that fell furthest behind the other papers of the same company, renewed weekly | past 21 days | 10; 42 |
| Rebound | the fifth that fell furthest behind the ten papers that move most like it, renewed weekly | past 21 days | 10; 42 |
| Cheap | the same over a year, renewed monthly | 250 days | 125; 375 |
| January | the fifth that lost most this year, which savers sell for tax in December, held until the end of January | from 10 weekdays before New Year | 5; 15 |

That is 12 versions. January is the player that came close in [round 31](../2026-12-26_Search_Round31.md), now on other papers.

- **Twin, Rebound and Cheap keep a paper** until it is among the best 30%. Selling at the middle would cost 3.9% a year for Twin. I changed that before seeing any result.
- **The bet against index funds** uses five of them: US shares, long and company bonds, risky bonds, and preferred shares.
- **Decided at one close, traded at the next.**
- **Costs, worked out before any result:** Twin 2.7% a year, Rebound 2.4%, Cheap and January 0.4%. That is 0.15% for every dollar of these papers traded, 0.02% for index funds, and 0.5% a year for selling index funds short.
- **Only papers that trade $100,000 a day or more,** at most 5% of the money in one: 134 of them in 2017, 256 in 2020.
- **No hard stop yet.** A bot built on this would need one, and a daily loss cap and a kill switch.

## Prices
- **Search:** 2017 to 2020, with papers that later disappeared. So the crash of March 2020 is in it.
- **A second old stretch, which must earn too:** 2012 to 2016. Those prices only hold papers that still traded in 2017, which flatters anything that buys losers. So a good result there proves little, but a bad one counts.
- **One check, only for a locked team:** 2021 to 2025. 2026 is never downloaded.

## Pass bar
Teams of 1 to 4 players, at most 3 locked.

**As a helper for the Bitcoin bot:** gain for the risk 1.0 or more, 0.7 at double costs, 0.8 for the middle neighbour, at most 0.30 alike with the S&P 500, a profit in 60% of the years.
**As a star:** gain for the risk 0.70, growth at least 1.1 times holding the S&P 500 at the same 20% worst drop, ahead at double costs too, and at least half the neighbours ahead.
**Both:** gain for the risk 0.5 or more with every trade one more day late, at least 0.2 higher than owning all of these papers with the same bet against index funds, and 0.3 or more in 2012 to 2016.

**The check, once.** A helper needs 0.7, and 0.5 at double costs, at most 0.30 alike with the S&P 500 and the Bitcoin bot, a better result for the bot beside it, a profit in 60% of the years, 0.35 one more day late, and more than owning all of them. A star must grow 1.1 times holding, and beat it at double costs. A team that meets both bars sits both exams.

**Luck:** the same search is repeated 40 times with players that earn nothing.

## Traps
- **The last price may not be a real one.** These papers trade little, so a "fall" can be one small order at the low side of the gap between buying and selling. That is the main reason for the lines on double costs and on one more day late.
- **Four search years are few,** and the rebound after March 2020 can flatter everything. I report each year.
- **At 10 to 100 times the size,** this breaks early: at $100,000 a day, one order should stay under a few thousand dollars.
