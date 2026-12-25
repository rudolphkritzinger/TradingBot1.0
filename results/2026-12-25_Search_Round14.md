# Search round 14: raw materials and currencies against each other. Costs ate it, dropped

25 December 2026. [Plan](plans/2026-12-25_Search_Round14_plan.md) · script `backtests/futures_round14.py` · numbers: [1990 to 2009](2026-12-25_Search_Round14_practice.json), [check](2026-12-25_Search_Round14_check.json) · extra looks: `research/futures_round14_details.py`

## In plain words
We owned the scarce raw materials and sold the plentiful ones, and did the same with currencies that pay high and low interest. Before costs several of these ideas earned a little. After costs almost nothing was left. The one that got through, high against low interest currencies, was far too weak and missed its check.

## The seven players, 1990 to 2009
Gain for the risk taken, main setting. A partner needed 0.70 after costs.

| Player | Without costs | With costs | Double costs |
|---|---|---|---|
| High against low interest currencies | 0.35 | **0.30** | 0.26 |
| Strong against weak materials | 0.67 | 0.17 | -0.32 |
| Scarce against plentiful materials | 0.54 | 0.16 | -0.22 |
| Tightening against loosening materials | 0.70 | -0.01 | -0.71 |
| Calm-tailed against lottery-like materials | 0.35 | -0.18 | -0.71 |
| Cheap against expensive currencies | -0.14 | -0.18 | -0.21 |
| Cheap against expensive materials | 0.04 | -0.37 | -0.77 |

Only the first one earned at double costs, so it was the only "team".

## The check on 2010 to March 2024
The currency player had cleared the "star" lines, only because holding the S&P 500 future did badly in 1990 to 2009: 1.3% a year above cash at a 20% drop, against 1.8% for the player. That was a gap in my bar, because it let a very weak player through.

| 2010 to March 2024 | Result | Needed |
|---|---|---|
| Growth a year at a 20% drop | **1.3%** | 7.3% (1.1 times holding, 6.6%) |
| The same at double costs | 0.6% | more than 6.6% |

**Missed both lines.** Beside the Bitcoin bot it would have made things worse too: 1.22 for the risk taken against 1.30 for the bot alone.

## What was checked
- Hiding the future changes nothing in the past. A second calculation of the currency player in plain loops gives the same daily results.
- **10 of 40** searches with players that earn nothing locked a team, so luck alone got through this bar 1 time in 4. _Corrected the same day: the first count, 0 of 40, was wrong, see [round 17](2026-12-25_Search_Round17.md)._
- Costs were half the spread of 2024, doubled. That is a guess for the 1990s, and it decides the result for the raw materials. But even with no costs at all, none of them went above 0.70.
- The weekly resizing trades a lot, 28 to 49 times the account a year for the main materials players. Slower trading would help, but trying that now would be tuning after seeing the answer.

## What it means
**Grade: Drop.** The count stays at four teams. The years 2010 to 2024 are used for high against low interest currencies only. For the raw materials they stay unopened.
