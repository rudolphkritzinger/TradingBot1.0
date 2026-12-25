# Search round 2: one idea qualified, then missed its check

Plan, written before the run: [plan](plans/2026-12-25_Search_Round2_plan.md). Scripts: [search_round2.py](../backtests/search_round2.py), [search_data2.py](../backtests/search_data2.py),
[replay](../research/search_round2_replay.py). Numbers: [old prices](2026-12-25_Search_Round2_practice.json), [the one check](2026-12-25_Search_Round2_check.json), [costs](2026-12-25_Search_Round2_costs.json).

**In plain words:** four new ideas auditioned in 16 versions. One got through: small coins that follow Bitcoin with a delay. On the kept-aside years 2023 to 2025 it made almost nothing, so it
isn't good enough for a bot. Another idea, about currencies that lag behind raw materials, looked decent but trades too rarely for our bar.

R = the amount risked on one trade. Profit factor (PF) = money won divided by money lost; above 1 is a profit.

## Step 1: old prices, after costs
The best version of each idea by the plan's rule or, where none qualified, by profit factor among versions with 30+ trades:

| Idea | Version | Trades | A year | PF | PF at double costs | PF, later half | Beats random | Total | What it missed |
|---|---|---|---|---|---|---|---|---|---|
| H. Buy indices after fear jumps | top 10%, hold 1 day | 940 | 52 | 1.12 | 1.05 | 0.98 | 97% | +17R | The later half of the years |
| **I. Coins follow Bitcoin late** | **24 hours, hold 12 hours** | **724** | **145** | **1.19** | **1.10** | **1.29** | **100%** | **+13R** | **Nothing: locked** |
| J. Against the crowded side in coins | extreme 5%, hold 7 days | 217 | 87 | 0.92 | 0.90 | 0.60 | 13% | -6R | Almost everything |
| K. Commodity currencies follow raw materials late | 1.5 times normal, hold 2 days | 578 | 32 | 1.21 | 1.15 | 1.28 | 97% | +20R | 50 trades a year |

2 of 16 versions passed all six lines, both of idea I. They tied on the plan's score (the middle PF of a version and its neighbours, 1.19), and the committed script took the first. The other one, holding 48 hours,
had the higher PF of its own (1.38). It was not checked, and picking it now would be choosing afterwards.

## Step 2: the one check on 2023 to 2025
| Line | Needed | Got | |
|---|---|---|---|
| Profit factor | 1.2 | 1.02 | missed |
| Trades | 150 | 542 | met |
| Worst drop | 15R or less | 9.4R | met |
| Beats random | 95% | 91% | missed |
| Every year profitable | 3 of 3 | 1 of 3: +4.4R, -2.7R, -0.5R | missed |

Total +1.2R in three years, and a loss at double costs (PF 0.89). By the plan's rule that is a **Potential**, not a Candidate: just above 1.0, and better than 80% of random.
**I would not refine it.** The average move after a signal shrank from 0.36% to 0.06%, while a trade costs about 0.15%. The coins do still follow, but too little to pay for the trade.

## Grades
- **Potential:** H (faded: its later half loses), I (above) and K.
- **Drop:** J. The crowd was more often right than wrong.

_Update, same day: K had its one refining round and is now a **Drop** ([result](2026-12-25_Raw_Materials_v2.md))._

**K is the best lead left.** Three of its four versions failed on trade count, and one of those also failed to beat enough random runs. Its 2023 to 2025 prices have **not** been opened.
Caution: published evidence for it is weak, and it is one good result among 11 ideas.

## How much of this is luck?
Over both rounds, 42 versions, luck alone would lock 1.19 ideas, and at least one with a chance of about 74%. We locked exactly one, and it missed. That is what a search without a real edge looks like.

## Checks on the script
- All 724 practice trades of the locked version, worked out again with separate code: 0 differences.
- Hiding the future from the script changes no earlier signal. That test found a small mistake shared with round 1 (a market's very first bar could read its last price). It was fixed before this run,
  and round 1 was run again: still nothing locked ([round 1](2026-12-25_Search_Round1.md)).

## What I would change about the approach
1. **Stop wide searches on old prices for now.** Two rounds, 11 ideas and one check, and none is good enough. Public ideas on much-traded markets are mostly gone, or smaller than the costs.
2. **Drop the line "50 trades a year per idea" and count the trades of the team.** It pushes us towards fast ideas, and those are the ones costs eat. Three slow edges at 35 trades a year also make about 100 a year together.
   The price: a slow idea needs about three years on its own to reach a verdict in the shadow race.
3. **Give K its one round of refining:** the same rule on more commodity currencies, so that it trades more often, then its single check on 2023 to 2025.

Points 2 and 3 change a rule after seeing results, so they need Rudolph's yes and a new plan.

## Limits
- Costs are assumptions, not Exness quotes. Small coins may cost more than 0.15%.
- J has only two and a half practice years. The coins that disappeared are missing.
- At 10 to 100 times the size, I would break first: the small coins are thin.

Tries: 16 new, 564 in total. 2026 not used. Nothing changes for the demo bot, bot code or risk limits.
