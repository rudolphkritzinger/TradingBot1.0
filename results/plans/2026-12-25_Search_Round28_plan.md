# Plan: search round 28, get paid for waiting in 48 markets

Written 25 December 2026, before any result was seen. Script: `backtests/paid_round28.py`, with prices and judging of `backtests/futures_round14.py`. Every number here is Claude's choice unless it links to a source.

## In plain words
Think of renting out a house: even if its price doesn't move, you collect rent. Many futures work like that. A bond pays more than cash, some currencies pay more interest, and a scarce raw material is cheaper for later delivery and climbs as the date comes closer. Others cost you rent. We own the ones that pay, in six very different groups at once, so that one bad group hurts less.

**What is new:** rounds [14](../2026-12-25_Search_Round14.md), [21](../2026-12-25_Search_Round21.md) and [25](../2026-12-25_Search_Round25.md) to [27](../2026-12-25_Search_Round27.md) mostly set markets against each other inside one group, and costs ate them. Here each market is judged on its own, in all groups together. So the account may own nearly everything at once, and does take general market risk.

## The five players

| Player | What it does | Main setting | Two neighbours |
|---|---|---|---|
| Paid for waiting | owns what pays, sells what costs, more when the pay is high for the risk | average of 60 days | 20; 120 |
| Paid, or stay out | owns what pays, stays out of the rest | 60 days | 20; 120 |
| Own everything | every market, with equal risk, no opinion | risk measured over 120 days | 60; 250 |
| Cheap for years | owns what fell over years, sells what rose, without the last year | 5 years | 4; 6 |
| Danger pays | owns what has had worse sudden falls than usual for itself, sells what has had sudden jumps | 250 days | 120; 375 |

That is 15 versions.

- **48 markets:** 7 bonds, 7 share indices, 12 currencies, 5 metals, 6 energy, 11 farm goods and animals. Left out before any result: second listings of the same thing, short-term interest rates (they hardly move, so they need huge amounts) and markets with a cost that is unknown or above a fifth of a usual day's move.
- **Size:** each group gets the same risk, and so does each market in it. At most $1.50 of one market per $1 of account at normal size, and at most three times normal size.
- **Decided** at Friday's close, traded at the next close, and only when the wish is a quarter of a full bet away.
- **Costs, worked out before building on it:** 1.0% to 2.7% a year against a usual swing of 10% to 22%. That is far less than in rounds 26 and 27. They are half the spread of 2024, doubled.
- **Trend following is left out on purpose.** It was scored on 28 of these markets up to 2023 and [had faded since 2012](../2026-12-23_MultiMarketTrend_v1.md), so the check years would be no exam for it.

## Prices
- **Search:** 1990 to 2009, with earlier prices only to warm up.
- **One check, only for a locked team:** 2010 to March 2024. Trends, and high against low interest currencies, were scored there before ([price ledger](../../docs/price-ledger.md)). These five players were not.
- **2026 stays locked.**

## Pass bar
The bar of rounds 21 and 24 to 27, unchanged. Teams of 1 to 4 players that earn alone at double costs, at most 3 locked.
- **Star:** at a 20% worst drop, 1.1 times holding the S&P 500, ahead at double costs, half the neighbours ahead, and a gain for the risk of at least 0.70.
- **Partner:** gain for the risk 1.0, at double costs 0.7, middle neighbour 0.8, 0.30 or less with the S&P 500, 60% of the years positive.

**The check, once:**
- Star: 1.1 times holding, ahead at double costs.
- Partner: gain for the risk 0.7, at double costs 0.5, 0.30 or less with the S&P 500 and with the Bitcoin bot, makes the bot better, 60% of the years positive.
- A star counts towards the 5 to 10 teams only if it also beats the Bitcoin bot by 1.1 times at the same worst drop and moves with it at 0.60 or less.

**Luck:** the same search is repeated 40 times with players that earn nothing.

## Traps
- **Holding the S&P 500 did badly in 1990 to 2009,** so a star can qualify easily, and the check on 2010 to 2024 is much harder: shares did very well then.
- **Interest rates fell for the whole search period.** That flatters every player that owns bonds. In 2022 they rose fast.
- **All at once:** in a crisis, things that pay for waiting tend to fall together, as in 2008.
- **Fixed currencies:** the Brazilian real was held steady by its government until it crashed in January 1999. The size limit is there for such cases.
- **All 48 markets still trade today,** which flatters the result a little.
- **Borrowed money:** about $3 to $6 of futures per $1 of account at normal size.
- **Platform:** a futures broker such as Interactive Brokers, and a large account. A small one could follow perhaps 10 of these markets.
- **At 10 to 100 times the size:** palladium, young cattle and canola break first.

## Added after the search and before the check
Three teams were locked, and all three met both bars. The plan didn't say which exam such a team sits. I decided this before opening any year from 2010: **they sit both, and both answers are reported.** Passing as a star can count towards the 5 to 10 teams. Passing only as a partner makes it a helper for other teams, as in [round 12](../2026-12-25_Search_Round12.md), and doesn't count.
