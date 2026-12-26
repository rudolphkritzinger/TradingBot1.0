# Search round 59: insurance for a stock fund. It works as a floor, but costs more than it saves, Drop

26 December 2026. Plan: [round 59](plans/2026-12-26_Search_Round59_plan.md) · script `backtests/floor_round59.py` · numbers: [old prices](2026-12-26_Search_Round59_practice.json)

## In plain words
Insurance did make the falls smaller. But its yearly bill was so high that simply putting less money in the fund gave a better result for the same worst drop. 2020 to 2025 stays unopened.

## At the same 20% worst drop, February 2010 to 2019
| | Growth a year above cash |
|---|---|
| **The fund alone (S&P 500)** | **14.3%** |
| Insurance partly paid by giving away the biggest gains, and the cheaper kind, half each | 13.7% |
| Insurance partly paid by giving away the biggest gains | 13.2% |
| Needed (1.1 times the fund) | 15.8% |

None of the 7 teams beat the fund. **Luck:** 0 of 40 searches locked something.

## Plain results, main settings
Growth a year above cash, with the worst drop in brackets.

| | February 2010 to 2014 | 2015 to 2019 | Bill a year |
|---|---|---|---|
| Fund alone | 16.9% (19%) | 10.8% (19%) | none |
| Full insurance | 11.6% (15%) | 6.8% (13%) | 5.2%, then 4.2% |
| Partly paid by giving away the biggest gains | 11.2% (13%) | 5.7% (12%) | 5.8%, then 5.3% |
| Cheaper, stops paying in a deep fall | 12.1% (14%) | 8.0% (13%) | 4.7%, then 3.0% |

The bill is the average gain lost, so it includes gains given away.

## What we learn
- Trading costs are not the reason. Without them the scores hardly change. The insurance itself is dear, as round 9 already suggested from the seller's side, although selling it didn't beat holding either.
- A held fund can have a hard floor, but it costs about 4 to 5 points of growth a year. The cheaper way to a smaller fall is to hold less of the fund, which still leaves no hard stop.
- So the open question on a held fund stays with Rudolph: pay for a real floor, or accept a smaller share without one.

## Traps
- These years had no crash like 2008 or March 2020. Full insurance would look better in one. March 2020 is inside the unopened years.
- Tested on the S&P 500, not on the Nasdaq fund.
