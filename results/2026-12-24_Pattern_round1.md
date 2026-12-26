# Pattern ideas, first round: month end and Tokyo work, oil doesn't

**Correction, 26 December 2026:** the random comparison for the month-end laggard was unfair, because it moved only the trading days inside months already picked for a big gap. With the whole rule moved to other days, the US result still beats 99.6% or more, so the grade didn't change then. Both month-end ideas later failed one exam on unseen prices and are now Drop ([retest](2026-12-26_Retest_potential.md)).

**Result: three rules score 60 or more and deserve a deeper look: bonds at month end (97), Tokyo payday dollars (94) and the month-end laggard (60, capped).
All three oil ideas score 0.** 15 versions tested. 2026 stayed locked, except oil Thursdays after the chart ended.

**In plain words:** patterns hold up when somebody has to trade at a known time, like a fund at month end or a Japanese importer on payday. Oil's Thursday
had no such reason, and over 21 years it was an ordinary day.

Plans, committed before any run: [month end](plans/2026-12-24_MonthEnd_v1_plan.md), [Tokyo](plans/2026-12-24_TokyoFix_v1_plan.md), [oil](plans/2026-12-24_Oil_Weekdays_v1_plan.md).
Every trade: `runs/2026-12-24_US500BOND_MONTHEND_v1.json`, `runs/2026-12-24_USDJPY_TOKYOFIX_v1.json`, `runs/2026-12-24_USOIL_WEEKDAYS_v1.json`.
Check years: [month end](2026-12-24_MonthEnd_v1_check.json), [Tokyo](2026-12-24_TokyoFix_v1_check.json), [oil](2026-12-24_Oil_Weekdays_v1_check.json).

(R = the amount risked on one trade. PF, profit factor = money won divided by money lost. Score: 60+ dig deeper, 35 to 59 shelf, under 35 set aside.)

## Scores
| Idea | Judged on | Trades | PF | PF at double costs | Hardest random comparison beaten | Profitable years | Worst drop | Total | **Score** | Old grade |
|---|---|---|---|---|---|---|---|---|---|---|
| 2. US bonds, last 3 days of the month | 2016-2025 | 118 | 1.79 | 1.65 | 100% | 9 of 10 | 3.9R | +13.6R | **97** | Potential |
| 3. Tokyo payday dollars | 2022-2025, the lower of two periods | 280 | 1.43 | 1.27 | 100% | 4 of 4 | 4.5R | +20.1R | **94** | Potential |
| 1. Month-end laggard, gap of 2 points or more | 2016-2025 | 81 | 2.32 | 2.18 | 98% | 9 of 10 | 3.2R | +17.0R | **60** (cap: under 100 trades) | Potential |
| 5. Oil on Thursdays | 2005-2025 | 1,089 | 0.96 | 0.87 | 14% | 7 of 21 | 34.0R | -11.1R | **0** | Drop |
| 8. Oil big day follows through | 2013-2025 | 422 | 0.85 | 0.69 | 48% | 3 of 13 | 12.8R | -8.5R | **0** | Drop |
| 14. Oil weekday profile | 2010-2025 | 2,150 | 0.78 | 0.70 | 1% | 0 of 16 | 123.8R | -122.8R | **0** | Drop |

**A high score is not a high return.** The score says how believable a pattern is. At 0.25% risk per trade, Tokyo's +20.1R in four years is about 1.3% a year,
and bonds' +13.6R in ten years about 0.3% a year. They would be small, steady helpers next to the Bitcoin bot, not replacements.

## Month end (ideas 1 and 2)
Picked on 1998-2015, then checked once on 2016-2025:

| Version | PF 1998-2015 | Beats other days | Beats coin flip | PF 2016-2025 |
|---|---|---|---|---|
| A1 Laggard, last 5 days | 1.58 | 100% | 99% | not checked |
| A2 Laggard, last 3 days | 1.71 | 100% | 92% | not checked |
| A3 Laggard against leader | 1.40 | 98% | 99% | not checked |
| **A4 Laggard, gap of 2 points or more (picked)** | 1.87 | 100% | 100% | 2.32 |
| B1 Bonds, last 5 days | 1.64 | 100% | - | not checked |
| **B2 Bonds, last 3 days (picked)** | 2.08 | 100% | - | 1.79 |

