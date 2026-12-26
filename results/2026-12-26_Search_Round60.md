# Search round 60: when companies may buy their own shares. No effect, Drop

26 December 2026. Plan: [round 60](plans/2026-12-26_Search_Round60_plan.md) · script `backtests/buyback_round60.py` · numbers: [old prices](2026-12-26_Search_Round60_practice.json)

## In plain words
We thought shares would do better in the weeks when companies may buy their own. They didn't. 2015 to 2025 stays unopened.

## Gain for the risk (0.70 needed over both periods together)
| Player, main setting | 1995 to 2004 | 2005 to 2014 |
|---|---|---|
| In while most companies may buy | 0.07 | -0.18 |
| In only when buying starts again | 0.08 | -0.63 |
| Against the market while most may not buy | 0.18 | -0.05 |

- The best team scored **0.06** over both periods.
- Costs are not the reason: without them the scores are nearly the same.
- **Luck:** 0 of 40 searches with moved weeks locked something.

## What we learn
A rule that everybody can read in a calendar is already in the price. This is the fourth calendar idea in the search to fail (rounds 24, 30, 39 and now 60). Leave them alone.

## Traps
- The weeks are my rough average for all companies. Real pauses differ per company, and I have no list of them.
