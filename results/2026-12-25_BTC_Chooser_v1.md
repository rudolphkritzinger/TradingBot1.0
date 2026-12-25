# Bot, hold or cash: can a chooser beat the Bitcoin bot? (2026-12-25)

[Plan](plans/2026-12-25_BTC_Chooser_v1_plan.md), committed before the run · script `backtests/btc_chooser_v1.py` · numbers: [all versions](2026-12-25_BTC_Chooser_v1.json),
[extra looks](2026-12-25_BTC_Chooser_v1_details.json) (`research/btc_chooser_details.py`). Bitcoin, 22 March 2018 to 31 December 2025. 2026 was not used.

## In plain words
A coach picks one of three players each week: the bot, holding Bitcoin, or cash. A coach who already knew the results would get absurdly rich.
A real coach has to guess, and 13 of our 14 coaches did worse than leaving the bot on. One coach, the learner, did better on 2018 to 2025, but failed its exam on older prices.

**Verdict: Drop.** 0 of 14 versions passed all six lines on 2018 to 2025. Rudolph let the one near miss take an exam on Bitcoin 2013 to March 2018. **It missed all three lines** (section 5).
**The good news from the exam:** the demo bot's own unchanged rules did very well on those five years.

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

## 5. The exam: Bitcoin 2013 to March 2018, once
Prices this project had never scored (Bitstamp). Nothing was changed after the practice run. Numbers: [exam](2026-12-25_BTC_Chooser_v1_exam.json),
[details](2026-12-25_BTC_Chooser_v1_exam_details.json) (`research/btc_chooser_exam_details.py`).

| Line | Needed | The learner got | |
|---|---|---|---|
| 1. Growth at a 20% drop | 109.4% (1.1 x the bot's 99.5%), and above holding's 30.2% | 42.0% | **miss** |
| 2. Beats half and half | 68.5% | 42.0% | **miss** |
| 3. Not luck | Beats 95% of moved calendars | 93.5% | **miss** |

- It held Bitcoin 70% of the time and took its deep falls: worst drop of the plain account 77.3%, against 25.4% for the bot.
- With four times the costs it still loses to the bot, 43.0% against 59.9%.
- **By the rule agreed beforehand: Drop, no second look.**

### What the exam says about the demo bot
The same rules as the demo bot, no overnight fee, 0.10% spread. "PF" = money won divided by money lost. "R" = the amount risked on one trade.

| | 2013 to March 2018 |
|---|---|
| Trades | 251 (153 buys, 98 sells) |
| PF | **2.72** (2.55 at double costs, 2.24 at four times the costs) |
| Total and worst drop | +207.6R, 8.4R |
| Years | All 5 full years profitable, +25.1R to +60.9R |
| Without its 5 best trades | PF 2.24 |
| Against random directions | Beats 100% (whole months flipped together) |
| Against always buying at the same moments | +202.1R against +181.8R, both with the overnight fee |

- **This is the best evidence so far that the rules are not a lucky fit to 2018 to 2025.** The settings were never picked on these years.
- **But the edge shrinks:** PF 2.72 here, 1.61 on 2018 to 2025 and 1.21 in 2026 (the last two with the overnight fee, [STATUS.md](../STATUS.md)). Expect today's bot to look like the later numbers.
- Early Bitcoin was wild and thin. Real fills would have been worse than 0.10% spread, and selling short was hard then.
- We already knew that Bitcoin trended strongly in those years, so this is weaker proof than new prices. The plan set no pass bar for the bot here, so **its grade and the demo test don't change.**

## What we learned
1. **The gap between perfect and possible is huge.** The dream result says nothing about what a real chooser earns.
2. **Simple rules cost more than they save.** Trend, recent winner and cheap or expensive all did worse than leaving the bot on. They mostly swap the bot for Bitcoin's deep falls.
3. **The bot already chooses.** It buys in rises, sells short in falls and waits in between. Someone has to beat that, not beat holding.
4. **Outside evidence agrees.** Of 720 ways to switch between stock styles, most did worse than not switching ([Alpha Architect on Dimensional's study](https://alphaarchitect.com/2023/12/timing-equity-factors/)).
   A Bitcoin study that switched on predicted market moods found no clear gain on new prices ([Digital Finance, 2024](https://link.springer.com/article/10.1007/s42521-024-00123-2)).

## What happens next
- The idea is closed. No other averages, lookbacks, days or sizes on these prices.
- The demo bot stays as it is, and its demo test is still the proof that counts.
- Bitcoin 2013 to March 2018 is now used up for trend ideas and choosers.

## Limits
- Eight years hold only two or three big Bitcoin cycles. The bot's own settings were chosen on these prices, and rule B came from them.
- Prices are valued every 4 hours. Resizing a scaled account costs nothing here. Spread before 2021 is assumed (0.10%).
- The hold's 20% hard stop applies to choosers, not to the "hold Bitcoin" line. The perfect choosers use no stop.
- These sizes are for comparing only. A 42% drop breaks the demo's 12% kill switch, and the bot's daily and weekly caps are not simulated.
- Checked: the engine reproduces all 427 demo-bot backtest trades, and cutting the prices off in June 2022 changes no earlier choice or result, on Bitcoin and ETH, so nothing looks ahead.
- Counted as whole accounts, apart from the trade-based tries: 14 here.
- At 10 to 100 times the size, moving the whole account in one minute on Monday would slip first.
