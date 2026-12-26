# Plan: search round 46, country funds that trade while their own market sleeps

Written 26 December 2026, before any result was seen. Script: `backtests/country_round46.py`, judging in `backtests/two_stretch.py`. Every number is Claude's choice.

## In plain words
A fund full of Japanese shares trades in New York while Tokyo is asleep. During those hours there is little news from Japan, so its price moves mostly on the mood of American traders. When Tokyo wakes up, the price may be put right. We buy the funds that American mood pushed down more than their neighbours, and sell short the ones it pushed up.

## The three players

| Player | Bet | Main | Neighbours |
|---|---|---|---|
| Daytime | funds that rose most between New York's opening and close fall back, and the other way round | past 5 days | 2; 10 |
| Whole | the same, counting the nights too | past 5 days | 2; 10 |
| Night | funds that rose most while New York slept, on news from home, go on rising | past 5 days | 2; 10 |

That is 9 versions.

- **Funds:** 12 of Asia and Australia and 12 of Europe, Turkey and South Africa. Each is compared only with its own group. A fund counts once $1 million a day is traded in it.
- **Money:** half a dollar per group; as much owned as sold short.
- **Decided at the close, traded at the next opening.** Costs are 0.05% per dollar traded plus 1% a year for selling short. **That is 6 to 13% a year per dollar,** so costs are the main enemy.

## Prices
**Search on two stretches:** July 2005 to 2010, and 2011 to October 2017. **One check:** 2018 to 2025, not downloaded yet. These funds were only used before in the monthly leader switcher (round 10), a different kind of idea. **2026 stays locked.**

## Pass bar
The same as in [round 45](2026-12-26_Search_Round45_plan.md), with the S&P 500 fund in place of Bitcoin. "Later" here means trading at the close instead of the opening. The luck count is the same too.

## Traps
- **The opening price** can be hard to get in small funds.
- **Funds that closed** are missing from the old years. All 24 names still existed in 2017.
- **At 10 to 100 times the size:** the small European funds break first.
- **Platform:** a stock broker that lends funds for selling short, such as Interactive Brokers.