- Bonds rose 0.36% on average in the last three days of the month and lost 0.38% over the rest of it (TLT fund, 2016-2025). So this isn't just bonds going up.
- **It is one bet, not two.** In 58 of 82 months the laggard was bonds, and the two rules' results move together (correlation 0.38).
- **Weak spot:** published studies already used most of these years, so "unseen" is generous.
- The check has 118 months, not the planned 120: the stop needs 20 earlier days, so it starts in March 2016.
- Entries assume a fill at the closing price that also gives the signal. A real bot would act a few minutes earlier.

## Tokyo payday dollars (idea 3)
| T1: buy at 17:55, sell at 02:55 SA time | Trades | PF | Average move on paydays | On other nights | Years | Score |
|---|---|---|---|---|---|---|
| 2005-2017 | 916 | 1.61 | +0.066% | 0.000% | 12 of 13 | 97 |
| 2018-2021 (information) | 278 | 1.43 | +0.035% | +0.005% | 4 of 4 | 90 |
| **2022-2025 (counts, the lower one)** | 280 | 1.43 | +0.048% | +0.009% | 4 of 4 | 94 |

- **Weak spot: it is thin.** The average gain is 0.048%, and I assumed 0.012% in costs. The real Exness spread decides whether it survives.
- It is smaller than before 2018. In a separate simple count without the stop, 2022-2025 alone is suggestive, not certain (t = 1.5; 2 is the usual line).
- T2 (6 hours) scored 40 on 2022-2025, so the start time matters. T3 (then sell) scored 100 there. Both were for information, so neither replaces T1.
- February has no 30th, so it has five paydays. 11 paydays were skipped because the market was closed or had a hole in the prices.
- It passes the strict bar's numbers on 2005-2017. It stays Potential until the real spread is measured and the once-only 2026 check is done.

## Oil (ideas 5, 8 and 14)
| 2005-2025 | Mon | Tue | Wed | Thu | Fri |
|---|---|---|---|---|---|
| Days that rose | 47% | 51% | 52% | 53% | 52% |
| Average move | -0.14% | -0.03% | +0.05% | +0.10% | +0.08% |
| Average size of the move, up or down | 1.62% | 1.65% | 1.81% | 1.59% | 1.57% |

- **Thursday is the best day by a hair, but too little to pay the costs.** Shuffled weekday labels gave a best day at least as good 86% of the time. Oil also doesn't move more
  on Thursdays: Wednesday is the biggest day.
- **The 16:30 to 18:00 stretch** from the chart averages +0.007% on Thursdays: nothing.
- **Thursdays after the chart ended** (information): 6 of the 8 from 22 October to 10 December 2026 rose. The price set ends before 17 December. That is the same strong 2026 run, too few to outweigh 1,089 others.
- **Big days** looked good on 2005-2012 (PF 1.22 to 1.41), then lost on 2013-2025. The unseen years did their job.
- **Weekday profile:** the profile kept changing from year to year, and the rule lost in all 16 years. Following the 04:00 New York direction with no weekday at all lost less (PF 0.86).
  So the weekday added nothing.

## Checks
- The good results were worked out a second time with separate code and no stop, and pointed the same way.
- The oil prices match the older free set exactly in the three months compared (March 2005, June 2012, September 2019).
- No oil session traded under $10 in this set, so the April 2020 rule never applied.
- Costs are assumptions: 0.02% a side for month end, 0.012% a round trip for dollar-yen, 0.07% for oil. No overnight fee.
- **Tries:** 15 new, counted in [STATUS.md](../STATUS.md).

## Before a demo
| Idea | Still open |
|---|---|
| Tokyo | Real Exness spread at 17:55 and 02:55 SA time; an exception to the flat-at-rollover rule; the 2026 check |
| Month end | An exception to the weekend rule; a US bond market (not confirmed at Exness); the 2026 check |

Scripts: `backtests/month_end_v1.py`, `backtests/tokyo_fix_v1.py`, `backtests/oil_weekdays_v1.py`, shared parts in `backtests/pattern_lib.py`.
