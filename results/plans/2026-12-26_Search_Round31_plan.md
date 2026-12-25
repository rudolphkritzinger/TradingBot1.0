# Plan: search round 31, closed-end funds that sell too cheaply

Written 26 December 2026, before any result was seen. Script: `backtests/closed_round31.py`, data: `backtests/closed_data.py`. Every number here is Claude's choice unless it links to a source.

## In plain words
A closed-end fund is a box of shares or bonds that itself trades on the exchange. You'd expect the box to cost what is inside, but it often costs less. Mostly small savers own these funds, and when they are in a hurry they sell the box too cheaply. Big investors mostly stay away, because the funds are too small for them. We buy the boxes that fell without their neighbours falling, and bet against index funds for the rest. So we earn if the box catches up, whatever the market does.

## The four players

| Player | Buys | Main setting | Two neighbours |
|---|---|---|---|
| Rebound | the fifth that lagged its ten nearest neighbours in the past weeks, renewed weekly | 21 days | 10; 42 |
| Cheap | the same over a year, renewed monthly | 250 days | 125; 375 |
| January | the fifth that lost most this year, which savers sell for tax in December, held until the end of January | from 10 weekdays before New Year | 5; 15 |
| Panic | all funds, after they fell together against the index funds | 60 days | 30; 120 |

That is 12 versions. Rebound and Cheap keep a fund until it has left the lowest half, which roughly halves the trades.

- **Neighbours** are the ten funds that moved most like it over the past 250 days.
- **The bet against index funds** uses seven of them (US shares, long and company bonds, risky bonds, city bonds, emerging markets, energy), in the mix that moved like the funds over the past 250 days.
- **Decided at one close, traded at the next.** Teams must also survive one more day of delay.
- **Costs, worked out before any result:** 0.3% to 2.7% a year. That is 0.10% for every dollar of closed-end funds traded, 0.02% for index funds, and 0.5% a year for selling index funds short.
- **Only funds that trade $300,000 a day or more,** at most 5% of the money in one. That gives 121 funds in 2006 and about 200 in 2016.
- **No hard stop yet.** A bot built on this would need one, and a daily loss cap and a kill switch.

## Prices
- **Search:** July 2006 to 2016, so 2008 and part of 2010 to 2019 are in it.
- **One check, only for a locked team:** 2017 to 2025.
- **2026 is never downloaded.**
- Prices include dividends. We don't have the value of what is inside each box, so "too cheap" is measured against the neighbours.

## Pass bar
Teams of 1 to 4 players, at most 3 locked.

**As a helper for the Bitcoin bot:** gain for the risk 1.0 or more, 0.7 at double costs, 0.8 for the middle neighbour, at most 0.30 alike with the S&P 500, a profit in 60% of the years.
**As a star:** gain for the risk 0.70, growth at least 1.1 times holding the S&P 500 at the same 20% worst drop, ahead at double costs too, and at least half the neighbours ahead.
**Both:** gain for the risk 0.5 or more with every trade one more day late, and at least 0.2 higher than owning all of these funds with the same bet against index funds. Otherwise the picking adds nothing.

**The check, once.** A helper needs 0.7, and 0.5 at double costs, at most 0.30 alike with the S&P 500 and the Bitcoin bot, a better result for the bot beside it, a profit in 60% of the years, 0.35 one more day late, and more than owning all funds. A star must grow 1.1 times holding, and beat it at double costs. A team that meets both bars sits both exams.

**Luck:** the same search is repeated 40 times with players that earn nothing.

## Traps
- **Funds that died before 2017 are missing from the search years.** A fund that closes usually pays out what is inside, so this may hide gains as well as losses. The check years include closed funds.
- **Costs are a guess.** In a panic like 2008 the real gap between buying and selling is far wider than 0.10%.
- **Small funds:** at $300,000 a day, a single order should stay under about $10,000. **At 10 to 100 times the size,** this breaks first of everything we have tested.
- **Selling short** needs a broker that lends index funds.
- **Known effects:** the December losers have been written about since the 1990s. The study names are from memory, so I don't quote numbers.
