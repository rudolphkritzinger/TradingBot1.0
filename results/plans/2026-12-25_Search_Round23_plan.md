# Plan: search round 23, who is buying instead of what the price did

Written 25 December 2026, before any result was seen. Script: `backtests/flow_round23.py`, data `backtests/flow_data.py`, trading and judging of round 12. Every number here is Claude's choice.

## In plain words
Until now we mostly looked at prices. This time we look at how people trade. In every trade one side is in a hurry and takes the price on offer. If buyers of a coin are suddenly in more of a hurry than usual, or the trades become much larger than usual, someone big may be building a position over several days. We own those coins and sell the opposite ones short, so the direction of the whole market matters little.

## The three players
Each compares a coin with its own past 90 days, and is renewed once a week.

| Player | Owns | Sells short | Main setting | Two neighbours |
|---|---|---|---|---|
| Buyers in a hurry | coins with far more hurried buying than usual | far less than usual | past 7 days | 3; 14 |
| Large trades arriving | coins whose trades became larger than usual | smaller than usual | past 7 days | 3; 14 |
| Rising without a push | coins that did better than their hurried buying explains | coins that were pushed but hardly rose | past 7 days | 3; 14 |

That is 9 versions. The reason for the third: when buyers push hard and the price doesn't move, somebody large is selling to them.

- **Coins:** all Binance dollar futures with $3 million of trade a day, removed coins included, at least 97 days old.
- **Sides:** the best and the worst fifth, at most 5% of a side in one coin, and what is left of Bitcoin's own move hedged away.
- **Hard stop:** a position closes when it has lost half its value. **Costs:** 0.10% per dollar traded, plus the real funding fees. Decided at Sunday's close, traded a day later.

## Prices
- **Search:** July 2020 to 2022.
- **A second exam inside the search:** January 2018 to March 2020, on coins priced in Bitcoin, 30 to 120 of them large enough at a time. Coin ideas picked only on 2020 to 2022 kept failing ([round 15](../2026-12-25_Search_Round15.md)), so this one must have worked in two different times. Most coins couldn't be sold short then, so it tests the idea, not a trade.
- **One check, only for a locked team:** 2023 to 2025. We've scored other coin ideas there, never one about who is buying.
- **2026 stays locked.**

## Pass bar
Teams of 1 to 3 players that earn alone at double costs. The lines are those of rounds 12 and 15:
- **Star:** at a 20% worst drop, 1.1 times holding the better of Bitcoin and the Nasdaq, 10% a year or more, ahead at double costs, half the neighbours ahead, ahead in 80% of reshuffled histories, and a gain for the risk of 0.70.
- **Partner:** gain for the risk 1.0, at double costs 0.7, middle neighbour 0.8, 0.30 or less with Bitcoin.
- **New, for both:** a gain for the risk of at least 0.50 in 2018 to March 2020, after costs.

**The check, once:**
- Star: 1.1 times holding, ahead at double costs, ahead in 90% of reshuffled histories, every year positive.
- Partner: gain for the risk 0.7, at double costs 0.5, 0.30 or less with Bitcoin and the Bitcoin bot, makes the bot better, all years but one positive.
- A star counts towards the 5 to 10 teams only if it also beats the Bitcoin bot by 1.1 times at the same worst drop and moves with it at 0.60 or less.

**Luck:** the same search is repeated 40 times with players that earn nothing.

## Traps
- **Fake trade.** Some exchanges and coins show made-up trading. It is less of a problem on Binance futures than elsewhere, but not zero.
- **Weekly trading of small coins** costs a lot. In rounds 14 and 18 costs ate the whole gain.
- **The third player uses price too,** so part of it is an old idea (strong against weak).
- **Platform:** a crypto exchange with many futures, not Exness.
- **At 10 to 100 times the size:** the smallest coins break first. At $3 million of trade a day, a position of $30,000 is already 1% of it.
