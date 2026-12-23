# 3x Nasdaq only above its 200-day average (2026-12-23)

**Verdict: FAIL, 5 of 8 checks. It made more money than the plain Nasdaq, but the rule did not prevent a crash of 88%, and the leverage did not pay for its risk.**
2026 was not used. [Plan](plans/2026-12-23_Nasdaq3x_Trend_v1_plan.md), committed before the run. Script: `backtests/nasdaq3x_trend_v1.py`.
All numbers below: [`2026-12-23_Nasdaq3x_Trend_v1.json`](2026-12-23_Nasdaq3x_Trend_v1.json), unless linked otherwise.

**In plain words:** the rule tells you to park the fast car when the road looks icy. It mostly works, but it sees the ice late, and at three times the speed one
late brake costs a lot. The same rule in a normal car gave a smoother ride for the risk.

"Return for risk" = growth per year divided by the worst drop. Higher is better.

## The pass bar, set before the run
Headline version: own a 3x fund while the Nasdaq-100 is above its 200-day average, otherwise cash. Trade at the next day's close. October 1986 to December 2025.

| Check | Needed | Got | |
|---|---|---|---|
| 1. Worth it | 3 points a year more than the Nasdaq's 14.7% | 19.9% | ok |
| 2. Survivable | Worst drop no deeper than the Nasdaq's 82.9% | 88.1% | **miss** |
| 3. Pays for its risk | Above the Nasdaq (0.18) and above the same rule without leverage (0.32) | 0.23 | **miss** |
| 4. Not luck | Beats 95% of 1,000 random calendars | 97.7% | ok |
| 5. Not one lucky era | Faster than the Nasdaq in 3 of 4 blocks | 3 of 4 (1986-95: 4.9% against 16.6%) | ok |
| 6. Not fussy | 100, 150 and 250 days also beat the Nasdaq's 0.18 | 0.24, 0.19, 0.21 | ok |
| 7. S&P 500, since 1955 | Better growth and return for risk than owning it | 17.8% against 10.3%; 0.29 against 0.19 | ok |
| 8. Double costs | Lines 1 and 2 still hold | Growth yes (19.5%), drop no (88.3%) | **miss** |

## The main comparison
| 1986 to 2025 | A year | Worst drop | Return for risk | Longest wait for a new high |
|---|---|---|---|---|
| Own the plain Nasdaq | 14.7% | 82.9% | 0.18 | 14.8 years |
| Own the 3x fund all the time | 12.8% | 99.98% | 0.13 | 25.7 years |
| **3x above the 200-day average (headline)** | **19.9%** | **88.1%** | **0.23** | **14.6 years** |
| 2x above the 200-day average | 17.9% | 71.2% | 0.25 | 10.9 years |
| Plain Nasdaq above the 200-day average, no leverage | 12.6% | 39.8% | **0.32** | 7.3 years |

**None of the 24 versions beat the last line's return for risk.** The nearest was the "calm" 150-day version (0.316 against 0.317): 16.0% a year, worst drop 50.6%.

## The crashes, and why the rule doesn't save you
| | Headline version | Plain Nasdaq |
|---|---|---|
| Autumn 1987 (25 Aug to 31 Dec) | -65% | -25% |
| March 2000 to March 2003 | -88% | -78% |
| Oct 2007 to March 2009 | -44% | -53% |
| 19 Feb to 30 April 2020 | -43% | -6% |
| Nov 2021 to Jan 2023 | -45% | -26% |

- **Sudden crash:** on 19 October 1987 the index fell 15% in one day while the rule still held the fund.
- **Long bear market:** from 2000 to 2003 it switched 34 times. Each short rally above the average pulled it back in, just before the next fall.
- It only really helped in the slow slide of 2008.

## Since 2010, with the real fund (TQQQ)
| February 2010 to December 2025 | A year | Worst drop | Return for risk |
|---|---|---|---|
| Headline version | 30.0% | 56.6% | 0.53 |
| Own TQQQ all the time | 41.8% | 81.7% | 0.51 |
| Own the plain Nasdaq | 19.3% | 35.2% | 0.55 |

This is the stretch behind most of the exciting results online. Even here the return for risk is no better than the plain Nasdaq's.
The [published test](https://github.com/susiyuan5/suinvestment/pull/273) quoted in our report (30.5% a year, 48% drop) used extra rules: both the S&P 500 and the Nasdaq 4% above
their averages to buy, 3% below to sell. The plain rule from 2000, with the usual same-close timing, made 10.5% a year with a 95.4% drop; that test shows 15.0% and 86%.

## What we learned
1. **The average is useful, the leverage isn't.** The rule without leverage halved the Nasdaq's worst drop for 2 points a year less growth.
2. **It is wrong most of the time.** 63% of 136 holds lost money, and the best five made almost all the net growth (96%).
3. **It can stay bad for a long time.** 16 of 40 calendar years lost money, and 12% of all 5-year stretches did. In 30% of them the plain Nasdaq did better.
4. **Free borrowing doesn't fix it.** Without any borrowing cost, as on a swap-free Exness index trade, growth rises to 27.6% a year but the worst drop is still 87.3%.

## Could a small, separate pot make sense?
The largest pot that kept the **whole** account's worst drop at 12% or less, with the rest in cash and a reset every January:

| What the pot holds | Pot size | Whole account, a year |
|---|---|---|
| Only cash | - | 3.1% |
| Plain Nasdaq | 14% | 5.3% |
| Headline version (3x) | 9% | 6.2% |
| 2x with the rule | 16% | 6.6% |
| Plain Nasdaq with the rule | 33% | **6.7%** |

A pot works, but the plain Nasdaq with the same rule does at least as well, without a 3x fund. This table was added after the first run and is for information, not part of the pass bar.
12% was the worst drop in the past; the next one can be deeper.

## What happens next
- By the plan the idea is closed: no second round of lengths, sizes or filters on these prices, and 2026 stays unused for it.
- The "plain Nasdaq with the rule" line was a yardstick, not a tested candidate, and must not be treated as a pass.

## Limits
- **Before February 2010 the 3x fund is made up** from the index. Since then the made-up fund matches the real one closely: 41.9% a year against 41.8%.
- **An error was found and fixed.** The first run counted price differences between two files as dividends, about 50% too much in 2000. It made everything look better
  (the headline 24.3% a year, 81.8% drop). It was caught because the plain Nasdaq came out too high. Dividends now come from one file, with a check. No rule or pass bar changed, and the first run failed too.
- Nasdaq prices are index closes. S&P 500 results before the 1980s are flattering, because nobody could trade the whole index daily at 0.05%.
- Forty years hold only a few big crashes, and the Nasdaq is chosen with hindsight.
- Income tax is left out. US funds also bring US estate tax: it can apply to a non-US person's US assets above $60,000, at up to 40%
  ([Daily Maverick](https://www.dailymaverick.co.za/article/2026-08-17-us-asset-may-not-be-the-best-bet-when-it-comes-to-estate-planning/)).
- Checked: the headline was recalculated with separate code (same growth and drop), and cutting the prices off in June 2005 leaves all earlier results of all 24 versions unchanged, so none looks ahead.
- Counted apart from the project's tries, like the hold-Bitcoin versions: 24 here.
- At 10 to 100 times the size, the fund is big enough; selling everything at one close would slip first.
