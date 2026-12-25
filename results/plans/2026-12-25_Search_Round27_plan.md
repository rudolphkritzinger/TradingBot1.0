# Plan: search round 27, raw materials that are linked in real life

Written 25 December 2026, before any result was seen. Script: `backtests/linked_round27.py`, with prices and judging of `backtests/futures_round14.py`. Every number here is Claude's choice unless it links to a source.

## In plain words
Soybeans are pressed into meal and oil. Crude oil is turned into petrol and heating oil. Young cattle eat corn and become fat cattle. When the price of one runs far away from the other, factories and farmers change what they do, and that should pull the two back together. We own one and sell the other, so it hardly matters whether raw materials as a whole get dearer.

This differs from [round 26](../2026-12-25_Search_Round26.md): there we bet on two dates for the same thing, where moves are tiny. Here the moves are bigger, so costs weigh less.

## The 17 pairs
Chosen for a real link, before any result: beans against meal and oil; crude oil against petrol and heating oil; petrol and heating oil; US and Brent oil; heating oil and gasoil; gas and crude oil; white and raw sugar; wheat and corn; wheat and hard wheat; corn and beans; canola and soy oil; gold and silver; gold and platinum; young and fat cattle; young cattle and corn; pigs and cattle; pigs and corn.

## The four players

| Player | What it does | Main setting | Two neighbours |
|---|---|---|---|
| The gap closes | bets against a gap that is far from its usual middle (1.5 usual swings), until it's back | compared with 250 days | 120; 500 |
| Follow the gap | the way the gap has been moving | 120 days | 60; 250 |
| Time of year | what the gap did in the same three months of earlier years | 10 years | 7; 13 |
| Own the scarcer | owns the one whose near delivery is dearer than its later delivery, sells the other | average of 60 days | 20; 120 |

That is 12 versions. The first two bet the opposite way, so at most one of them can be right.

- **Costs, worked out before building:** at normal size the usual swing is 9% to 11% a year. My first design cost 6% to 13% a year, too much. So before seeing any result I left out two pairs (cocoa, and platinum against palladium) and one player (bets on sudden jumps), made the players decide weekly or monthly, and made them change a size only when it is 30% off. Costs are now 4% to 6% a year, still high.
- **Decided** at the close, traded at the next close.
- **Size:** the same risk per pair and per side, at most $1 per side and pair per $1 of account at normal size, and at most three times normal size.
- **Costs:** half the spread of 2024, doubled, as in rounds 14, 21, 24 and 25.

## Prices
- **Search:** 1990 to 2009, with earlier prices only to warm up.
- **One check, only for a locked team:** 2010 to March 2024, never scored for this kind of bet ([price ledger](../../docs/price-ledger.md)).
- **2026 stays locked.**
- White sugar has prices from 1990 to 1993 with the point in the wrong place. Daily moves of more than 40% are left out in every market.

## Pass bar
The bar of rounds 21 and 24 to 26, unchanged. Teams of 1 to 4 players that earn alone at double costs, at most 3 locked.
- **Star:** at a 20% worst drop, 1.1 times holding the S&P 500, ahead at double costs, half the neighbours ahead, and a gain for the risk of at least 0.70.
- **Partner:** gain for the risk 1.0, at double costs 0.7, middle neighbour 0.8, 0.30 or less with the S&P 500, 60% of the years positive.

**The check, once:**
- Star: 1.1 times holding, ahead at double costs.
- Partner: gain for the risk 0.7, at double costs 0.5, 0.30 or less with the S&P 500 and with the Bitcoin bot, makes the bot better, 60% of the years positive.
- A star counts towards the 5 to 10 teams only if it also beats the Bitcoin bot by 1.1 times at the same worst drop and moves with it at 0.60 or less.

**Luck:** the same search is repeated 40 times with players that earn nothing.

## Traps
- **A gap can keep growing.** Shale oil split US oil from Brent for years. A bet that a gap closes loses most when the world has really changed.
- **I know this history.** I chose pairs that are well known today, and pairs that broke apart are easier to forget.
- **Overlap with round 14:** it set raw materials against each other in one ranking on the same years. Here only linked pairs are compared.
- **Platform:** a futures broker such as Interactive Brokers, and a large account for up to 34 sides at once.
- **At 10 to 100 times the size:** young cattle, platinum and white sugar break first.
