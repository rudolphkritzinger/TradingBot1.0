# Search round 56: companies thrown out of an index. They kept falling behind, Drop

26 December 2026. Plan: [round 56](plans/2026-12-26_Search_Round56_plan.md) · script `backtests/index_round56.py` · numbers: [old prices](2026-12-26_Search_Round56_practice.json)

## In plain words
We expected companies to recover after index funds were forced to sell them. They didn't. Betting against companies that had just joined didn't pay either. 2021 to 2025 stays unopened.

## Gain for the risk (1.04 needed for a helper, 0.7 for a star)
| Player, held for 126 trading days | July 2016 to September 2018 | October 2018 to 2020 |
|---|---|---|
| Buy the ones thrown out | -0.66 | -0.11 |
| Bet against the new ones | -0.14 | -0.63 |
| Both | -0.47 | -0.34 |

- Buying the ones thrown out lost in every one of the five years, and at every length we held (63, 126 and 252 days).
- **Costs are not the reason:** without them the scores are nearly the same.
- The best single number, 0.42 for betting against new companies for 63 days after 2018, was -0.21 before.
- **Luck:** 1 of 40 searches with companies drawn by chance locked something.

## A plain count, without any sizing or hedge ratio
Average result against the fund of small companies, from the close of the first day out or in:

| | 63 days | 126 days | 252 days |
|---|---|---|---|
| Thrown out | -0.6% | -4.2% | **-12.2%** |
| New | -1.7% | -0.5% | -0.8% |

The companies thrown out fell further behind the longer we waited. Betting against them is not a plan either: it was seen only now, and the program's version of it scores 0.35 at best over a year's hold, before the extra cost of borrowing shares in trouble.

## Follow-up: only the companies that joined the S&P 500
Rudolph asked on 26 December if companies that just joined do better. A plain count of 100 of them, July 2016 to 2020, before costs (`research/index_added_round56.py`). It starts at the close of their first day in the index, and the first line covers the days before:

| | Average against the S&P 500 fund | Middle company | Ahead of the fund |
|---|---|---|---|
| 10 days before, until the day before joining | 0.0% | -1.2% | 39% |
| 3 months after | -0.7% | -2.1% | 44% |
| 6 months after | -2.9% | -5.8% | 38% |
| 1 year after | -4.1% | -7.7% | 41% |

Buying them doesn't pay. Betting against them isn't proven either: the averages are less than two standard errors from zero, and the program's version lost in both halves. The first line does not catch the jump on the day of the announcement, because the list has no announcement dates.

## What we learn
My best guess, not tested: the forced sale is announced days before, so others buy the shares from the funds and take any recovery before we can. A forced seller helps us only when nobody is waiting for them. This was the fifth try with single US companies (rounds 11, 18, 20, 50 and now 56). Leave them alone.

## Traps
- Only 165 companies were thrown out, and Wikipedia's list for the S&P 400 has gaps.
- We buy after the first day out. The bounce may come earlier, between the announcement and the change. That needs announcement times, which the list doesn't have.
