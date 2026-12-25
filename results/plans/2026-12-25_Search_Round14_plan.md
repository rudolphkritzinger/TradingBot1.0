# Plan: search round 14, raw materials and currencies against each other, on 34 years

Written 25 December 2026, before any version was run. Script: `backtests/futures_round14.py`.

## In plain words
When a raw material is scarce, people pay more for it today than for delivery in six months. Owners who can wait are paid for that. So we own the scarce ones and bet against the plentiful ones, for the same risk. With currencies it is similar: own the ones that pay high interest, sell the ones that pay little. These rewards have a reason to exist, don't depend on Bitcoin, and can be tested on far more years than coins.

## Data
Daily futures prices from [pysystemtrade](https://github.com/robcarver17/pysystemtrade) (free, ends 28 March 2024, commit bbf5cf8). It holds two contract months per market, which is what "scarce or plentiful" needs. Markets were chosen by kind and one contract per market, without looking at results:
- **25 raw materials:** sugar, soybean oil, cocoa, cotton, soybean meal, live cattle, corn, wheat, lean hogs, feeder cattle, soybeans, red wheat, coffee, orange juice, silver, platinum, gold, palladium, copper, heating oil, gasoline, gasoil, two crude oils, US natural gas.
- **12 currencies against the dollar:** CAD, CHF, GBP, JPY, AUD, EUR, MXN, NZD, NOK, SEK, ZAR, BRL.

## Seven players, three settings each (21 versions)
The first setting is the main one. The other two only show whether the neighbourhood holds up.

| Player | Own / sell | Settings |
|---|---|---|
| Scarce against plentiful | Highest third by price gap between two contract months, averaged so that seasons cancel out | 250, 120, 375 trading days |
| Strong against weak materials | Best third over the past year | 250, 120, 375 |
| Tightening against loosening | Near contract gained most on the other month | 250, 120, 375 |
| Calm-tailed against lottery-like | Lowest skew (fewest sudden jumps up) | 250, 120, 375 |
| Cheap against expensive materials | Fell most over 5 years, last year left out | 5, 4, 6 years |
| High against low interest currencies | Highest third by price gap | 60, 20, 120 days |
| Cheap against expensive currencies | Fell most over 5 years, last year left out | 5, 4, 6 years |

Every position has equal risk (past 60 days). $1 on each side at size 1. Decided on Friday's close, traded at the next close. At least 6 markets needed, so the currency players start in 1995.

## Costs
Half the spread from the data set, **doubled**, on every trade and twice at every change of contract month. Trading in the 1990s was dearer. "Double costs" doubles that again. A 50% stop per position isn't used here: positions are small, and futures gap through stops overnight. A build would need stops and a loss cap, and would be tested again with them.

## Years
- **Search: 1990 to 2009.** 20 years, the crash of 2008 included.
- **One check: 2010 to March 2024.** It is opened once, for at most 3 locked teams of 1 to 4 players.
- "Strong against weak" is not fresh: a [trend test](../2026-12-23_MultiMarketTrend_v1.md) used many of these markets on 2000 to 2023. The others are, as far as our ledger shows.

## Pass bar
**Group 1, a star:** at a 20% worst drop, at least 1.1 times the growth of holding the S&P 500 future, and ahead at double costs; half or more of the neighbours ahead.

**Group 2, a partner:**

| Line | Search | Check |
|---|---|---|
| Gain for the risk taken | 0.70 | 0.50 |
| At double costs | 0.50 | 0.35 |
| Middle of the neighbours | 0.50 | |
| Moves with the S&P 500 | 0.30 or less | 0.30 or less |
| Moves with the Bitcoin bot (July 2018 on) | | 0.30 or less |
| Half bot, half partner beats the bot alone (July 2018 on) | | yes |
| Years with a profit | 60% | 60% |

The partner lines are lower than in round 12 (1.0 and 0.7) because the stretch is much longer. 0.70 over 20 years is harder to reach by luck than 1.0 over less than 3 years. This is fixed now, before any result.

A partner doesn't count towards the 5 to 10. It can join a team.

## Luck
40 searches with players that earn nothing on average.

## Traps
- **Account size.** One futures contract is often worth tens of thousands of dollars, and a team needs dozens. If something passes, the report must say how big an account it needs. Small contracts exist for only some of these markets.
- Published ideas often fade after they become known. That is why the check covers the later years.
- Markets that disappeared are not in the data set.
- 2026 isn't in this data and stays locked.
