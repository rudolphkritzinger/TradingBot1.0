# Plan: search round 26, the same raw material for two different delivery months

Written 25 December 2026, before any result was seen. Script: `backtests/months_round26.py`, with prices and judging of `backtests/futures_round14.py`. Every number here is Claude's choice unless it links to a source.

## In plain words
You can buy corn for September or corn for December. They are nearly the same thing, so if we own one and sell the other, it hardly matters whether corn gets dearer or cheaper. Only the difference between the two counts. That difference moves for its own reasons: full or empty barns, harvests, winters, and big index funds that must move from one month to the next on a fixed timetable. The bet should therefore have little to do with shares, Bitcoin or your bot.

## The five players

| Player | What it does | Main setting | Two neighbours |
|---|---|---|---|
| Own the later month | always owns the later month and sells the earlier one, where index funds crowd | risk measured over 120 days | 60; 250 |
| Own the dearer month | the earlier month if it's dearer (shortage), the later one if that is dearer (plenty) | difference averaged over 60 days | 20; 120 |
| Follow the difference | the way the difference has been moving | 120 days | 60; 250 |
| Time of year | what the difference did in the same weeks of earlier years | 10 years | 7; 13 |
| Against the extreme | against a difference that's larger or smaller than in 80% of the past, until it's back in the middle | 5 years | 3; 7 |

That is 15 versions.

- **21 raw materials:** farm goods, animals, milk, copper and energy. Left out before any result: gold, silver, platinum and palladium (their difference is only interest), cocoa, orange juice and coffee (one trade costs more than a usual day's move), red wheat, rice and oats (too few days with both prices).
- **Out in time:** we hold nothing in the last 20 days before the earlier month starts, because prices go wild near delivery.
- **Decided** at Friday's close, traded at the next close. The time-of-year player decides once a month.
- **Size:** the same risk in each market, at most $1 on each side per $1 of account at normal size, and at most three times normal size.
- **Costs:** half the spread of 2024 on each side of the bet. The bar also asks for a result at double costs.

## Prices
- **Search:** 1990 to 2009, with earlier prices only to warm up.
- **One check, only for a locked team:** 2010 to March 2024, never scored for this kind of bet. Rounds 14 and 25 used some of these markets in another way and did not open those years for raw materials ([price ledger](../../docs/price-ledger.md)).
- **2026 stays locked.**
- White sugar has prices from 1990 to 1993 with the point in the wrong place. Days on which one month costs more than five times the other are left out.

## Pass bar
The bar of rounds 21, 24 and 25, unchanged. Teams of 1 to 4 players that earn alone at double costs, at most 3 locked.
- **Star:** at a 20% worst drop, 1.1 times holding the S&P 500, ahead at double costs, half the neighbours ahead, and a gain for the risk of at least 0.70.
- **Partner:** gain for the risk 1.0, at double costs 0.7, middle neighbour 0.8, 0.30 or less with the S&P 500, 60% of the years positive.

**The check, once:**
- Star: 1.1 times holding, ahead at double costs.
- Partner: gain for the risk 0.7, at double costs 0.5, 0.30 or less with the S&P 500 and with the Bitcoin bot, makes the bot better, 60% of the years positive.
- A star counts towards the 5 to 10 teams only if it also beats the Bitcoin bot by 1.1 times at the same worst drop and moves with it at 0.60 or less.

**Luck:** the same search is repeated 40 times with players that earn nothing.

## Traps
- **Well known since about 2008.** Banks sell the first two players as products, so they may have been traded away in the check years.
- **Closing prices of the two months** may not come from exactly the same second. A one-day wait between deciding and trading keeps us from profiting from a wrong price.
- **The day we move to the next months** isn't counted, neither gains nor losses, only its costs.
- **Rare jumps:** when a raw material runs short, the earlier month can shoot up, and the first player is on the wrong side.
- **Large amounts on both sides** for a small gain, so this needs a futures broker and a large account.
- **At 10 to 100 times the size:** milk, milling wheat and feeder cattle break first.
