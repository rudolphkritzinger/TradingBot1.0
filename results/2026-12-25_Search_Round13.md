# Search round 13: the helper improves two teams, and a team without a coin bot comes close

25 December 2026. [Plan](plans/2026-12-25_Search_Round13_plan.md) · script `backtests/team_round13.py` · [all numbers](2026-12-25_Search_Round13.json) · extra looks: `research/team_round13_details.py`

## In plain words
Eight teams were written down in advance. Two of the four teams we had get better with the helper of [round 12](2026-12-25_Search_Round12.md). None of the four new teams passed every line. But one of them has no coin bot at all, beat the Bitcoin bot and holding in both stretches, and missed only the line "nearly as fast as the first team".

**None of this is proof.** All players had already been seen in both stretches.

## Results
Growth a year at the same 20% worst drop, or less if the team reaches its money limits first.

| Team | July 2020 to 2022 | 2023 to 2025 | Passed | Missed |
|---|---|---|---|---|
| 1. First team + helper | 38.8% (without helper 31.1%) | 101.1% (96.2%) | **Yes** | |
| 2. Team A + helper | 67.4% (52.9%) | 117.6% (118.2%) | No | The helper didn't help in 2023 to 2025 |
| 3. Team B + helper | 60.6% (56.6%) | 120.5% (74.2%) | **Yes** | |
| 4. Team C + helper | 64.1% (54.2%) | 69.9% (68.0%) | No | Below 90% of the first team in 2023 to 2025 |
| 5. One of each, Bitcoin bot | 46.4% | 67.9% | No | Same, and moves with the bot at 0.61 (0.60 allowed) |
| 6. One of each, ETH bot | 36.1% | 85.8% | No | Same, moves with the ETH bot at 0.76, and 79.5% of reshuffles (80% needed) |
| 7. No coin bot | 36.1% | 40.2% | No | Four lines, among them the reshuffles |
| 8. **No coin bot, more players** | 36.1% | 62.1% (drop 14.1%) | No | Only "90% of the first team": 62.1% against 86.6% |
| *Bitcoin bot* | 17.8% | 42.2% | | |
| *Holding, the better of Bitcoin and Nasdaq* | 8.1% | 42.2% | | |

**The count stays at four.** Teams 1 and 3 replace their old versions. They are not extra teams.

## With the size fixed beforehand
These are the fairer numbers. The size comes from July 2020 to 2022 and is used in 2023 to 2025.

| | Growth a year | Worst drop |
|---|---|---|
| Team B + helper | **94.7%** | 16.0% |
| First team + helper | **74.3%** | 14.8% |
| First team without helper | 72.2% | 14.3% |
| Team 8, no coin bot | **57.8%** | 12.5% |
| Bitcoin bot | 37.9% | 18.1% |

So the helper adds little to the first team. Holding Bitcoin without any sizing made 430% in total in those years with a 32% worst drop. Team 8 made 293% with a 12.5% drop.

The first team's 72.2% differs from the 61.6% in [round 3](2026-12-25_Search_Round3.md), because the size now comes from a shorter stretch that starts in July 2020 and the money limits are those of [round 5](plans/2026-12-25_Search_Round5_plan.md).

## Team 8, the one without a coin bot
Bitcoin and ETH fees, other coins' fees, Nasdaq trend, month-end bonds, coins in uptrends, gold trend and the helper.

- It moves with the Bitcoin bot at 0.13 in both stretches, and with the ETH bot at 0.11 and 0.09.
- **It is not free of the coin market.** It moves with Bitcoin at 0.51 and with the Nasdaq at 0.47 in 2023 to 2025, so a crash in both would hurt it.
- No single player carries it. In 2023 to 2025 the gold trend earned most (14.3% a year), then coins in uptrends (11.1%), the helper (9.5%) and the Nasdaq trend (8.6%).
- Without its best 10 days it still grew 43.4% a year in 2023 to 2025.
- In 2023 to 2025 it ran at its money limits all the time, up to 2.6 times the account over all positions. That is borrowed money: a gap in several markets at once would hurt more than these prices show.
- Reshuffled histories in the first stretch: 80.2%, just over the 80% line.

## What was checked
- A second, plain calculation gives the same account values. It starts from the same daily results per player, so it checks the sizing and not the players themselves.
- Hiding 2022 changes nothing before it, and the helper is exactly the one of round 12.
- 200 fake helpers that earn nothing: none did as well as the real one in teams 1 and 3.
- Double costs and half the funding fees: teams 1, 3 and 8 stay ahead of the bot.

## What could make this too rosy
- **All members were chosen with these years in view.** Gold's strong run in 2023 to 2025 helps every team with the gold trend.
- The helper lost about 20% in each of the last two quarters of 2025.
- The teams need a crypto exchange with many coin futures and a stock broker. Moving money between them, and an exchange that fails, are not in the test.

## What it means
**Grade: Potential.** From 1 January 2027 four runners are followed on paper, on new prices only: the helper alone, first team + helper, team B + helper, and team 8. Team 8 missed the bar, so by the plan it had no right to a place. It gets one because it is the only team without a coin bot that beat the bot and holding in both stretches, and following it on paper costs nothing. It is marked "missed one line".
