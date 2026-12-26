# Search round 49: shares and bonds that warn each other. One team locked, and it missed its check, dropped

26 December 2026. Plan: [round 49](plans/2026-12-26_Search_Round49_plan.md) · scripts `backtests/cross_round49.py`, `research/cross_round49_details.py` · numbers: [1990 to 2014](2026-12-26_Search_Round49_practice.json), [the check](2026-12-26_Search_Round49_check.json)

## In plain words
Trading shares by what bonds and oil did, and bonds by what shares did, earned a fair amount for 25 years. On 2015 to March 2024 it earned nothing. The crash of 2020 did most of the damage: shares and bonds had both been rising, so it owned shares when they fell, and then it stood on the wrong side of the recovery.

## The locked team: all three players
| | 1990 to June 2002 | July 2002 to 2014 | Together (needed) | **Check: 2015 to March 2024 (needed)** |
|---|---|---|---|---|
| Gain for the risk | 0.84 | 0.64 | 0.72 (0.70) | **0.01 (0.70)** |
| At double costs | 0.71 | 0.55 | 0.61 (0.50) | **-0.05 (0.50)** |
| Moves with the S&P 500 | 0.03 | 0.11 | 0.08 | 0.11 (0.30 or less) |
| Beats random dates | | | 99% (95%) | **62% (90%)** |

It moved with the Bitcoin bot at -0.12, but made the bot worse: 0.90 for the risk together against 1.31 alone.

## The players one by one, gain for the risk
| | 1990 to June 2002 | July 2002 to 2014 | Check |
|---|---|---|---|
| Shares, by shares and bonds | 0.60 | 0.69 | -0.18 |
| Bonds, by bonds and shares | 0.29 | 0.32 | 0.45 |
| Shares, by oil | 0.58 | 0.04 | -0.25 |

Bonds held up, mostly because of 2022 when interest jumped. 0.45 is too little on its own, and picking it now would be choosing after seeing the answer.

## What was checked
- A plain recalculation of the main player on the check years, before costs, gives the same result day by day.
- Hiding the future changes nothing, for all 9 versions.
- **Luck: 0 of 40** searches with random dates locked anything. So the old gain was probably real, and faded.

## What it means
**Grade: Drop**, 9 versions, 1 locked, 0 passed. Still four teams. 2015 to March 2024 is now used for signals between shares, bonds and oil. The idea was published by researchers who used most of the old years, and it faded like the other published futures ideas (rounds 24, 28, 39).
