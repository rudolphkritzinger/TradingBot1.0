# How well can a race tell an edge from luck? (2026-12-25)

**Answer: slowly. A one-year check or 30 trades is not enough, and even 100 trades leaves room for luck.** This is a simulation on trades we already have.
No price data, no new settings, so no new tries. Script: `research/race_odds.py`. Numbers: [json](2026-12-25_Shadow_Race_odds.json).

**In plain words:** a coin that lands heads 6 times out of 10 is easy to spot after 1,000 flips and hard after 10. Trading edges are like that.

**How:** 20,000 random draws from the demo bot's [427 backtest trades](runs/2026-12-15_BTC_TRENDH4_v1b.json). Real edge = the trades as they were (profit factor 1.61).
Weak edge = winners shrunk until the average trade is halved (1.30). No edge = winners shrunk to break-even (1.00).

| Trades | Pass line | Real edge passes | Weak edge passes | No edge passes |
|---|---|---|---|---|
| 30 | Profit factor 1.2 | 64% | 51% | 34% |
| 62 | Profit factor 1.1 | 80% | 62% | 36% |
| 100 | Profit factor 1.2 | 80% | 58% | 26% |
| 150 | Profit factor 1.2 | 85% | 61% | 22% |

62 trades with a line of 1.1 is the shape of the demo bot's [2026 check](holdout_log.json).

**More runners, more lucky ones.** Chance that at least one no-edge idea clears 100 trades at 1.2: 26% with 1 in the race, 59% with 3 in the race, 77% with 5 in the race, 95% with 10 in the race.

## What this changes
- The race gives its verdict at 100 trades, not 30. At 30 trades it can only throw out clear losers.
- Ideas that trade often are worth more to us, because they can be proven or dropped within a year.
- A race pass still needs a comparison with random versions, and then the demo test.

## Limits
- It assumes trades like the trend bot's: about a third win, and a few are huge. Ideas with steadier trades show their edge sooner.
- Trades are drawn one by one. Real winners bunch up, and runners in the same market win and lose together.
- The "real edge" is the backtest's own number, which is probably flattering.
