# Plan: search round 41, cheap, strong, sound and careful companies outside the US

Written 26 December 2026, before any result was seen. Script: `backtests/abroad_round41.py`. Every number here is Claude's choice unless it links to a source.

## In plain words
Suppose you think fit runners beat the average runner. You don't bet on the race being fast; you bet on the fit ones finishing ahead of the rest. Here we own a basket of big companies of one kind in Japan, Europe and Asia, and bet against that region's whole market. If the kind does better than the rest, we earn the difference, whether shares rise or fall.

**What is new:** rounds [8](../2026-12-25_Search_Round8.md) and [11](../2026-12-25_Search_Round11.md) tried this on US companies only. Those are the most studied in the world. [A study from 2012](https://www.johnhcochrane.com/s/Fama_French_size_value_momentum_JFE.pdf) looked at the same kinds abroad.

## The four players

| Player | Owns companies that | Costs a year (a guess) |
|---|---|---|
| Cheap | cost little for what they own | 0.70% |
| Strong | rose most over the past year, without the last month | 2.25% |
| Sound | make a high profit | 0.70% |
| Careful | grew their possessions slowly | 0.85% |

**Versions:** the best 30% of the bigger companies (main), the best fifth of the very biggest, and the best fifth of the second biggest group. That is 12 versions.

- **Three regions, a third of the money each:** Japan, Europe, and Asia with Australia but without Japan.
- **The bet against the market** is sized each month from how the basket moved with its market over the past 250 days.
- **Big companies only,** because small ones abroad are expensive to trade.
- **Costs are a harsh guess:** 0.25% for each dollar traded, and 0.5% a year for renewing the index futures and for tax on foreign dividends. Double costs means twice all of it.

## Prices
- **Baskets published by the professors Fama and French.** They contain the companies as known at the time, also those that later died. We can't trade a published basket itself, only copy it with many shares or come close with funds.
- **Search:** November 1991 to 2012.
- **One check, only for a locked team:** 2013 to August 2025. That is after the study came out, so it is a fair exam. No idea of this kind was scored on these regions before ([price ledger](../../docs/price-ledger.md)).
- **2026 stays locked.** These figures end in August 2025.

## Pass bar
Teams of 1 to 4 players that earn alone at double costs, at most 3 locked. The bets are on every day, so there are no idle days.

**As a helper for the Bitcoin bot:** gain for the risk 1.0 or more, 0.7 at double costs, 0.8 for the middle neighbour, at most 0.30 alike with US shares, a profit in 60% of the years.
**As a star:** gain for the risk 0.70, growth above cash at least 1.1 times holding US shares at the same 20% worst drop, ahead at double costs too, and at least half the neighbours ahead. At most 3 times normal size.

**The check, once.** A helper needs 0.7, and 0.5 at double costs, at most 0.30 alike with US shares and the Bitcoin bot, a better result for the bot beside it, and a profit in 60% of the years. A star must grow 1.1 times holding, and beat it at double costs. A team that meets both bars sits both exams.

**Luck:** the same search is repeated 40 times with players that earn nothing.

## Traps
- **The "one day late" line can't be tested,** because only the finished baskets are published. For baskets that change once a year it hardly matters. For Strong it does.
- **Known since 2012,** and cheap companies did badly nearly everywhere in the years after.
- **A kind can lag for ten years.** That is hard to sit through.
- **Platform:** Interactive Brokers for the shares and index futures, or funds that follow such styles. Copying a basket takes dozens of shares per region and a large account.
- **At 10 to 100 times the size:** the Asian shares get hard to trade first.
