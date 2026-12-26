# The paper race: who runs, with what size, and when it ends

Locked on 25 December 2026, before any price of the race existed. Numbers: [lock file](../results/2026-12-25_Paper_race_lock.json), made by `research/paper_race_lock.py` from prices up to 2025. Teams A and C joined on 26 December 2026, still before any price of the race existed, by the same method: [their lock file](../results/2026-12-26_Paper_race_lock_added.json). The Nasdaq fund with the bot joined the same day: [lock file](../results/2026-12-26_Paper_race_lock_fund.json), made by `research/paper_race_lock_fund.py`.

## In plain words
Eight runners trade on paper from **1 January 2027**. Nothing about them changes on the way. No order is ever placed, on any account.

## The runners
| Runner | Players | Status |
|---|---|---|
| Helper alone | New coins against Bitcoin and ETH, new against older coins, low-fee against high-fee coins | Passed its check on 2023 to 2025 ([round 12](../results/2026-12-25_Search_Round12.md)) |
| First team + helper | Bitcoin bot, Nasdaq trend, month-end bonds, weekend gold, Bitcoin and ETH fees, helper | Passed on years already seen ([round 13](../results/2026-12-25_Search_Round13.md)) |
| Team B + helper | Bitcoin bot, ETH bot, other coins' fees, coins in uptrends, gold trend, helper | Same |
| No coin bot | Bitcoin and ETH fees, other coins' fees, Nasdaq trend, month-end bonds, coins in uptrends, gold trend, helper | Missed one line in round 13 |

Rules and costs are those of `backtests/team_round13.py`. The size is the one that gave a 20% worst drop in July 2020 to 2022, and it stays fixed.

**Joined on 26 December 2026,** because Rudolph asked to test all four teams. Without the helper, because round 13 showed that it didn't help them:

| Runner | Players | Status |
|---|---|---|
| Team A | Bitcoin bot, ETH bot, Nasdaq trend, Bitcoin and ETH fees, coins in uptrends | Passed its check on 2023 to 2025 ([round 4](../results/2026-12-25_Search_Round4.md)) |
| Team C | Bitcoin bot, ETH bot, Bitcoin and ETH fees, other coins' fees, index dips | Same |

More runners mean more chances that one passes by luck, and these teams share many players.

**Also joined on 26 December 2026,** from Rudolph's idea to improve on a strong fund ([round 51](../results/2026-12-26_Search_Round51.md)): **Nasdaq fund + bot.** The whole account stays in the Nasdaq fund, and the Bitcoin bot trades beside it at 0.43% risk a trade. Its lines:
- Out after 6 months if the result is below -12.3%. Out at any time if the drop passes 29.2%.
- Pass after 12 months: a better gain for its risk than the fund alone. It doesn't have to beat the bot.
- Chance to pass: 84% if the bot is as good as its backtest, 64% if half as good, and **42% if the bot has no edge at all.** One year says little here.

**The eighth runner, also on 26 December 2026: Nasdaq fund + four** ([round 53](../results/2026-12-26_Search_Round53.md), [lock file](../results/2026-12-26_Paper_race_lock_mix.json)). The whole account stays in the Nasdaq fund. Beside it run the Bitcoin bot and the ETH bot at 0.43% risk a trade each, and Bitcoin and ETH fees and the new-coins helper with half the account each. Its lines:
- Out after 6 months if the result is below -8.6%. Out at any time if the drop passes 27.4%.
- Pass after 12 months: a better gain for its risk than Nasdaq fund + bot.
- Chance to pass: 96% if the additions are as good as in the backtest, 75% if half as good, and **38% if they have no edge.**

## When it ends
These runners are judged by daily results, not by single trades, so the 100-trade rule of the [workflow](strategy-search.md) doesn't fit them.

| | Helper | First team + helper | Team B + helper | No coin bot | Team A | Team C |
|---|---|---|---|---|---|---|
| Out after 6 months if the result is below | -13.7% | -7.1% | -5.9% | -1.9% | -5.2% | -10.4% |
| Out at any time if the drop passes | 28.5% | 23.4% | 25.6% | 17.7% | 21.7% | 27.7% |
| Pass after 12 months: gain for the risk taken at least | 0.60 | 0.96 | 1.11 | 1.14 | 0.99 | 0.83 |
| Chance to pass if it is as good as the backtest | 71% | 81% | 84% | 86% | 84% | 78% |
| Chance to pass if it is half as good | 51% | 47% | 49% | 50% | 48% | 47% |
| Chance to pass with no edge at all | 30% | 19% | 17% | 14% | 17% | 21% |

- The first two lines are where only 1 in 20 stretches of its own backtest ends up.
- A team must also beat the Bitcoin bot's rules and holding Bitcoin and the Nasdaq fund at the same worst drop, over the same 12 months. The helper doesn't have to.
- **One year is still weak proof.** A team with no edge gets through about 1 time in 6. A pass leads to a build and a demo test, never straight to real money.

## The log
One line per runner per week, in `results/paper-race-log.csv`. Old lines are never changed. A bug fix is allowed, but then that runner starts again.

The lines are written once a month, because Binance's free archive publishes the fees by the month. The last week of a month follows a month later, because the month-end bond trade is only visible once the next month has begun.

**After every run, refresh the project map** in the same PR: `python docs/project-map/build_map.py`, then update the live page. The Teams bubble reads the log by itself ([steps](project-map/README.md#teams-bubble)).

## The program
`research/paper_race_run.py`, built on 25 December 2026, before the race.

- **It refuses every price after December 2025** unless it is told that Rudolph said yes to the warm-up. Even then it scores nothing before 1 January 2027.
- **It stops, and writes nothing,** if a replay disagrees with a line that is already in the log.
- **Rehearsal on 2023 to 2025, with freshly downloaded prices:** the helper and the team without a coin bot came out exactly as in round 13. The two teams with the Bitcoin bot came out close, not equal: +447% against +429% for the first team, +650% against +639% for team B. Their daily results move alike at 0.97 and 0.99, where 1 is identical. The largest gap on one day was 6.1%.
- **Why those two differ:** the Bitcoin bot runs on Binance's minute prices here, because Exness has no free price file. On 2023 to 2025 that bot made +17.3% against +17.1% on Exness prices, with 174 against 176 trades.
- **Rehearsal of the log on 2025:** the June lines stayed the same when December was added. In that rehearsal the helper alone would have been out on 25 October 2025, because its drop reached 28.6% and the line is 28.5%.
- Repeat it with the commands at the top of the program.

## Reading 2026 prices to warm up
Players such as the Nasdaq trend need 200 trading days of earlier prices. **Rudolph said yes on 26 December 2026: 2026 prices may be read to warm up, never to be scored.** The race itself never shows how a runner did in 2026. Later the same day Rudolph chose to test the four teams on 2026 once, outside the race: [plan](../results/plans/2026-12-26_Four_teams_2026_check_plan.md). The helper alone and the team without a coin bot are not worked out there.

**It runs every month,** on the 6th at 07:48 South African time. The first scored month is January 2027, so the first result comes on 6 February 2027. If Binance has not published the month by then, it is tried again two days later.
