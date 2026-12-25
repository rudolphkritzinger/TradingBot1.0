# Plan: search round 21, bonds and share indices of different countries against each other

Written 25 December 2026, before any result was seen. Script: `backtests/rates_round21.py`, with prices and judging of `backtests/futures_round14.py`. Every number here is Claude's choice unless it links to a source.

## In plain words
Big players often don't trade for profit. Pension funds must own long-term bonds, and banks and central banks have their own reasons. That can leave some government bonds a little too cheap and others too dear. We own the cheap side and sell the dear side, with the same risk on both, and adjust once a month. These markets are the cheapest in the world to trade, and they have little to do with Bitcoin or with company shares.

## The six players

| Player | Owns, and sells the opposite | Main setting | Two neighbours |
|---|---|---|---|
| Bonds that pay most for waiting | the bonds whose price rises most by itself as time passes, for their risk | average of 60 days | 20; 120 |
| Short-term against long-term bonds | the calmest third against the wildest third, with equal risk | swings over 250 days | 120; 500 |
| Strong against weak bonds | what rose most for its risk | 250 days | 120; 375 |
| Share indices that pay most for waiting | the same as the first player, for share indices | 250 days | 120; 375 |
| Strong against weak share indices | what rose most for its risk | 250 days | 120; 375 |
| Share indices that fell behind | the losers of the past five years, without the last year | 5 years | 4; 6 |

That is 18 versions.

- **Bonds and interest rates (10):** US rates for 1 month and 3 months, US bonds for 2, 5, 10 and 20 years, 3-month euro rates, Canada, Britain, Japan.
- **Share indices (9):** S&P 500, Nasdaq, S&P 400, FTSE 100, FTSE 250, DAX, Hang Seng and two of Singapore. Early on there are only three to five, so the share players start when there are four.
- **Left out for bad cost data:** the Spanish and Swedish indices and the Swiss bond.
- **Size:** the same risk for each market, set on the first trading day of a month and traded a day later. Never more than $5 of one market per $1 of account at normal size.
- **Costs:** half the spread of 2024, doubled, as in round 14.

## Prices
Daily futures prices from [pysystemtrade](https://github.com/robcarver17/pysystemtrade), commit bbf5cf8.
- **Search:** 1990 to 2009.
- **One check, only for a locked team:** 2010 to March 2024. It holds years with interest at zero and the bond crash of 2022. We've scored trends in several of these markets there before, one market at a time ([price ledger](../../docs/price-ledger.md)), but never one country against another. For the two "strong against weak" players that makes the check less pure, and I will say so if one of them passes.
- **2026 stays locked.**

## Pass bar
Teams of 1 to 4 players that earn alone at double costs. At most 3 are locked.
- **Star:** at a 20% worst drop, 1.1 times holding the S&P 500, ahead at double costs, half the neighbours ahead, and a gain for the risk of at least 0.70.
- **Partner:** gain for the risk 1.0, at double costs 0.7, middle neighbour 0.8, 0.30 or less with the S&P 500, 60% of the years positive.

**The check, once:**
- Star: 1.1 times holding, ahead at double costs. Holding did badly in 1990 to 2009, so a star that is weak will be stopped here.
- Partner: gain for the risk 0.7, at double costs 0.5, 0.30 or less with the S&P 500 and with the Bitcoin bot, makes the bot better, 60% of the years positive.
- A star counts towards the 5 to 10 teams only if it also beats the Bitcoin bot by 1.1 times at the same worst drop and moves with it at 0.60 or less.

**Luck:** the same search is repeated 40 times with players that earn nothing.

## Traps
- **Interest rates fell for almost 30 years.** That flatters anyone who owned bonds in 1990 to 2009. Buying and selling with the same risk removes much of it, not all.
- **Borrowed money.** Short-term rates hardly move, so the positions are several times the account. In March 2020 and 2023 such trades hurt big funds.
- **Few markets** means luck plays a larger part, most of all for share indices.
- **Platform:** a futures broker such as Interactive Brokers, and an account far larger than ours: one US bond future is about $100,000.
- **At 10 to 100 times the size:** nothing breaks. These are the deepest markets there are.
