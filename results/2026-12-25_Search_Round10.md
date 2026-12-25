# Search round 10: hold the strongest funds from one wide list. Nothing beat holding

25 December 2026. [Plan](plans/2026-12-25_Search_Round10_plan.md) · script `backtests/fund_round10.py` · [numbers](2026-12-25_Search_Round10_practice.json) · extra look: `research/fund_round10_details.py`

## In plain words
Each month we held the few funds that had risen most, out of the 100 most traded at that moment: sectors, countries, gold, bonds and more. It didn't work. By the time a fund tops the list, much of its rise is often over. The rule bought oil and metals at the end of June 2008, and silver at the end of April 2011, just before they fell.

## Result, April 2006 to 2015
Growth a year above cash, 24 versions:

| | At the same 20% worst drop | As is | Worst drop as is | Risk pay |
|---|---|---|---|---|
| **Best version** (average of 3, 6 and 12 months, 10 funds, equal money) | **1.8%** | 3.0% | 43% | 0.25 |
| Worst version (3 months, 3 funds, less in wild funds) | -1.0% | -7.1% | 71% | -0.16 |
| Holding SPY | 1.8% | 4.7% | 58% | 0.32 |
| Holding the Nasdaq fund | **3.5%** | 10.4% | 55% | 0.56 |

**0 of 24 versions beat holding, 0 over the bar, 0 partners.** Nothing was locked, so **2016 to 2025 was not opened**.

## Why
- **Being strongest told us little.** Picking at random from the funds that beat cash paid nearly as well for the risk: 0.07 against 0.12 in the middle case, and the strongest won in only 14 of 24 versions.
- **The cash rule was too slow for 2008.** The best version lost 33% that year (SPY 39%), then gained about as much as SPY in 2009. After that it did worse than SPY in every year from 2010 to 2015.
- In the two versions looked at closely, a third to almost half of the money was swapped each month, but costs are not the reason. At double costs it only gets slightly worse.

## What was checked
- Hiding the future changes nothing in the past, and a second calculation, written another way, gives the same results.
- 40 searches with the funds in random order also locked nothing.
- Funds that closed before November 2017 are missing. Missing losers normally flatter such a test, so the real result is probably not better.

**Grade: Drop.** Together with [round 8](2026-12-25_Search_Round8.md), this answers "a bot around strong funds": switching to the latest winners added nothing in the years we tested. Holding a broad fund was better.
