# Search round 1: no idea was good enough to lock

Plan, written before the run: [plan](plans/2026-12-25_Search_Round1_plan.md). Scripts: [search_round1.py](../backtests/search_round1.py), [search_data.py](../backtests/search_data.py),
[cross-check](../research/search_round1_cross_check.py). Numbers: [practice results](2026-12-25_Search_Round1_practice.json), [cross-check results](2026-12-25_Search_Round1_cross_check.json).

**In plain words:** seven ideas auditioned on old prices, in 26 versions. None got through, so nobody goes to the second round. The good news is that we didn't spend any
unseen prices: 2023 to 2025 stays closed for these ideas, and 2026 was never downloaded. We also learned why they failed, and that helps to choose the next ones.

R = the amount risked on one trade. Profit factor (PF) = money won divided by money lost; above 1 is a profit.

## Result, 2005 to 2022 (coins from 2018, stocks from 2016), after costs
The best version of each idea by profit factor:

| Idea | Best version | Trades | PF | PF at double costs | PF, later half | Beats random | Total | Grade |
|---|---|---|---|---|---|---|---|---|
| A. Index closes near its low, buy | lowest 10%, out at the first close in the top half | 2,484 | 1.07 | 1.00 | 0.95 | 99% | +30.6R | **Potential** |
| B. Currencies in their own hours | own hours | 4,656 | 0.96 | 0.83 | 0.95 | 87% | -19.2R | Drop |
| C. Dollar around the London rate | after | 4,649 | 0.89 | 0.71 | 0.81 | 91% | -40.2R | Drop |
| D. Linked currencies snap back | 1.5 ATR away, out after 5 days | 1,290 | 0.92 | 0.85 | 0.95 | 57% | -30.2R | Drop |
| E. Raw materials give back a huge day | 2.5 ATR day, hold 3 days | 87 | 0.71 | 0.61 | 0.67 | 17% | -10.6R | Drop |
| F. Coins bounce after a crash | 4-hour crash, hold 12 hours | 1,086 | 0.66 | 0.58 | 0.67 | 0% | -74.8R | Drop |
| G. Stocks bounce after a sharp fall | 2 times normal, hold 3 days | 969 | 0.77 | 0.72 | 0.83 | 0% | -76.7R | Drop |

ATR = the average daily range. To be locked, a version needed all six lines of the plan's bar. **0 of 26 did.** All 26 failed "the later half makes money", and 25 also failed "at least 1 at double costs".

**Idea A is graded Potential, but I would not refine it.** It meets the four lines of the first-look grade (profitable, beats 80% of random, half of its neighbours profitable, 30+ trades).
But the profit is old: +42.8R from 2005 to 2013 and -12.2R from 2014 to 2022.

## Why they failed
1. **Costs ate three real-looking patterns.** Without any costs, A makes PF 1.14, B 1.16 and C 1.11. B is the clearest: currencies do tend to fall in their own working hours,
   in both halves of the years. The move is just smaller than the spread.
2. **The hard stop sells the bounce.** This was the odd one, so I checked it for a mistake. Coins do rise after a crash: 1.10% on average in the 48 hours after a 24-hour crash, against 0.29% normally.
   Yet the strategy loses. A crash usually goes on for a while after the signal, so the stop is hit in 30% of those trades, near the bottom, and the next purchase catches the next falling coin.
   On the same signals, before costs, the average trade is **+0.89% without a stop and -2.15% with it**.
   We won't trade without a stop: that is how the old grid bot blew up. So "buy the crash" doesn't fit our rules.
3. **Three ideas were simply wrong.** Big US stocks kept falling after a sharp fall. Raw materials carried on after a huge day. Linked currencies did no better than on random dates.

## Is it a script error?
- 461 trades of F and G, worked out again by a second, simpler method: 0 differences.
- The average move after each signal, without stops and limits, was worked out separately ([cross-check](2026-12-25_Search_Round1_cross_check.json)). It explains the F result (above) and agrees with G.
- The made-up price tests pass, and no practice file contains a price from 2023 or later.

## What luck alone would give
The same bar on randomly moved signals would have locked 0.52 ideas in a round like this. We locked none, so there is nothing here that could be a lucky winner.

## Corrected later the same day
A market's very first bar could read the last price in the file. It is fixed, and the round was run again. Only idea A changed, by about 1R, and nothing is locked. The numbers above are the new ones.

## Limits
- Costs are assumptions, not Exness quotes. For A it matters: with half the assumed costs it makes PF 1.11, still with the profit in the older years.
- Coins were charged double the usual cost, but F and G lose even without costs.
- The comparison without a stop explains the result. It is not a new strategy, it was not picked, and it isn't counted as a try.
- At most 2 trades were open at once, as in our risk rules. That makes F depend on which coin is bought first in a crash.
- At 10 to 100 times the size, costs would get worse first, and costs already decide this round.

## What it means for the next round
Look for **bigger moves per trade**, so that costs matter less, and for ideas that **survive a hard stop**: going with a move, not catching a fall. Fewer trades is the price:
a verdict in the shadow race needs 100 trades.

Tries: 26 new, 548 in total. 2023 to 2025 not opened. 2026 not downloaded. Nothing changes for the demo bot, bot code or risk limits.
