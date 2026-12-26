# Scorecard of the search itself

Started 26 December 2026 on Rudolph's request: score the way we look for teams, change it when it keeps finding nothing, and let the score show if the change helped.

**In plain words:** imagine looking for coins on a beach with a metal detector. Finding nothing can mean there are no coins, or that the detector is bad, or that we search the wrong beach. This page tells the three apart.

## The four scores
| Score | Question | How it's measured | Start, rounds 1 to 46 |
|---|---|---|---|
| **1. What's left** | Does a good old score survive on years it never saw? | Score on the check divided by score on old prices, middle round | **39%** (likely 23% to 55%); rounds 16 to 46 only: **29%** |
| **2. How close** | How near do locked teams come to the bar? | Share of the bar reached on the check, middle round, at most 100% | **56%**; rounds 16 to 46: **45%** |
| **3. How many places** | Do we search new beaches, or the same one? | Different sources of return tried | **35** in 46 rounds |
| **4. The detector** | Would we notice a real edge, and are we fooled when there is none? | Whole rounds on made-up prices with a hidden edge, or with none | see below |

Also counted: 32 teams took a first check on unseen years, and 5 passed. All five come from rounds 3, 4 and 12. Since round 16 it's 0 of 13. Numbers: [scorecard](../results/2026-12-26_Search_Scorecard.json), script `backtests/search_score.py`.

## The detector on made-up prices
`backtests/search_trial.py`, numbers in [this file](../results/2026-12-26_Search_Trial.json). Each trial is a full round by today's lines for a helper: five ideas, teams, two old stretches, one check. "Gain for the risk" is a year's average profit divided by its usual swing. Our Bitcoin bot had about 1.2 in 2023 to 2025.

| Hidden in the prices | Short history: 5 years, then 3 (coins) | 10 years, then 7 | 20 years, then 14 |
|---|---|---|---|
| Nothing hidden (how often we're fooled) | 1% | 0% | 0% |
| Small edge, 0.5 | 5% | 3% | 0% |
| Edge just under our bot, 1.0 | 29% | 39% | 44% |
| Strong edge, 1.5 | 71% | 87% | 96% |
| Edge of 1.0 that fades to 0.4 in the check | 16% | 10% | 8% |

## What the start says
1. **We are rarely fooled.** The strict lines do their job.
2. **We overlook a lot.** A real, lasting edge about as good as our bot is still missed more often than not on short coin history.
3. **Edges fade.** Most locked teams still made money on the check (28 of 32), but kept only a third to a half of their score. That is the biggest loss, and a looser bar would not repair it.

## Rules for changing the search
- **The bar never moves.** The one check on unseen years, the 2026 rule and the paper race stay as they are. A change may only touch where we look and how we choose on old prices.
- **One change at a time,** written here with its reason before it is used.
- **Every change goes through the made-up prices first.** It must find at least 5 points more real edges (1,000 trials, so about 3 points either way is chance) and be fooled in no more than 2% of the trials.
- **Review after every 8 rounds,** first after round 54, or sooner if three locked teams in a row miss. The real scores 1 and 2 are then set beside the start.
- **When is a change of the real score too small to mean anything?** As long as the new score lies inside the likely range above. Eight rounds give only about three checks, so scores 1 and 2 will move slowly. That's why the made-up prices come first.
- **If two changes in a row don't help,** the honest answer may be that free price data holds few lasting edges. Then I say so, and we look at other data or other costs instead.

## Traps
- The score is fair only if it uses unseen years. A better score on old prices counts for nothing here.
- Rounds 3 and 4 passed partly because some members were chosen with 2023 to 2025 already in view, so the start is a little too friendly.
- Tuning the search to the made-up prices can fool us too: real edges fade, jump and hide in other ways.

## Log of changes
| Date | Change | Made-up prices | Real scores since |
|---|---|---|---|
| 26 December 2026 | Start | see above | see above |
