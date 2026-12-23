# Why the BTC and ETH trend results spiked at different times (2026-12-23)

**A study of trades we already have, not a new test. Tries stay 293. 2026 not used.** Script: `research/btc_eth_spikes.py`.
On the dashboard, test 18 is BTC (Exness prices, real swap) and test 20 is the coins test, which holds ETH.

## Each spike is one trade
| | ETH (test 20) | BTC (test 18) |
|---|---|---|
| Trade | Buy, 21 Jul to 2 Aug 2020 | Buy, 9 to 27 Jan 2023 |
| Entry price | $239.92 | $17,150 |
| First stop, % of price | 1.61% (typical: 3.82%) | 0.97% (typical: 2.77%) |
| Best price after entry | +73.3% | +38.7% |
| Result | **+33.8R** of +176.8R in total | **+31.7R** of +149.3R in total |
| The other coin's trades meanwhile | BTC: four trades, +4.2R together | ETH: +12.8R from its 4 Jan buy, then two -1.0R losses |

The dashboard books a trade's whole result in its entry week, so gains look more sudden than they were.

## Two ingredients
1. **A very quiet market first.** The first stop is 2 ATR (ATR = average size of recent 4-hour bars), so calm makes it tight and the same
   price move is worth more R. For both coins, 10 of the 12 biggest winners had a smaller stop than typical.
2. **Then a long run with no deep dip**, so the trailing stop was not hit.

## What set them off (press and research reports; they show timing, not proof of cause)
- **ETH, July 2020:** fast growth of decentralised finance apps on Ethereum, and excitement about its planned ETH 2.0 upgrade
  ([Cointelegraph, 31 Jul 2020](https://cointelegraph.com/news/ether-rockets-50-in-5-year-anniversary-month-whats-behind-the-rally)). Mostly
  Ethereum news: ETH closed the period 67.6% up and BTC 30.0% (Binance prices, 21 Jul to 2 Aug).
- **BTC, January 2023:** US inflation fell to 6.5% ([FXStreet, 12 Jan 2023](https://www.fxstreet.com/cryptocurrencies/news/bitcoin-price-rallies-to-18-880-as-us-inflation-rate-drops-to-65-202301122023)),
  and over $495M of bets against Bitcoin were force-closed after the FTX crash
  ([Glassnode](https://research.glassnode.com/the-week-onchain-week-05-2023/)). It moved both coins: ETH's own trade made +12.8R.

## How different are they?
- Both are in a trade 53% of the time, and at the same time 38% of the time. When both are in, they point the same way 97% of the time.
- Monthly results have a correlation of 0.37 (1 = move together, 0 = unrelated).

## Can we predict which will do better?
Not from recent results. Last month's better coin was better again in 55% of 93 months, and last quarter's in 39% of 31 quarters.
That is close to a coin flip. This checks only "follow the recent winner", not every possible signal.

## Limits
- ETH was the best of eight coins, seen after the fact, on assumed costs. Its future results are likely to be weaker.
- BTC uses Exness prices and ETH uses Binance prices.
