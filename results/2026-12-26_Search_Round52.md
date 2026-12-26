# Search round 52: three ways to improve the Nasdaq fund. None cleared every line, stepping aside came close

26 December 2026. Rudolph: any real improvement on a good fund counts. Plan: [round 52](plans/2026-12-26_Search_Round52_plan.md) · script `backtests/better_fund_round52.py` · numbers: [1989 to 2012](2026-12-26_Search_Round52_old.json), [2013 to 2025](2026-12-26_Search_Round52_check.json)

## In plain words
**Stepping aside** in downtrends makes the Nasdaq a much calmer ride, but you end up with less money, and it works only with some settings. **Holding less in wild times** changed almost nothing. The one addition that helped in every period is still the Bitcoin bot beside the fund ([round 51](2026-12-26_Search_Round51.md)).

## The three ways, Nasdaq-100
Growth a year above cash at the same 20% worst drop:

| | 1989 to 2012 | Times holding | 2013 to 2025 | Times holding (needed 1.1) | All lines met? |
|---|---|---|---|---|---|
| Just hold | 1.7% | | 9.8% | | |
| Step aside (200 days) | 3.7% | 2.24 | 12.9% | **1.31** | **No:** with 100 days 8.8%, below holding |
| Less when wild | 1.5% | 0.88 | 10.0% | 1.02 | No |
| Both | 3.7% | 2.22 | 13.4% | **1.36** | **No:** with 100 days 9.0%, below holding |

The same in plain money, above cash, for 2013 to 2025:

| | A year | Worst drop |
|---|---|---|
| Just hold | **18.1%** | 36% |
| Step aside | 14.5% | **22%** |
| Less when wild | 19.1% | 37% |
| Both | 16.7% | 25% |

- Stepping aside and both beat 96% and 99% of the same moves at random times in 2013 to 2025.
- **S&P 500, 2013 to 2025:** holding 7.6%, stepping aside 7.1%, both 6.7%. The plan said that this disagreement points to luck. Less when wild made 9.3% there, but it lost to holding on 1989 to 2012 (1.6% against 1.9%).
- 1989 to 2012 is decided by one crash, 2000 to 2002.

## With the Bitcoin bot beside it, 2013 to 2025
| Above cash | At the same 20% worst drop | Plain a year | Worst drop | Ahead of hold + bot in reshuffled histories (needed 80%) |
|---|---|---|---|---|
| Hold + bot | 17.2% | **32.7%** | 36% | |
| Step aside + bot | 32.0% | 28.7% | **18%** | 64% |
| Less when wild + bot | 17.2% | 33.8% | 36% | 44% |
| Both + bot | 33.2% | 31.1% | 19% | 51% |

Stepping aside halved the worst drop and cost 4 points a year. The better number at a 20% drop comes mostly from one fall, 2022, and reshuffled histories don't confirm it. So it missed the line too.

## What was checked
- Hiding the future changes nothing, for all 9 versions.
- A separate day-by-day loop for stepping aside gives the same 14.5% a year and 22% worst drop.

## What it means
**Grade: Drop** as improvements, 9 versions, 0 passed. The plain 200-day rule on the Nasdaq keeps its earlier Potential as a calmer way to own it, and it is already a player in the first team and team A of the [paper race](../docs/paper-race.md). No new runner. 2013 to 2025 is now used for all three ways.
