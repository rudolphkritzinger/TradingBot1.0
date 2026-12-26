# Search round 62: selling insurance just before big news. Good years and bad years cancel out, Drop

26 December 2026. Plan: [round 62](plans/2026-12-26_Search_Round62_plan.md) · script `backtests/news_insurance_round62.py` · numbers: [old prices](2026-12-26_Search_Round62_practice.json)

## In plain words
Selling insurance the evening before news paid in some years and lost in others. Interest rate days lost up to 2014 and earned after. Jobs report days did the opposite. That looks like chance, not like buyers who always overpay. 2020 to 2025 stays unopened.

## Gain for the risk, main setting (0.70 needed over both periods together)
| | February 2010 to 2014 | 2015 to 2019 | Both together |
|---|---|---|---|
| Interest rate decisions | -1.13 (32 trades) | 0.85 (39 trades) | 0.18 |
| Monthly jobs report | 0.25 (48 trades) | -0.65 (57 trades) | -0.24 |
| Both | | | -0.05 |

- **Costs are only part of it.** Without any costs, interest rate days scored -0.45 and 1.09, and jobs days 0.53 and -0.42.
- Nearly all the profit of the interest rate days came in 2017 and 2018.
- **Luck:** 0 of 40 searches locked something.

## What we learn
- The good second half of the interest rate days is tempting. It is one of four numbers and the other three disagree, so it isn't followed up.
- Insurance on the S&P 500 has now failed when sold all the time (round 9), bought for a fund (round 59) and sold around news (this round). Leave it alone.

## Traps
- Jobs days follow my own first-Friday rule, so a few dates are wrong.
- About 15 to 18 trades a year for both kinds together is little: one or two bad days decide a year.
