# Plan: search round 12, bet against newly listed coins

Written 25 December 2026, before any result was seen. Scripts: `backtests/coin_round12.py`, data `backtests/perp_data.py`.
Rudolph wants teams that don't lean on the Bitcoin bot. There are 4 teams so far. Round 11 showed that well-known patterns between big US stocks are too weak, so this round goes where prices are less efficient.

## In plain words
When a coin is listed on a big exchange, its founders and early investors can finally sell, and the first excitement fades. So new coins may sink compared with Bitcoin. We bet against them and own Bitcoin and ETH for the same amount. If all coins rise or fall together, the two sides roughly cancel out.

## The seven players
All use Binance dollar futures, daily prices, coins trading at least $3 million a day. Coins that were later removed are included.

| Player | Reason it might work | Rule |
|---|---|---|
| New coins against Bitcoin and ETH | Early owners sell, excitement fades | Short from day 5 after listing, for 90 days |
| New coins against older coins | The same, without a bet on Bitcoin beating other coins | Own coins older than 180 days instead |
| Against coins that jumped in a week | A pump is often followed by selling | Up more than 50% against Bitcoin in 7 days; short for a week |
| Quiet against wild coins | People overpay for lottery tickets | Ups and downs of 60 days |
| Low-fee against high-fee coins | A high fee means the crowd is betting on a rise, and we collect the fee | Fee of the past 7 days |
| Attention against forgotten coins | Coins nobody trades any more keep fading | Dollars traded, 30 days against 90 days |
| Near against far from the high | People hesitate to buy at a high, and hold on to losers | Distance to the 90-day high |

The last four own the best fifth and sell the worst fifth short, renewed weekly. Each player has two other settings (21 versions in all) that only test the neighbourhood and can't be picked.

## How it is counted
- Decide at one daily close, trade at the **next** daily close.
- **Costs:** 0.10% of every dollar traded, 0.20% in the double-cost test. Funding fees are counted, paid or received.
- If the two sides are not equal, the difference is set against Bitcoin and ETH, half each. What is left of Bitcoin's own move is hedged, using only the past 60 days.
- Everything is above the cash rate. Teams of 1 to 4 players, equal risk, set monthly.

## Hard limits
- At most 5% of the money on a side goes to one coin. Only the basket of older coins may go to 10%, while there are few of them.
- **A position closes when it has lost half its value.** If the price jumps past that line, the opening price of the day counts.
- At most $1 on each side per $1 in the account. So one stopped coin costs about 2.5% of the account, Rudolph's highest normal risk. A price gap can cost more.

## Split
April 2020 to 2022 picks. 2023 to 2025 checks once. It is short, but coin futures did not exist before late 2019.

**Not all fresh:** on 25 main coins, earlier rounds scored strength, funding fees and betting against the crowd, also on 2023 to 2025. New listings, pumps, quiet coins and forgotten coins have not been scored here. How coins did in general is public knowledge.

## Pass bar on old prices
| | Group 1: by itself | Group 2: a partner for the bot |
|---|---|---|
| Must | grow 1.1 times holding Bitcoin and the Nasdaq fund at the same worst drop (20% at most), and 10% a year | earn at least 1.0 for the risk taken (gain divided by swings, a year) |
| Double costs | still ahead of holding | at least 0.7 |
| Neighbours | half or more ahead of holding | middle one at least 0.8 |
| Other | ahead in 80% of 1,000 reshuffled histories | moves with Bitcoin at 0.30 or less, up or down |

At most 3 of group 1 and 2 of group 2 are locked, no two moving together above 0.80. Then 40 searches with players that earn nothing.

## One check on 2023 to 2025
- **Group 1:** 1.1 times holding at the same drop, ahead at double costs, 90% of reshuffled histories, a profit in all three years. It counts towards the 5 to 10 teams only if it also grows 1.1 times the Bitcoin bot at the same drop and moves with it at 0.60 or less.
- **Group 2:** at least 0.7 for the risk taken (0.5 at double costs), 0.30 or less with Bitcoin and with the bot, a profit in 2 of 3 years, and half bot, half partner pays better for the risk than the bot alone. It does not count towards the 5 to 10; it can join the next team search.

Any miss is a miss.

## Traps
- **2022 was a crash year for coins.** Weak coins fell more than Bitcoin, which flatters every player that bets against weak coins. The hedge removes only part of that.
- A coin sold short can double within hours. The stop limits it, but in a fast market the real price can be much worse than the stop.
- The smallest coins are the most expensive to trade, and their fees can become extreme.
- Some "new" coins are old projects under a new name.
- An exchange can fail or freeze, as FTX did in 2022. The test does not include that.
- It needs a crypto exchange with many coin futures. Which ones accept South Africans for all these coins is not confirmed. Not possible on Exness.
- At 10 to 100 times the size, new coins are too thin first.
- 2026 stays locked.
