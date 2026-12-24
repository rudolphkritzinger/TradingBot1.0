# Gold ideas, round 1: test plan

Written 2026-12-24, before any version was run. Rudolph asked to start testing the gold ideas; every rule and number below is Claude's choice.

**In plain words:** three old gold ideas looked half-decent on 2017 to 2025. We may improve each one once, and then it sits an exam on prices it has never seen: 2006 to 2016.
Two new ideas sit the exam straight away.
**What would prove an idea wrong:** the same trades on random days or in random directions do as well.

## Prices
| Part | Years | Source |
|---|---|---|
| Practice years, used to pick a version of the old ideas | May 2017 to 2025 | Rudolph's Exness export, XAUUSDm |
| **Exam years, never used in this project** | June 2006 to 2016 | Oanda gold, [free set](https://huggingface.co/datasets/bunqi/OANDA_XAUUSD_Gold) |
| 2026 | locked | |

The exam years hold a strong rise (to 2011) and a long fall (2013 to 2015), so a rule that only works in a rising market shows.

## Old ideas: one round of refining each, with the reason for each change
The starting versions and their weak spots are in the [first gold tests](../2026-12-15_Niche_v1.md).

| Idea | Starting version | Changes tried | Why | Versions |
|---|---|---|---|---|
| **G1 Trend breakout, 4-hour bars** | 100-bar break, 200-bar average filter, first stop 2 ATR, trailing stop 4 ATR, closed on Friday | Hold through the weekend, yes or no | Closing every Friday cuts long trends short, and this idea lives on long trends | 8 (2 x 2 x 2) |
| | | Buy only, or buy and sell | A [study of 4,000 gold rules](https://quantpedia.com/an-extensive-test-of-market-timing-strategies-in-the-gold-market/) found that the ones that held up step aside in falling markets | |
| | | 55 or 100 bars | Neighbour check | |
| **G2 Asia hours** | Buy 23:00 UTC, sell 12:00 UTC, only above the 50-day average, stop 1 night's range | Stop 1 or 2 ranges | The wider stop did better, and it was the widest one tried. A slow drift needs room | 4 (2 x 2) |
| | | Sell at 08:00 or 12:00 UTC | Neighbour check | |
| **G3 London breakout** | First break of the 00:00 to 07:00 UTC range, target 3R, out at 19:00 UTC | Target 3R, or none | The farthest target did best, and it was the farthest one tried | 4 (2 x 2) |
| | | Any direction, or only with the 50-day average | A break with the trend should run further | |

Pick: the version with the best middle profit factor of itself and its neighbours on the practice years, no overnight fee. Only that version sits the exam.
The starting version is shown beside it for information.

## New ideas: no tuning, the first version counts
| Idea | Rule | Why it might work | Versions |
|---|---|---|---|
| **G4 Gold into the weekend** | Buy Thursday 20:00 UTC, sell Friday 19:00 UTC, stop 1 daily ATR | Nervous investors may buy protection before the weekend. One blogger found [+0.10% on Fridays since 2007](https://beyondpassive.substack.com/p/the-friday-gold-trade-a-conditional); another found [no weekday edge](https://www.mql5.com/en/blogs/post/785731) | 2: every week; only above the 50-day average (information) |
| **G5 Sell gold in Western hours** | Sell 08:00 London time, buy back 15:00 (the London price-setting), stop half a daily ATR | A [thesis](https://research.cbs.dk/en/studentProjects/gold-price-dynamics-around-the-clock/) found that gold falls around the London price-setting | 2: from 08:00; from 13:00 (information) |

Scored on 2006-2016 and on 2017-2025; **the lower score counts**. "Unseen" is generous here, because the published work used many of these years.

## Costs
- 0.03% of price per round trip, for spread and slippage: an assumption. The recorded Exness spread was about 0.017% in 2021 and 0.005% in 2025 (typical minute, Exness export). Then double.
- **Main case: no overnight fee,** because Rudolph's account is swap-free. I could not confirm that this covers gold. Second case: 0.02% a night, three nights on Wednesday, as in the first gold tests.

## Random comparisons (2,000 runs each, the hardest counts)
| Idea | Compared with |
|---|---|
| G1 | Same exits and same direction, entered at random moments in the same year; for two-way versions also a coin-flip direction |
| G2 | Same nights and holding time, entered at random times of the day |
| G3 | Coin-flip direction |
| G4 | The same trade on other weekdays in the same year; coin-flip direction |
| G5 | Same length, other times of day in the same year; coin-flip direction |

## How it is judged
The [score from 0 to 100](../2026-12-24_Pattern_ideas.md): 60 or more: dig deeper. 35 to 59: shelf. Under 35: set aside. Under 100 trades: 60 at most.
The [three grades](2026-12-23_Three_Grades_plan.md) are shown beside it. For G1, G2 and G3 this is their one round, so the exam decides:
**Candidate** needs profit factor 1.2+, 150+ trades, worst drop 15R or less, 95% of random beaten, 9 of 11 years profitable, and more than always buying (two-way versions). A miss is a **Drop**.
Nothing goes on the demo from this test. Tries: 20 versions, 4 of them the same settings as before, so **16 new**.

## Known limits
- Holding through the weekend breaks a current rule. A hard stop can't protect against a price jump on Sunday night; the test fills such a jump at the opening price.
- Daily loss cap, four-loss pause and news pauses are not simulated.
- Not tested: gold by season (September, November, January). One trade a year is too few to judge.
- At 10 to 100 times the size: the 23:00 UTC entry gets worse first, because the market has just reopened and is thin.
