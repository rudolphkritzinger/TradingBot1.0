# Plan: the one refining round for December's losers among closed-end funds

Written 26 December 2026, after the [first pass of round 31](2026-12-26_Search_Round31_plan.md) on July 2006 to 2016 and before any result of the new version. Script: `backtests/closed_round31.py --refined`.

## Why it gets a refining round
Three of the four players lost money. The January player earned in all three settings, with a gain for the risk of 0.64, 0.78 and 0.62, and in 9 of 11 calendar years. It missed the star line of 0.70 with its main setting, so nothing is locked and 2017 to 2025 is unopened. [Raw numbers](../2026-12-26_Search_Round31_practice.json).

## What changes, and the reason for each
1. **Only funds that really lost money this year.** Nobody saves tax by selling a winner. In good years few funds qualify, and then most of the money stays idle.
2. **Bought in three equal parts,** 15, 10 and 5 weekdays before New Year. The first pass liked 5 days best, which may be chance, so I don't pick it.
3. **The other three players are dropped.**

The neighbours now change how many losers we buy: the worst fifth (main), tenth and third. That is 3 versions, with costs of about 0.2% a year. The pass bar and the check stay as in the first plan. **Any miss means Drop.** No second refining round.

## Traps
- **Eleven Januaries are very few.** Even a pass on both stretches rests on 20 of them.
- I have seen the first result on these same years, so a better number is partly expected.
- "Lost money" includes dividends here. Tax looks at the price alone, so a few more funds really qualify.
