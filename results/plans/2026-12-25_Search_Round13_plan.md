# Plan: search round 13, the helper joins the teams we have

Written 25 December 2026, after [round 12](../2026-12-25_Search_Round12.md) and before any team of this round was run. Script: `backtests/team_round13.py`.

## In plain words
Round 12 found a helper that moves with neither Bitcoin nor the bot. This round asks one thing: does it make our teams better? There is no wide search. [Round 7](../2026-12-25_Search_Round7.md) taught us that trying thousands of mixes on the same old years mostly finds luck. So eight teams are written down here, and only these eight are run.

## The helper
The locked team of round 12, unchanged, as one single player: new coins against Bitcoin and ETH, new coins against older coins, low-fee against high-fee coins. Its trading costs, funding fees and 50% stops are in its daily results. $1 on each side counts as $2 of the 2x limit that it shares with the fund players.

## The eight teams
| # | Team | Why |
|---|---|---|
| 1 | First team + helper | Does it improve the best we have? |
| 2 | Team A + helper | same |
| 3 | Team B + helper | same |
| 4 | Team C + helper | same |
| 5 | Bitcoin bot, other coins' fees, Nasdaq trend, month-end bonds, helper | One of each source, one coin bot |
| 6 | ETH bot, Bitcoin and ETH fees, Nasdaq trend, gold trend, helper | The same with the other bot |
| 7 | Bitcoin and ETH fees, other coins' fees, Nasdaq trend, month-end bonds, helper | No coin bot |
| 8 | Team 7 + coins in uptrends + gold trend | No coin bot, more players |

Equal risk, sized monthly, limits and costs as in [round 5](2026-12-25_Search_Round5_plan.md).

## Two stretches
July 2020 to 2022, and 2023 to 2025. July, because the helper needs three months of results before it can be sized.

**Neither stretch is unseen.** Every member was picked or checked with both in view. So nothing here is proof. A pass only earns a place in the shadow race on new prices. 2026 stays closed.

## Pass bar, in both stretches
Everything at the same worst drop, 20% or less.
1. Grows at least 1.1 times as fast as the Bitcoin bot, and faster than holding Bitcoin and holding the Nasdaq fund.
2. Still ahead of the bot at double costs, and at half the funding fees of the fee players.
3. Ahead of the bot in 80% of 1,000 reshuffled histories in the first stretch and 90% in the second.
4. At least 90% of the first team's growth in the same stretch.

Then the label:
- **Teams 1 to 4** must also grow faster than the same team without the helper, in both stretches. A pass is a better version that replaces the old team. It does **not** add to the count.
- **Teams 5 to 8** must also move at 0.60 or less with the Bitcoin bot and with the ETH bot, in both stretches. A pass adds one to the 5 to 10, marked "not proven on new prices".

## Luck
200 fake helpers: the real one with its average gain removed and shifted in time. How often does a fake one improve a team in both stretches? The real helper only counts as useful for a team if fewer than 10% of the fakes do as well in the worse of the two stretches.

## Traps
- The helper's good 2023 and 2024 are already known, so I expect it to help in the second stretch. The first stretch and the size of the gain matter more.
- The helper lost about 20% in each of the last two quarters of 2025. If it is fading, all eight teams are too rosy.
- Holding many small-coin positions, fees on another exchange and stocks at a broker means two or three accounts. Moving money between them is not in the test.

## Shadow race
Passing teams, and the helper itself, are followed on paper from 1 January 2027 at the rules in [strategy-search.md](../../docs/strategy-search.md). Look-backs fill up from January 2027 prices onward, so 2026 stays closed. The runner is built after this round.
