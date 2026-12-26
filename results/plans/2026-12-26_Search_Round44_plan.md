# Plan: search round 44, Bitcoin trades that open and close within one day

Written 26 December 2026, before any result was seen. Script: `backtests/daytrade_round44.py`. Every number is Claude's choice.

## In plain words
On some days Bitcoin picks a direction and keeps walking. We look for early signs of that, step in, and are always out by midnight. It can go up or down with us, so it need not copy the Bitcoin bot, which holds for days.

## The five players
All times are UTC. Each trades at most once a day, long or short.

| Player | Rule | Main | Neighbours |
|---|---|---|---|
| Morning | go along with the move of the first hours | 12 hours | 8; 16 |
| US open | go along with the first minutes after US shares open, until they close | 60 minutes | 30; 120 |
| Follow | after an unusually large hour, go along with it | 3 times usual | 2; 4 |
| Fade | after an unusually large hour, bet against it | 3 times usual | 2; 4 |
| Range | when the price leaves the range of the first hours, go along | 7 hours | 5; 9 |

That is 15 versions. Follow and Fade are opposites, so they never share a team.

- **Hard stop on every trade:** half of a usual day's range (average of the past 20 days).
- **Size:** set so that a usual day's range costs 2%, at most three times the money.
- **Traded at the next five-minute bar,** no new trade after 20:00, out at midnight.
- **Costs per trade, in and out:** 0.10%, and 0.20% before April 2018. That adds up to about 5 to 15% a year for each player, so costs are the main enemy. On our own Exness file the price gap was 0.05 to 0.08% of the price in 2022 to 2024 and 0.02% in 2025, before slippage.
- **No overnight fee,** and it does not lean on the swap-free status.

## Prices
Bitstamp minutes. **Search on two stretches:** 2013 to March 2018, and April 2018 to 2022. **One check:** 2023 to 2025. Of this kind, only Bitcoin's evening hours were tested before, on all of 2018 to 2025, and dropped. The bot and other Bitcoin ideas were judged on 2023 to 2025, so a pass is weaker proof there. **2026 stays locked.**

## Pass bar, on the old stretches
Teams of 1 to 4 players, at most 3 locked. Either line is enough:
- **Helper for the bot:** gain for the risk 0.70 on each stretch and 1.0 on average; 0.7 on average at double costs, 0.8 for the middle neighbour; at most 0.30 alike with Bitcoin.
- **Star:** gain for the risk 0.70 on each stretch, growth at a 20% worst drop at least 1.1 times holding and 10% a year, ahead at double costs, and neighbours better for their risk than holding.

**Always also:** 0.5 with every trade five minutes later, a gain in 60% of the years, and better than 90% of 500 copies that toss a coin for the direction.

**The check, once.** Helper: 0.7, 0.5 at double costs, at most 0.30 alike with Bitcoin and the bot, and the bot does better beside it. Star: 1.1 times holding, ahead at double costs. Always also: 0.35 five minutes later, a gain in 60% of the years, better than 90% of the coin tosses. To count towards the 5 to 10 teams it must also grow 1.1 times as fast as the bot at the same drop, and move with it at 0.60 or less.

**Luck:** the same search is repeated 40 times with coin-toss directions, without costs.

## Traps
- **Costs.** Rounds 18 and 38 died of them.
- **Early Bitstamp prices** jump more than a trader would have been filled at.
- **At 10 to 100 times the size:** fine up to millions a day on a large exchange, less so on Exness.
