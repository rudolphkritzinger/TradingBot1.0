# Bot, hold or cash: can a chooser beat the Bitcoin bot? (2026-12-25)

[Plan](plans/2026-12-25_BTC_Chooser_v1_plan.md), committed before the run · script `backtests/btc_chooser_v1.py` · numbers: [all versions](2026-12-25_BTC_Chooser_v1.json),
[extra looks](2026-12-25_BTC_Chooser_v1_details.json) (`research/btc_chooser_details.py`). Bitcoin, 22 March 2018 to 31 December 2025. 2026 was not used.

## In plain words
A coach picks one of three players each week: the bot, holding Bitcoin, or cash. A coach who already knew the results would get absurdly rich.
A real coach has to guess, and 13 of our 14 coaches did worse than leaving the bot on. One coach, the learner, did better on Bitcoin, but not steadily enough to pass.

**Verdict: 0 of 14 versions passed all six lines, so nothing was locked and the 2013 to 2018 exam stays sealed. Grade: Potential, for the learner only.**

Main score: growth per year when sized to the same 20% worst drop. "$100 becomes" is the plain account: the bot at 2.5% risk a trade, or the whole account in Bitcoin.

## 1. The ceiling: a chooser that is always right (impossible to trade)
| | Growth a year at a 20% drop | $100 becomes | Worst drop of the plain account |
|---|---|---|---|
| Hold Bitcoin | 8.3% | $986 | 77.0% |
| Bot alone | 32.4% | $2,104 | 28.2% |
| Half and half, never choosing | 17.4% | $2,374 | 48.3% |
| Perfect choice every quarter | 102% | about $133,000 | 26.4% |
| Perfect choice every month | 127% | about $1.8 million | 30.4% |
| Perfect choice every week | 702% | about $43 billion, which shows how unreal it is | 21.7% |

A perfect monthly chooser holds in 46% of months, runs the bot in 23% and sits in cash in 31%.

## 2. How often must it be right?
Guessing is right 33% of the time. When wrong, the simulated chooser takes one of the other two at random. Growth a year at a 20% drop, middle of 100 to 200 runs:

| Right | Every week | Every month | Every quarter |
|---|---|---|---|
| 40% | 17.1% | 11.8% | 10.1% |
| 50% | **37.1%** | 17.3% | 14.1% |
| 60% | 63.0% | 27.1% | 19.7% |
| 65% | 88.2% | **33.9%** | 25.9% |
| 80% | 216% | 65.7% | **42.3%** |

Bold = the first row shown that beats the bot alone (32.4%). So a chooser must be right about **half the time each week, or two times in three each month**.
Our 14 real ones were right 31% to 38% of the time. Being right in the weeks that matter also counts: the learner was right only 35% of the time.

## 3. The 14 real choosers
| Rule | Weekly | Monthly | ETH, weekly (ETH bot alone 23.8%) | Beats random calendars, weekly |
|---|---|---|---|---|
| Bot alone | 32.4% | 32.4% | 23.8% | |
| A. Trend first | 21.3% | 15.2% | 22.3% | 94.5% |
| B. Quiet first | 29.7% | 14.3% | 14.1% | 93.4% |
| C30. Best of the last 30 days | 14.6% | 6.3% | 15.7% | 92.1% |
| C90. Best of the last 90 days | 13.8% | 12.1% | 14.2% | 79.0% |
| M. Cheap or expensive | 19.9% | 14.9% | 4.8% | 89.9% |
| **L. Learner** | **40.5%** | 31.4% | 20.0% | 99.4% |
| V. Vote | 23.2% | 14.6% | 26.7% | 90.8% |

## 4. The learner, weekly: a near miss
| Line | Needed | Got | |
|---|---|---|---|
| 1. Growth at a 20% drop | 35.6% (1.1 x the bot), and above holding | 40.5% | ok |
| 2. Beats half and half | 17.4% | 40.5% | ok |
| 3. Not luck | Beats 95% of moved calendars | 99.4% | ok |
| 4. Both halves | Above the bot's 46.2% and 22.9% | 55.8% and 43.6% | ok |
| 5. Not fussy: the monthly version | Above 32.4% | 31.4% | **miss, by 1 point** |
| 6. ETH, unchanged | Above 23.8% | 20.0% | **miss** |

**For it:**
- It made more than the bot in all seven full years, 2019 to 2025. In its first year it simply runs the bot.
- 29 of its 38 stretches away from the bot beat staying with the bot. Without its two best stretches it still scores 34.4%.
- Plain account: $100 becomes about $25,900 against the bot's $2,104, but with a 42.2% worst drop against 28.2%.

**Against it:**
- **The day of the week matters too much.** Deciding on another day than Monday gives 25% to 46%, and three of the seven days lose to the bot.
- **On ETH it loses to the ETH bot on all seven days** (11.6% to 21.7%).
- With the overnight fee it falls to 29.8%, below the bot's 30.3%. A small change in the inputs moves it a lot.
- With 14 tries, the chance that at least one beats 99.4% of random calendars by luck is up to about 8%.

## What we learned
1. **The gap between perfect and possible is huge.** The dream result says nothing about what a real chooser earns.
2. **Simple rules cost more than they save.** Trend, recent winner and cheap or expensive all did worse than leaving the bot on. They mostly swap the bot for Bitcoin's deep falls.
3. **The bot already chooses.** It buys in rises, sells short in falls and waits in between. Someone has to beat that, not beat holding.
4. **Outside evidence agrees.** Of 720 ways to switch between stock styles, most did worse than not switching ([Alpha Architect on Dimensional's study](https://alphaarchitect.com/2023/12/timing-equity-factors/)).
   A Bitcoin study that switched on predicted market moods found no clear gain on new prices ([Digital Finance, 2024](https://link.springer.com/article/10.1007/s42521-024-00123-2)).

## What happens next
- The demo bot stays as it is.
- By the plan the exam stays sealed. Letting the learner take it once anyway is Rudolph's decision.
- No other averages, lookbacks, days or sizes on 2018 to 2025.

## Limits
- Eight years hold only two or three big Bitcoin cycles. The bot's own settings were chosen on these prices, and rule B came from them.
- Prices are valued every 4 hours. Resizing a scaled account costs nothing here. Spread before 2021 is assumed (0.10%).
- The hold's 20% hard stop applies to choosers, not to the "hold Bitcoin" line. The perfect choosers use no stop.
- These sizes are for comparing only. A 42% drop breaks the demo's 12% kill switch, and the bot's daily and weekly caps are not simulated.
- Checked: the engine reproduces all 427 demo-bot backtest trades, and cutting the prices off in June 2022 changes no earlier choice or result, on Bitcoin and ETH, so nothing looks ahead.
- Counted as whole accounts, apart from the trade-based tries: 14 here.
- At 10 to 100 times the size, moving the whole account in one minute on Monday would slip first.
