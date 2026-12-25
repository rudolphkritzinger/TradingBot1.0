# Plan: search round 24, US bond auctions

Written 25 December 2026, before any result was seen. Script: `backtests/auction_round24.py`, with prices and judging of `backtests/futures_round14.py`. Every number here is Claude's choice unless it links to a source.

## In plain words
The US government sells huge amounts of new bonds on dates that are announced days ahead. The big banks must buy them. To make room, they tend to sell similar bonds just before, which pushes the price down a little. Afterwards the pressure is gone and the price can recover. We sell before the auction, or own after it. The dates are known, so nothing has to be predicted.

## The four players

| Player | What it does | Main setting | Two neighbours |
|---|---|---|---|
| Sell before the auction | sells the bond future that is closest to the bond being auctioned, until the close of the auction day | last 5 sessions | 3; 8 |
| Own after the auction | owns that future from the close of the auction day | 5 sessions | 3; 8 |
| Sell before, own the others | the first player, with the other bond futures owned against it at the same risk | 5 | 3; 8 |
| Own after, sell the others | the second player, with the other bond futures sold against it at the same risk | 5 | 3; 8 |

That is 12 versions. The last two only bet on the auctioned bond against its neighbours, so falling interest rates matter less.

- **Futures:** US bonds of 2, 5, 10 and 20 to 30 years. The 3-year bond counts for the 2-year future, the 7-year for the 10-year, the 20-year and 30-year for the longest.
- **Auctions:** 680 between 1990 and 2009. Bonds linked to inflation and with a floating rate are left out.
- **Only what was known:** nothing is sold before the close of the day after the auction was announced.
- **Size:** the same risk in each future, at most $2.50 of one future per $1 of account at normal size, and at most three times normal size.
- **Costs:** half the spread of 2024, doubled, as in rounds 14 and 21.

## Prices
- **Search:** 1990 to 2009. **One check, only for a locked team:** 2010 to March 2024.
- **Not fully unseen:** we've scored trends in these futures, and owning bonds around month end is in our first team ([price ledger](../../docs/price-ledger.md)). The 2, 5 and 7-year auctions often fall in the last week of a month. If an "own after" player passes, I'll show it without those auctions too, before calling it new.
- **2026 stays locked.**

## Pass bar
The bar of round 21, unchanged. Teams of 1 to 4 players that earn alone at double costs, at most 3 locked.
- **Star:** at a 20% worst drop, 1.1 times holding the S&P 500, ahead at double costs, half the neighbours ahead, and a gain for the risk of at least 0.70.
- **Partner:** gain for the risk 1.0, at double costs 0.7, middle neighbour 0.8, 0.30 or less with the S&P 500, 60% of the years positive.

**The check, once:**
- Star: 1.1 times holding, ahead at double costs.
- Partner: gain for the risk 0.7, at double costs 0.5, 0.30 or less with the S&P 500 and with the Bitcoin bot, makes the bot better, 60% of the years positive.
- A star counts towards the 5 to 10 teams only if it also beats the Bitcoin bot by 1.1 times at the same worst drop and moves with it at 0.60 or less.

**Luck:** the same search is repeated 40 times with players that earn nothing.

## Traps
- **This effect is known.** Researchers have written about it, so others may have traded it away. The check years will tell.
- **Interest rates fell for most of 1990 to 2009.** That helps "own after" and hurts "sell before". The two players with the other bonds against them are the fairer test.
- **Small gains per trade:** a cost guess that is wrong by a little changes a lot.
- **Platform:** a futures broker such as Interactive Brokers. One future is about $100,000 to $200,000 of bonds, so it needs a large account.
- **At 10 to 100 times the size:** nothing breaks. These are among the deepest markets there are.
