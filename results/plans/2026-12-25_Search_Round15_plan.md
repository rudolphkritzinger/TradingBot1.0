# Plan: search round 15, trends in hundreds of coins

Written 25 December 2026, before any version was run. Script: `backtests/coin_round15.py`. Data and daily engine: [round 12](2026-12-25_Search_Round12_plan.md).

## In plain words
Your bot follows trends in Bitcoin only. Most of the 637 coins with futures have trends too, and most of the small ones trend down for years. So here each coin gets a small bet in the direction it is already moving, at most 5% of the account per coin. Half of the players follow a coin's price. The other half follow how a coin does compared with Bitcoin, and own Bitcoin and ETH against it, so Bitcoin's own direction matters less.

**First choice was selling insurance on Bitcoin's swings.** That needs years of options prices. The free Binance files cover May to October 2023, and Deribit, the biggest options exchange, can't be reached from here.

## Six players, three settings each (18 versions)
The first setting is the main one. The other two only show whether the neighbourhood holds up.

| Player | Bet | Settings (days in / days out) |
|---|---|---|
| Both ways | With the coin after a new 50-day high, against it after a new 50-day low; out at the opposite 25-day end | 50/25, 30/15, 80/40 |
| Up only | Only the highs | same |
| Down only | Only the lows | same |
| Both ways, compared with Bitcoin | The same on the coin's price divided by Bitcoin's; the difference is set against Bitcoin and ETH | same |
| Down only, compared with Bitcoin | Only the lows of that | same |
| Up only, compared with Bitcoin | Only the highs of that | same |

Known at one close, traded at the next. At most 5% of the account per coin and $1 on each side per dollar of account. A position closes once it has lost half its value. Coins need 90 days of history and $3 million of trading a day. Costs 0.10% of every trade, plus funding fees. Removed coins are included.

## Years
- **Search: April 2020 to 2022.** One check: **2023 to 2025.**
- **The check is not fully fresh.** Trend rules were already scored on 2023 to 2025 for Bitcoin, ETH and 24 other coins ([ledger](../../docs/price-ledger.md)). For the hundreds of others it is unseen. So if something passes, I also show the result without those 25.

## Pass bar
The same as in round 12, with the new line of [round 14](../2026-12-25_Search_Round14.md) added:
- **A star, search:** 1.1 times holding Bitcoin and the Nasdaq fund at the same worst drop (20% at most), 10% a year or more, a gain for the risk taken of at least 0.70, ahead at double costs, half the neighbours ahead, and 80% of reshuffled histories.
- **A star, check:** 1.1 times holding, ahead at double costs, 90% of reshuffled histories, a profit in all three years. It counts towards the 5 to 10 only if it also grows 1.1 times the Bitcoin bot at the same drop and moves with it at 0.60 or less.
- **A partner, search:** gain for the risk 1.0 (0.7 at double costs, 0.8 for the middle neighbour), 0.30 or less with Bitcoin. **Check:** 0.7 (0.5), 0.30 or less with Bitcoin and with the bot, helps the bot, a profit in 2 of 3 years.

Teams of 1 to 4 players. At most 3 stars and 2 partners are locked. Then 40 searches with players that earn nothing.

## Traps
- **2021 and 2022 were extreme:** nearly all coins rose together, then fell together. Following trends could hardly go wrong.
- The "down" players overlap with round 12, which already bet against new and expensive coins. A pass that only repeats the helper adds nothing, so I report how closely they move together.
- Small coins can double in a day, and the 50% stop can be jumped over.
- 2026 stays locked.
