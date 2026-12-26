# Search round 40: news about the economy. A little better than holding shares, far from the bar, dropped

26 December 2026. Plan: [round 40](plans/2026-12-26_Search_Round40_plan.md) · script `backtests/economy_round40.py` · numbers: [search](2026-12-26_Search_Round40_practice.json) · extra looks: `research/economy_round40_details.py`

## In plain words
We held US shares and only left when the price was below its long average and the news about jobs, building or lending was bad too. That helped: all 12 versions paid better for their risk than simply holding, and most also did better than the plain price rule. But it only helped a little. The best version scored 0.49 for its risk, where 0.70 was needed. Nothing was locked, so 2005 to August 2025 stays unopened.

## The search, 1968 to 2004
Growth is above the interest on cash.

| Player | Gain for the risk | Neighbours | Growth a year at a 20% worst drop | Worst drop, all money in |
|---|---|---|---|---|
| Building permits | **0.47** | 0.45; 0.48 | 1.9% | 54% |
| Claims for unemployment money | 0.44 | 0.43; 0.49 | 2.5% | 41% |
| Jobs | 0.43 | 0.42; 0.41 | 2.3% | 42% |
| Lending | 0.42 | 0.46; 0.47 | 1.9% | 47% |
| *Plain price rule* | *0.37* | | *2.2%* | *33%* |
| *Holding US shares* | *0.35* | | *1.4%* | *56%* |

Of 15 teams, the best had 0.49. None met the bar.

## What it shows
- **The alarms do pick bad times.** While we were out, shares did 0.8% to 11.2% a year worse than cash.
- **They don't replace the price rule.** At the same 20% worst drop, the four main settings grew 1.9% to 2.5% a year, about the same as its 2.2%. The falls that start before the news turns bad still hurt.
- **Shares alone can't get there.** From 1968 to 2004 they paid so little for their risk that leaving at the right moments doesn't lift them to the bar.

## What was checked
- Hiding the future changes nothing in the past, for all 12 versions. Unemployment figures are the ones first published.
- One day later makes no difference (0.43 becomes 0.44 for jobs).
- 0 of 40 searches with players that earn nothing locked a team.

## What it means
**Grade: Drop** as a bot or a team player, 12 versions. Still four teams.

It isn't useless knowledge. Someone who holds shares for the long run and wants fewer false alarms than the plain price rule could look at it. That would need its own check on 2005 to 2025, which is still possible.
