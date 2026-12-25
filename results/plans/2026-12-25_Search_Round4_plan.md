# Plan: search round 4, more players and every team of 3 to 5

Written 25 December 2026, before any result of the new players or their teams was seen. Script: `backtests/team_round4.py`.

## In plain words
Rudolph wants 5 to 10 teams as good as the first one. Swapping one player isn't a new team, so we bring nine new players, try every team, and only keep teams that behave differently from each other.

## The 14 players
Each has one fixed rule from published work or from an earlier test here. No settings are tuned.

| Player | Rule | Why it could pay |
|---|---|---|
| Bitcoin bot, Nasdaq trend, month-end bonds, weekend gold, Bitcoin and ETH fees | As in [round 3](../2026-12-25_Search_Round3.md) | |
| ETH bot | The Bitcoin bot's rules on ETH | Trends in coins |
| Other coins' fees | Own the coin, sell its future, while the past 30 days paid; about 24 coins, weekly | Paid by traders who borrow |
| Coins in uptrends | Hold Bitcoin and ETH, half each, only above their own 200-day average | Trends in coins |
| Strong against weak coins | Buy the futures of the 5 strongest coins of the past 4 weeks, sell the 5 weakest, weekly | People react slowly ([study](https://www.nber.org/papers/w25882.pdf)) |
| World trend | Follow the 12-month direction of 32 indices, raw materials and currencies, quiet markets get more, weekly | Slow trends ([study](https://papers.ssrn.com/abstract=2089463)) |
| Gold trend, bond trend | Hold only above the 200-day average | Same rule as the Nasdaq player |
| Strongest of three | Each month hold the best of Nasdaq, bonds and gold over 12 months, if it beat cash | Slow trends |
| Index dips | Nasdaq and S&P 500: buy after a 5-day low above the 200-day average, stop 1.5 daily ranges | Panic selling |

A player that loses money on its own at double costs is left out.

## Teams and sizes
Every team of 3, 4 or 5 players, always with equal risk, sized monthly from each player's own past year. That is up to 3,367 teams.
Limits: 2.5% risk per trade over both coin bots together (Rudolph's highest normal risk), 60% of the account in fees, 2 times the account in the rest.

## Pass bar on old prices (July 2018 to 2022)
Sized to the same 20% worst drop, a team must:
- grow at least 1.1 times as fast as the Bitcoin bot, and faster than holding Bitcoin or the Nasdaq
- grow **at least 90% as fast as the team of five**
- still beat the bot with double costs, and with half of the fees
- have half or more of its neighbours (one player added, dropped or swapped) ahead of the bot
- make 50 or more entries a year
- beat the bot in 80% of 1,000 reshuffled histories

**Different enough:** daily results move together at 0.80 or less (1 = identical) with the team of five and every team already locked, and at least 2 players differ.
Teams are taken in order of the middle score of their neighbourhood. **At most 10 are locked.** That is more than the usual 3 per round, because Rudolph asked for 5 to 10 teams; the luck count below is there for that reason.

## One check on 2023 to 2025
Same as round 3: 1.1 times the bot, ahead of holding, ahead of the bot at double costs and at half fees, 90% of reshuffled histories, a profit in every year. Any miss is a miss. "As good as the first team" means at least 90% of its growth in the same years. The result with the size fixed on old prices is reported beside it.

## Luck
The whole search is repeated 40 times with players that earn nothing on average (the Bitcoin bot stays as it is). That shows how many teams luck alone would lock.

## Traps
- **2023 to 2025 is a weak seal.** Several players were scored on those years before, and teams share players. Ten passes would not be ten proofs.
- **If most teams need the Bitcoin bot, they are one bet.** The report counts this.
- 2026 stays locked. The team of five is flagged for it, as Rudolph asked on 25 December.
- Hold-type players have no hard stop in this test. A real bot needs one.
- Borrowing coins to sell them, and the overnight cost of indices, raw materials and currencies, are not in the test, apart from the funding fees of the coin futures.
- The list of coins and markets was made in earlier rounds; coins that died are in it until their last price.
- At 10 to 100 times the size, the small coins break first.
