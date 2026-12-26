# Search round 43: be the bank for coin traders. Good interest, but not enough for the danger, dropped

26 December 2026. Plan: [round 43](plans/2026-12-26_Search_Round43_plan.md) · script `backtests/lending_round43.py` · numbers: [August 2016 to 2022](2026-12-26_Search_Round43_practice.json)

## In plain words
Lending dollars on Bitfinex paid well, about 10% a year more than US treasury bills from August 2016 to 2019. But on the second day of the test the exchange was robbed and every customer lost 36%, and three and a half years of interest did not make that good. From 2020 the interest was lower, too. Nothing met the bar, so 2023 to 2025 stays unopened.

## Results
% a year above treasury bills.

| | Aug 2016 to 2019: interest only | after the 5% danger charge | whole stretch with the real 36% loss | 2020 to 2022: interest only | after the 5% danger charge |
|---|---|---|---|---|---|
| Needed | | 3% | above 0 | | 3% |
| Short, 2 days | 10.2 | 5.2 | **-9%** | 4.9 | **-0.1** |
| Long, 30 days | 10.8 | 5.8 | **-8%** | 7.2 | **2.2** |
| Picky, above 10% | 9.1 | 6.3 | **-13%** | 2.6 | **1.5** |

"Interest only" is after the exchange's 15% share and with 10% of the money waiting. The two neighbours of Picky (7% and 15%) missed the same lines. Most of the good stretch came from one year: 2017, at about 15% after the charge.

## Notes
- **To be fair to Bitfinex:** customers who waited were [repaid in full by April 2017](https://en.wikipedia.org/wiki/Bitfinex). Nobody could know that at the time, so the plan left it out.
- **The 5% charge is a guess and decides the second stretch.** Without it, Long earned 7.2% a year above treasury bills. With a 3% charge it would have been about 4%, enough for that line but not for the 36% loss.
- Hiding the future changes nothing in the past, for all 5 versions.
- No luck count: there is no price guess that could get lucky.

## What it means
**Grade: Drop**, 5 versions. Still four teams. It's a real income for a real danger, not a free gift. The same danger sits in the teams that earn funding fees, because their money also stands on an exchange.
