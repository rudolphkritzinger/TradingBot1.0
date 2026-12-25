# Plan: search round 3, teams of ideas and Bitcoin funding fees

Written 25 December 2026, before any team or fee result was seen. Script: `backtests/team_round3.py`.

## In plain words
One player rarely wins the league, so we test whether a team beats our Bitcoin bot. We also test a different kind of income: people who bet on Bitcoin with borrowed money often pay a fee to those on the other side, and we could collect it.

## What "better" means (fixed from now on)
Size everything to the **same worst drop, 20%**, on the same dates. A winner must then grow faster per year than:
1. the Bitcoin demo bot alone, by at least a tenth (1.1 times its growth), and
2. simply holding Bitcoin, and simply holding the Nasdaq.

The plain total return is reported beside it. This is Claude's reading of Rudolph's "better than my bitcoin bot, and better than simply holding".

Trades are counted **for the whole team**, at least 50 entries a year. This starts now and is not applied to older results.

## What is tested: 12 versions
| Type | Versions |
|---|---|
| **Teams (8)** | Bot + Nasdaq; bot + Nasdaq + bonds + gold; bot + funding fees; all five. Each with two weightings: equal risk, or half the risk to the bot and the rest shared |
| **Funding fees alone (4)** | Bitcoin, or Bitcoin and ETH; always on, or only when the last 7 days paid |

Members, all with their existing rules: the frozen demo bot; Nasdaq fund held above its 200-day average; US bonds for the last 3 trading days of the month (stop: 4 average daily moves); gold from Thursday 20:00 to Friday 19:00 UTC (stop: one average daily range); own the coin and sell the never-ending future against it.

Weights are not fitted: each member's size is its share divided by its own past year of ups and downs, reset monthly. Most money in fees: 60% of the account in a team, 75% alone. Most in the other markets together: 2 times the account.

## Pass bar
**Old prices** (July 2018 to 2022; fees alone from February 2020). All of these:
- better than the bot (1.1 times) and than holding, as defined above
- still better than the bot with double costs, and with only half of the fee received
- better than the bot in 80% of 2,000 reshuffled histories (60-day blocks)
- at least half of the neighbouring versions also beat the bot
- teams: 50 or more entries a year

At most one team and one fee version are locked: the one whose neighbourhood has the best middle score.

**One check on 2023 to 2025:** the first three lines again, 90% of reshuffled histories, and a profit in every year. Any miss is a miss.

## Costs
The bot: recorded Exness spread plus slippage, no overnight fee (swap-free account). Per side: Nasdaq 0.05%, bonds 0.02%, fees 0.15% for both legs together. Gold 0.03% per round trip. Idle money earns nothing; borrowed money costs the US cash rate.

## Traps
- **The check years are not fresh for the teams.** The members' rules were chosen or graded with prices up to 2025, so a team that passes is only Potential until it meets new prices. 2026 needs Rudolph's yes.
- The bitcoin funding history was never scored in this project, but how those years went is broadly public knowledge, so that seal is weaker too.
- **Fees look safer than they are.** Daily prices do not show an exchange failing or a forced closing of the short side. That is why the money in it is capped.
- The 20% sizing is done with hindsight for every line alike. It compares; it does not forecast.
- Funding fees cannot be earned on Exness, and holding a coin against a future has no ordinary hard stop. A bot would need its own exit rule first.
- Luck: these 12 make 66 versions over all search rounds.
- At 10 to 100 times the size, the fees shrink first, because more sellers of the future push them down.

## Correction, made after the old-price run and before the check years were opened
With only two members, "equal risk" and "half the risk to the bot" are the same thing. The plan counted those teams twice, and each twin then helped the other pass the neighbour rule. The twins are removed, which leaves **10 versions** (64 over all rounds). Every other rule is unchanged. This changes which team is locked: "bot + funding fees" no longer has half of its neighbours ahead of the bot, so "all five, equal risk" is locked instead.
