# Search round 58: bonds that others must sell. The discount is too small, Drop

26 December 2026. Plan: [round 58](plans/2026-12-26_Search_Round58_plan.md) · script `backtests/forced_round58.py` · numbers: [old prices](2026-12-26_Search_Round58_practice.json)

## In plain words
Bonds that lost their good grade did pay a bit more than ordinary risky bonds. Costs ate much of it, and most of the gain came in 2016. Home loans and swappable bonds paid nothing extra. 2020 to 2025 stays unopened.

## Gain for the risk (0.81 needed over both periods together)
| Player, hedge set from 250 days | September 2012 to 2015 | 2016 to 2019 | Without costs |
|---|---|---|---|
| Bonds that lost their good grade | 0.20 | 0.67 | 0.33 and 1.07 |
| US home loans | -0.54 | -0.38 | -0.07 and 0.17 |
| Bonds that can be swapped for shares | 0.15 | -0.11 | 0.33 and 0.10 |

- The best team is the first player alone: **0.32** over both periods, and 0.13 at double costs.
- By year it won in 2012, 2013, 2016, 2017 and 2019, and lost in 2014, 2015 and 2018. 2016 did most of the work.
- **Luck:** 0 of 40 searches with coin tosses locked something.

## What we learn
Being on the other side of a forced seller pays a little, but a fund on the stock exchange passes on only a small part of it. After borrowing money and paying for the short side there is too little left.

## Traps
- The costs of 0.8% to 1.2% a year are assumptions. Without them the first player would reach 1.07 in the second period but only 0.33 in the first, so cheaper trading would not save it.
- The fund with the fallen bonds traded very little before 2015. Its risk was probably larger than the numbers show.
- Two wrong prices in 2013 were left out by a rule set before any result.
