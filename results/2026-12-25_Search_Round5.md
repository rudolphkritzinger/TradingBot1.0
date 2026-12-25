# Search round 5: without the coin bots, nothing was strong enough

25 December 2026. [Plan](plans/2026-12-25_Search_Round5_plan.md) · script `backtests/team_round5.py` · numbers: [old prices](2026-12-25_Search_Round5_practice.json) · extra looks: `research/team_round5_details.py`

## In plain words
The star player stayed home and seven new players came in. The best team without the star was good, but not as strong as our first team, and its lead over the bot could be luck. So no team got the exam.

## Result
**0 of 7,176 teams were locked. 2023 to 2025 was not opened for them.** Old prices, July 2018 to 2022:

| | Growth a year | Worst drop | Bitcoin bot at the same drop | Beats the bot in reshuffles (needed 80%) |
|---|---|---|---|---|
| Month-end bonds, bond trend, other coins' fees, coins in uptrends, strongest sectors, five funds in uptrends | **37.3%** | 18.8% | 30.4% | 63% |
| The same with Bitcoin and ETH fees | 36.6% | 18.3% | 29.4% | 62% |
| Best team without coins in uptrends | 30.1% | 19.9% | 32.3% | 41% |
| Best team without fees and without coins | 21.2% | | | |
| First team (needed: 90% of this) | 44.6% | 20% | 32.5% | 96% |

- **The good news: they don't lean on the bot at all.** The best five move with it at -0.04 to -0.03.
- Only 2 teams grew 1.1 times as fast as the bot at the same drop, and only 2% of their neighbours beat the bot. That is what a lucky mix looks like.
- 187 teams grew more than 20% a year, half of them no more than 21.8%. None of them met the whole bar for the calmer group.

## The new players on their own (July 2018 to 2022, above the cash rate)
| Player | Total | At double costs | In the pool? |
|---|---|---|---|
| Strongest sectors | +51.2% | +50.6% | Yes |
| Balanced holding | +21.6% | +21.5% | Yes |
| Five funds in uptrends | +18.5% | +18.3% | Yes |
| Fear premium | +17.1% | +16.4% | Yes |
| S&P 500 overnight | +16.8% | +4.3% | Yes, but costs eat most of it |
| Company bonds in uptrends | +6.0% | +5.7% | Yes |
| Calm against wild stocks | -11.7% | -11.7% | No |

**Five funds in uptrends** is the most useful newcomer: without it, the fastest team drops from 37.3% to 24.7%.

## What to doubt
- The luck count was not run, because nothing was locked.
- The rest is in the plan: fees hide exchange risk, most players have no hard stop, and the fear premium can lose most of its money in a day.
- 2026 was not used.

## Next
[Round 6](2026-12-25_Search_Round6.md): a coin bot as one voice of many.
