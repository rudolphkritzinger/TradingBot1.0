# Six ideas marked "worth another try" sat one exam on unseen prices. None passed

26 December 2026, on Rudolph's request. Plan and bar, written before: [plan](plans/2026-12-26_Retest_potential_plan.md) · scripts `backtests/retest_potential.py`, `research/retest_questions.py` · numbers: [exams](2026-12-26_Retest_potential.json), [two questions](2026-12-26_Retest_questions.json)

## In plain words
Six ideas that looked promising on old homework sat an exam on prices they had never seen, with their rules unchanged. All six failed, so all six are now Drop. Two came close: both trade at the end of the month. They were real for a long time, but outside the US they have hardly paid since 2015.

## The exams
R is the amount risked on one trade. "Won for 1 lost" is the profit factor, with the range that holds 90% of 5,000 reshuffles of whole years.

| Idea | Exam | Trades | Won for 1 lost (1.2 needed) | Good years (75% needed) | Worst drop (15R at most) | Beats random (95% needed) | Double costs (above 1.0) | Later part (1.1 needed) | Lines missed |
|---|---|---|---|---|---|---|---|---|---|
| R1 US500 opening range | 2005 to 2023 | 4,039 | 0.85 (0.80 to 0.90) | 11% | 274R | 57% | 0.75 | 0.97 | 6 of 7 |
| R2 Bonds at month end | 7 countries and the US before October 1997, 1978 to 2024 | 548 months | **1.24** (1.01 to 1.53) | 57% | 10.8R | 100% | 1.01 | 1.50 | 1 of 8 |
| R3 Month-end laggard | 5 countries and the US before October 1997, 1982 to 2024 | 390 months | **1.50** (1.19 to 1.91) | 67% | 7.9R | 100% | 1.34 | 1.64 | 1 of 8 |
| R4 Gold into the weekend | 1975 to 2006 | 1,515 | 1.00 (0.87 to 1.16) | 50% | 88R | 96% | 0.91 | 1.05 | 5 of 7 |
| R5 After a quiet day | April 2003 to April 2017 | 2,519 | 1.11 (0.98 to 1.26) | 53% | 39R | 100% | 1.00 | 1.08 | 5 of 7 |

**R6, index above its 200-day average,** ten countries, 1985 to March 2024: 1.7% a year at a 20% worst drop, holding 2.2%. Ahead of holding in 3 of 10 countries. It missed 4 of 5 lines. It did beat 98.5% of copies with moved dates, and it was ahead in the later half (3.9% against 2.5%). So it is a calmer way to hold, not a better one, as in round 52.

## The two near misses
- **R2 and R3 missed only the line on good years.** That line was written before the run, so they are out.
- **Since 2015 they have paid little abroad:** 1.09 for bonds and 0.96 for the laggard. Those are the cleanest years of the exam.
- One day later they still earned (1.19 and 1.50), so it isn't a trick of closing prices.
- Without the best five months: 1.16 and 1.39.
- Japan lost in both. Germany was the best in both (1.63 and 2.07).
- In the US, where they were found, the laggard made 1.82 on December 2015 to March 2024 with 63 trades. Those years were seen.
- Month-end bonds stay a player of the first team in the paper race, because locked runners don't change.

## Which ideas were retested, and why not the others
| Group | Ideas |
|---|---|
| **1. Retested now** | The six above |
| **2. Not retested: no unseen prices left, or its one try is used** | The four teams, the team without a coin bot, the two fund mixes, the funding fees and the new-coins partner (all used up to 2025, most also 2026; the paper race decides). Coins that follow Bitcoin late (missed its one check). Trend following across many markets (free prices end in March 2024, and almost all of them were used) |
| **2b. Unseen years exist, but there is no reason to spend them** | Indices after fear jumps, and an index that closes near its low: both already lost in the later part of the years they were found on |
| **3. Covered by another test** | Holding Bitcoin in uptrends: the chooser that only followed the trend made 21.3% a year against 32.4% for the bot ([chooser](2026-12-25_BTC_Chooser_v1.md)) |
| **Says "look again", but can't be done** | Pairs of leveraged funds (round 37) need the real fee for borrowing each fund. I know no free history of it |

The Bitcoin bot keeps its grade. Its exam is the demo.

## Question 1: what is left without the bots' trend rules?
Growth a year at the same 20% worst drop, July 2020 to 2025. All these years were seen before. Here the interest on idle money counts and the last week is included, so the numbers differ a little from the [ranking](2026-12-26_Team_ranking.md).

| | With the bots | Bitcoin and ETH simply owned instead | Without them |
|---|---|---|---|
| First team + helper | 45.8% | 36.9% | 27.4% |
| Team A | 57.7% | 33.3% | 46.5% |
| Team B + helper | 65.9% | 39.1% | 42.1% |
| **Team C** | 50.0% | 26.5% | **15.8%** |
| Bitcoin bot alone | 23.4% | 10.2% | |
| ETH bot alone | 21.4% | 12.4% | |

- **The trend rules do add something:** 9 to 27 points a year over simply owning the coins.
- **Team C leans on them most.** Without the two bots less than a third is left.
- **But from 2023 to 2025 owning Bitcoin beat the Bitcoin rules:** 42.2% against 31.5%.

## Question 2: could the best result be luck?
**The Bitcoin bot.** Same trades, same exits, but the side (buy or sell) picked by a coin:

| Years | Trades | Total | Without the best 10 | A coin does this well | The same, corrected for 576 tries |
|---|---|---|---|---|---|
| 2018 to 2025 (chosen on these) | 427 | +149.3R | +27.0R | 0.26% | 78% |
| 2021 to 2025 (later years) | 283 | +69.8R | -38.8R | 15% | not proof |
| **2013 to March 2018 (never used to choose)** | 251 | +202.1R | +105.1R | **0.004%** | **2%** |

- On 2018 to 2025 alone, luck is a fair explanation: with 576 tries, one this good turns up 78% of the time. That is the strictest reading, because many tries are alike. Counting only the 18 versions of its own test gives 5%.
- **2013 to March 2018 is the real evidence.** Nobody had used those years, and even after correcting for all tries luck explains it only 2% of the time.
- **So the rules probably had a real edge, and it looks weaker since 2021.** In those later years a coin does as well in 15 of 100 tries, and always buying made +72.6R.

**Team C on 2026.** One of four teams passed. In 1,000 made-up versions of that year:
- If no team was better for its risk than the bot, at least one passed 34% of the time, and exactly one 16%.
- If all were as good as they looked, exactly one passed 13% of the time.
- **So "one of four" fits both stories about equally well.** Team C's pass is hardly evidence by itself.

## An error found on the way
The first test of the month-end laggard ([24 December](2026-12-24_Pattern_round1.md)) compared it with other days of the same month. That was unfair: a month is only traded once the gap has grown large, so its earlier days are bad days by selection. On made-up noise that comparison was "beaten" 95% to 100% of the time. With a fair comparison the old US result still beats 99% to 100%, so its numbers were right for the wrong reason and no earlier grade changes.

## Traps
- **Six exams, six misses** is a hard result, but a real small edge can miss too, mostly on the line for good years.
- Costs of the 1980s were higher than charged here, so the old profits are flattered.
- R1's prices before 2016 come from another broker than Exness.
- Six frozen settings, counted apart in [STATUS.md](../STATUS.md). No new versions. 2026 was not read.
