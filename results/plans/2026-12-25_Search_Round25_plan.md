# Plan: search round 25, what producers and big funds hold in futures

Written 25 December 2026, before any result was seen. Script: `backtests/holders_round25.py`, with prices and judging of `backtests/futures_round14.py`. Every number here is Claude's choice unless it links to a source.

## In plain words
Every week the US regulator publishes who owns and who has sold each future: producers and other companies that use the product, big funds, and small traders. A wheat farmer sells futures to be sure of a price, and somebody must take the other side. That somebody should be paid for it. And producers know their own market, so when they hold unusually much, that may mean something. We follow these reports in 40 markets at once, for weeks at a time.

## The four players

| Player | What it does | Main setting | Two neighbours |
|---|---|---|---|
| With the producers | owns a market when producers own unusually much of it for their own habits, sells it when they own unusually little | compared with 3 years | 2; 5 years |
| Against the small traders | the opposite of what small traders do when they hold unusually much | 3 years | 2; 5 years |
| With the big funds when they move in | owns what big funds bought unusually much of, sells what they sold | change over 13 weeks | 6; 26 weeks |
| Paid for taking over the producers' risk | owns every market in which producers have sold on average, sells every market in which they have bought | average of 52 weeks | 26; 104 weeks |

That is 12 versions.

- **Unusually much:** more than in 80% of the reports compared with. The position stays until the number is back in the middle.
- **40 markets:** 23 raw materials, 10 currencies, 5 US bonds and rates, 2 US share indices. This is not a ranking of a few markets. Each is compared only with its own past.
- **Only what was known:** a report on Tuesday's positions comes out on Friday. We decide on Monday's close and trade on Tuesday's. Before 1993 reports came out later, so I wait 17 days.
- **Size:** the same risk in each market, at most $1 of one market per $1 of account at normal size, and at most three times normal size.
- **Costs:** half the spread of 2024, doubled, as in rounds 14, 21 and 24.

## Prices
- **Search:** 1990 to 2009, with reports from 1986.
- **One check, only for a locked team:** 2010 to March 2024. Trends in many of these markets were scored there before ([price ledger](../../docs/price-ledger.md)), never who holds them.
- **2026 stays locked.**

## Pass bar
The bar of rounds 21 and 24, unchanged. Teams of 1 to 4 players that earn alone at double costs, at most 3 locked.
- **Star:** at a 20% worst drop, 1.1 times holding the S&P 500, ahead at double costs, half the neighbours ahead, and a gain for the risk of at least 0.70.
- **Partner:** gain for the risk 1.0, at double costs 0.7, middle neighbour 0.8, 0.30 or less with the S&P 500, 60% of the years positive.

**The check, once:**
- Star: 1.1 times holding, ahead at double costs.
- Partner: gain for the risk 0.7, at double costs 0.5, 0.30 or less with the S&P 500 and with the Bitcoin bot, makes the bot better, 60% of the years positive.
- A star counts towards the 5 to 10 teams only if it also beats the Bitcoin bot by 1.1 times at the same worst drop and moves with it at 0.60 or less.

**Luck:** the same search is repeated 40 times with players that earn nothing.

## Traps
- **These reports are famous.** Many traders have read them for decades, so the easy money may be gone.
- **Big funds follow trends,** so the third player is partly a trend follower, and trends in these markets have faded since 2012 in our own test.
- **The groups are what traders call themselves.** Index funds sit among the "producers" from about 2004, which blurs the numbers.
- **Platform:** a futures broker such as Interactive Brokers, and a large account for 20 to 35 positions at once.
- **At 10 to 100 times the size:** the small markets break first, such as orange juice and palladium.
