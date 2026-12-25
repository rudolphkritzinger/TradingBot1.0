# The paper race: who runs, with what size, and when it ends

Locked on 25 December 2026, before any price of the race existed. Numbers: [lock file](../results/2026-12-25_Paper_race_lock.json), made by `research/paper_race_lock.py` from prices up to 2025.

## In plain words
Four runners trade on paper from **1 January 2027**. Nothing about them changes on the way. No order is ever placed, on any account.

## The runners
| Runner | Players | Status |
|---|---|---|
| Helper alone | New coins against Bitcoin and ETH, new against older coins, low-fee against high-fee coins | Passed its check on 2023 to 2025 ([round 12](../results/2026-12-25_Search_Round12.md)) |
| First team + helper | Bitcoin bot, Nasdaq trend, month-end bonds, weekend gold, Bitcoin and ETH fees, helper | Passed on years already seen ([round 13](../results/2026-12-25_Search_Round13.md)) |
| Team B + helper | Bitcoin bot, ETH bot, other coins' fees, coins in uptrends, gold trend, helper | Same |
| No coin bot | Bitcoin and ETH fees, other coins' fees, Nasdaq trend, month-end bonds, coins in uptrends, gold trend, helper | Missed one line in round 13 |

Rules and costs are those of `backtests/team_round13.py`. The size is the one that gave a 20% worst drop in July 2020 to 2022, and it stays fixed.

## When it ends
These runners are judged by daily results, not by single trades, so the 100-trade rule of the [workflow](strategy-search.md) doesn't fit them.

| | Helper | First team + helper | Team B + helper | No coin bot |
|---|---|---|---|---|
| Out after 6 months if the result is below | -13.7% | -7.1% | -5.9% | -1.9% |
| Out at any time if the drop passes | 28.5% | 23.4% | 25.6% | 17.7% |
| Pass after 12 months: gain for the risk taken at least | 0.60 | 0.96 | 1.11 | 1.14 |
| Chance to pass if it is as good as the backtest | 71% | 81% | 84% | 86% |
| Chance to pass if it is half as good | 51% | 47% | 49% | 50% |
| Chance to pass with no edge at all | 30% | 19% | 17% | 14% |

- The first two lines are where only 1 in 20 stretches of its own backtest ends up.
- A team must also beat the Bitcoin bot's rules and holding Bitcoin and the Nasdaq fund at the same worst drop, over the same 12 months. The helper doesn't have to.
- **One year is still weak proof.** A team with no edge gets through about 1 time in 6. A pass leads to a build and a demo test, never straight to real money.

## The log
Once a week one line per runner is added. Old lines are never changed. A bug fix is allowed, but then that runner starts again.

## Still open
Players such as the Nasdaq trend need 200 trading days of earlier prices. Reading 2026 prices just to warm up needs Rudolph's yes. Without it they sit out until about October 2027.
