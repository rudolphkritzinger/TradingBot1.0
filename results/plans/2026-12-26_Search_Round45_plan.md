# Plan: search round 45, one coin against Bitcoin

Written 26 December 2026, before any result was seen. Scripts: `backtests/ratio_round45.py`, `backtests/ratio_data.py`, judging in `backtests/two_stretch.py`. Every number is Claude's choice.

## In plain words
Think of a race. We don't bet on how fast the runners go, only on who is ahead of whom. For each large coin we look at its price in Bitcoin instead of dollars. If it is winning, we own it and sell the same amount of Bitcoin short. If it is losing, we do the opposite. When the whole market crashes, both sides fall and we should hardly notice.

## The three players

| Player | Bets that a coin keeps winning or losing when | Main | Neighbours |
|---|---|---|---|
| Breakout | its price in Bitcoin leaves the range of the past 4-hour bars, on the right side of its 200-bar average. Stop at 2 usual bars, trailing stop at 4: the Bitcoin bot's idea | 20 bars | 10; 40 |
| Average | it is above or below its average | 100 days | 50; 200 |
| Push | it gained or lost against Bitcoin over the past weeks | 30 days | 15; 60 |

That is 9 versions.

- **Coins:** each year the 12 coins that were traded most against Bitcoin on Binance the December before, coins that later died included. Digital dollars and coins with a very small price are left out.
- **A coin that loses 70% in three days** is dropped for the rest of the year. Otherwise a bet against LUNA would look far too good.
- **Size:** each coin's usual day is set to 2%, divided by 12.
- **Traded at the next 4-hour bar.** Costs are 0.15% of what is moved, both legs together, or about 2 to 8% a year. Funding fees on the short side are not counted, because they don't exist for the early years.

## Prices
**Search on two stretches:** 2018 to June 2020, and July 2020 to 2022. **One check:** 2023 to 2025.

These coins were tested before in dollars, for trends and for strong against weak coins (rounds 4, 12 and 15). Those ideas mostly faded after 2022, so I know that 2023 to 2025 was a hard time for coin trends. Prices in Bitcoin were never tested here. **2026 was not downloaded.**

## Pass bar, on both old stretches
Teams of 1 to 3 players, at most 3 locked. Either line is enough:
- **Helper for the bot:** gain for the risk 0.70 on each stretch and 1.0 on average; 0.7 on average at double costs; 0.8 for the middle neighbour; at most 0.30 alike with Bitcoin.
- **Star:** 0.70 on each stretch, growth at a 20% worst drop at least 1.1 times holding Bitcoin and 10% a year, ahead at double costs, neighbours better for their risk than holding.

**Always also:** 0.5 with every trade a day later, a gain in 60% of the years, and better than 90% of 300 copies whose trades are moved to random dates.

**The check, once.** Helper: 0.7, 0.5 at double costs, at most 0.30 alike with Bitcoin and with the bot, and the bot does better beside it. Star: 1.1 times holding, ahead at double costs. Always also: 0.35 a day later, a gain in 60% of the years, better than 90% of the random dates. To count towards the 5 to 10 teams it must also grow 1.1 times as fast as the bot at the same drop, and move with it at 0.60 or less.

**Luck:** the same search is repeated 40 times with trades on random dates, without costs.

## Traps
- **Selling a coin short in 2018 and 2019** was hard or dear. The first stretch is a paper world.
- **At 10 to 100 times the size:** the smaller coins break first; ETH and XRP last.
- **Platform:** a crypto exchange with futures that takes South Africans, such as VALR. Not every coin is there.
