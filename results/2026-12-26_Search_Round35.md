# Search round 35: mispriced odds on a prediction market. The odds were fair, so we only paid costs, dropped

26 December 2026. Plan: [round 35](plans/2026-12-26_Search_Round35_plan.md) · scripts `backtests/odds_round35.py`, `backtests/odds_data.py` · numbers: [search](2026-12-26_Search_Round35_practice.json)

## In plain words
On Kalshi a contract pays $1 if something happens. We hoped people pay too much for long shots, as on a race track, and took the other side with thousands of small bets. But the prices were about right. What cost 92 cents happened about 91 times in 100. After fees every version lost, in every year. So nothing was locked, and 2024 and 2025 stay unopened.

## The search, July 2021 to 2023
| Player | Bets | Won | Price paid | Gain for the risk | Neighbours |
|---|---|---|---|---|---|
| Follow yesterday's move | 1,183 | 59.7% | 60.5 cents | -0.99 | -2.33 to -0.76 |
| Against the middle | 3,347 | 57.7% | 57.6 cents | -1.11 | -2.05 to -0.75 |
| On what is likely | 497 | 89.9% | 91.6 cents | -1.21 | -1.69 to -0.69 |
| Against long shots | 3,832 | 90.6% | 92.7 cents | -2.80 | -3.17 to -0.69 |
| *Against everything* | 10,821 | | | *-1.76* | |

The price paid includes 1 cent for a worse price than the last buyer got. The exchange's fee comes on top. To earn, a player had to win clearly more often than the price says. None did.

## What was checked
- Hiding the future changed 0 of 10,449 decisions.
- Every bet used a price that someone really paid after the decision.
- The luck count wasn't run, because no version earned anything.
- The fee is from memory (7% of price times one minus price). Even without it, no player would have earned much at its main setting: at best 0.1 cent a bet.

## What it means
**Grade: Drop**, 20 versions. Still four teams.

**One thing I noticed:** whoever hurried to bet against long shots paid about 1 cent more than it was worth, before our own 1 cent. That cent went to whoever waited with a standing order. So the money here may be in being the shop, not the customer. That is a different idea, and round 36 can test it on the same years.
