# Past tests, graded again: Drop, Potential or Candidate (2026-12-23)

**Result: no Candidates, 12 Potential, 12 Drop** (since then the US500 gap fade, the US500 noise band and Bitcoin Mondays were refined and dropped, so 9 and 15). No new versions, no new tries, 2026 not used.
Definitions, committed before the results files were opened for grading: [three grades](plans/2026-12-23_Three_Grades_plan.md).
Scripts: `research/grade_past_tests.py` (every version's grade: [grades_first_look.json](grades_first_look.json)) and `research/grade_extra_checks.py`.

**In plain words:** the first look is now an audition, not the final exam. Twelve ideas get a callback. A callback means "worth one more try", not "it works".

## The Bitcoin demo bot is Potential, not Candidate
The new Candidate grade only counts years the settings were not picked on: 2021 to 2025 for this bot ([step 7](2026-12-20_BTC_TrendH4_step7.md)).

| Line | Needed | Got | |
|---|---|---|---|
| Profit factor | 1.2 | 1.42 | ok |
| Trades | 150 | 283 | ok |
| Worst drop | 15R or less | 12.2R | ok |
| Profitable years | 4 of 5 | 4 of 5 | ok |
| 2026 check | 1.1 and a profit | 1.21, +8.2R | ok |
| Beats random directions | 95% | **77.5%** | **miss** |
| Beats always buying | more than +72.6R | **+69.8R** | **miss** |

Over all of 2018 to 2025 it beat 100% of random directions ([v1b](runs/2026-12-15_BTC_TRENDH4_v1b.json)), so its skill at picking the direction came mostly from the early years.
Since 2021, always buying at its entries did slightly better. The trailing stop and Bitcoin's rise explain much of the later profit.
The last two lines are new (`grade_extra_checks.py --btc`); step 7 did not measure them. **Nothing changes for the demo:** it was approved under the earlier rules and has its own pass bar.

## Potential, in the order I would refine them
| Idea, leading version | Trades | Profit factor | Beats random | Main weakness | Unseen prices that could settle it |
|---|---|---|---|---|---|
| **Bitcoin trend breakout** (on demo) | 427 | 1.61 | 100% | See above. Together with ETH: 1.69, but ETH was picked as the best of eight | New demo trades |
| **US500 gap fade, held 5 days** | 101 | 1.42 | 90% | Few trades; only 0.6R better than always buying | **Refined the same day and dropped:** PF 1.11 on unseen 2016 to 2023 ([result](2026-12-23_US500_GapFade_v2.md)) |
| **Bitcoin: follow the weekend move on Monday, 24 hours** | 409 | 1.29 | 100% | Tiny gain per trade (0.04R); lost in 2021 and 2025 | **Refined on 2026-12-24 and dropped:** PF 1.08 on 16 other coins ([result](2026-12-24_BTC_Mondays_v2.md)) |
| **Nasdaq only above its 200-day average, no leverage** | about 7 a year | 12.6% a year, worst drop 39.8% | 99.8% on return for risk | Grows slower than just holding (14.7%), and its drop is over three times the 12% kill switch | Other countries' indices |
| **US500 outside its usual noise band** | 213 | 1.30 | 96% | All profit came from 2024; 2025 lost 6.1R | **Refined on 2026-12-24 and dropped:** PF 0.99 on 2016 to 2023 ([result](2026-12-24_US500_NoiseBand_v2.md)) |
| Buy index dips | 473 | 1.19 | 85% | Lost in 2022 and 2025 | Indices not in the test |
| US500 opening range breakout, 30-minute box | 401 | 1.16 | 97.5% | 2025 made only 1.0R; breaks even at double costs | US500 before Dec 2023 |
| Hold Bitcoin in uptrends | 53 holds | +129.0% | 98.2% | The demo bot gives more for the risk (1.55 against 1.19) | Other coins |
| Gold in the Asia session | 1,031 | 1.15 | 84.5% | Only 1 of 18 versions qualifies | **Refined on 2026-12-24 and dropped:** PF 0.89 on unseen 2006 to 2016 ([result](2026-12-24_Gold_round1.md)) |
| Trend following across many markets | 2,433 | 1.26 | 98.3% | Paid almost nothing since 2012; needs a far larger account | April 2024 onwards |
| Breakout after a quiet day | 1,907 | 1.06 | 100% | Worst drop 39.9R; loses at double costs | None at hand |
| Gold at the London open | 1,762 | 1.05 | 99.5% | Worst drop 51.5R; loses at double costs | **Refined on 2026-12-24 and dropped:** PF 1.06 on unseen 2006 to 2016 ([result](2026-12-24_Gold_round1.md)) |

The last three or four are Potential by the numbers, but I would not spend time on them. The 3x Nasdaq also clears the first look (beats 97.7%),
but the same rule without leverage gives more for its risk, so the plain version leads that idea.
The Nasdaq's 99.8% is new (`grade_extra_checks.py --nasdaq`): it had been a yardstick without a random comparison. On growth alone it beats 80.0%.

## Drop
| Idea | Why |
|---|---|
| First 30 minutes predicts the last 30 (US500) | Beats 80% at best, but only 1 of 5 neighbours makes money; held for days, 78% |
| Opening drive pullback (US500) | Best version breaks even, beats 46% |
| Overnight range (US500) | Best version beats 56% |
| Trend breakout on gold | 1.07, but only 1 of 3 neighbours makes money. **Borderline, see below.** Refined without the fee on 2026-12-24: still dropped ([result](2026-12-24_Gold_round1.md)) |
| Turn of the month | 1.21, but beats 77.5% (needs 80%). **Close** |
| Bitcoin evening hours | Loses money in all 8 years |
| Bitcoin weekend futures gap | All 6 versions lose money |
| Defender for the Bitcoin bot | 23 of 24 versions lose money; the other has no profitable neighbour |
| Trend breakout on eight other coins | Failed its check on markets it was not picked on ([stage 1](2026-12-23_Coins_TrendH4_stage1.md)) |
| The new ETH version (longs only) | Failed its check on 2026 prices ([2026 check](2026-12-23_ETH_TrendH4_v2_2026_check.md)) |
| Small and mid-size stocks at new highs | Best version beats 69% of random stocks ([result](2026-12-23_StockTrend_v1.md)) |
| Qullamaggie-style stock picker | Loses money, beats 55% at best ([result](2026-12-23_StockPicker_Test1.md)) |

VPIN was never run, so it has no grade.

## What to keep in mind
- **The first look lets a lot through.** Half of the ideas pass it, some with a profit factor barely above 1. The best of 12 or 24 versions often beats 80% of random by luck.
  The thresholds stay as they were fixed; changing them now would be fitting them to the answer.
- **Overnight fees.** Older tests include them, and Rudolph's account is swap-free. Without them, gold trend would become Potential (1.18, 3 of 3 neighbours, 91% of random, but
  that random comparison still includes the fee). No other Drop in the trade-by-trade tests that saved a no-fee figure changes.
- **"Beats random" is not one yardstick.** Each test keeps its own: random direction, random entry times or random calendars.
- **Opposite or separate ideas in one file** (fade and break, the four multi-day ideas) are graded apart, so they don't count as each other's neighbours.
- Of the 40 Bitcoin and 15 repaired trend versions many also clear the first look. They belong to the Bitcoin trend idea and already had three rounds, so I would not spend another on them.
