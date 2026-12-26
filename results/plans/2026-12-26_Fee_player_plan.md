# Plan: the Bitcoin and ETH fee player, tested by itself with an emergency exit

26 December 2026. Written before the test was run. Part 2 of the [all-players bot plan](https://claude.ai/artifact/JDQ9VYUpUqBxxttgxbRSj4), which Rudolph chose on a card on 26 December.

## In plain words
We own the coin and sell a contract on the same amount of it. If the price moves, one side wins what the other loses. Traders who bet on a rise usually pay a small fee to the other side every 8 hours, and we collect it. Like renting out something you own: steady small income, but you need a rule for when to stop.

## Rules (one version, nothing gets tuned)
- **Coins:** Bitcoin and ETH, half each, judged separately. Same number of coins on both sides.
- **Open** at 00:00 UTC when the average fee of the past 7 days is above 5% a year. Below that, the trading costs eat it.
- **Close** at 00:00 UTC when that average is below zero.
- **Emergency exit (the hard stop):** every hour, if the pair has lost 2% of its value since it was opened, fees included, close both sides at once. Wait 7 days before opening again.
- **Size:** at most 60% of the account, 30% a coin.
- **For the live bot only, can't be tested on old prices:** if one side is missing for a minute, close the other; close everything if the exchange stops withdrawals or the digital dollar (USDT) trades below 0.98.

## Costs
0.20% per side for the pair: Bybit's [0.10% for the coin](https://www.coinperps.com/learn/best-crypto-exchanges-south-africa) and [0.055% for the contract](https://www.datawallet.com/crypto/bybit-futures-review), plus 0.045% for slippage. An emergency exit costs 1% extra. Double costs: 0.40%.

## Prices
- **Full backtest:** Binance, January 2020 to 23 November 2026, hourly. Bybit's own prices can't be reached from here. All seen before, so a pass is weak evidence.
- **Unseen exam:** Deribit, June to December 2019, hourly. Opened once, for this rule only. It is short.

## Pass bar (all six)
1. Makes money after double costs, in the whole period and in both halves (split at 1 July 2023).
2. Beats US Treasury bills after normal costs, in both halves. Otherwise plain cash is better.
3. Worst drop at most 3% of the account at the 60% size, measured every hour.
4. Makes money after normal costs in at least 5 of the 7 calendar years.
5. At least 7 of 9 neighbours (open above 3, 5 or 8% a year; average of 3, 7 or 14 days) pass line 1.
6. Unseen exam: makes money after normal costs, worst drop at most 3% of the account.

Reported but not judged: 2026 alone, the worst days, always holding the pair, and how many years of fees one exchange failure would wipe out.

**If it misses:** it doesn't go into the Bybit bot. One refinement at most, and only with Rudolph's yes.
