# Plan: search round 52, all three ways to improve one good fund

Written 26 December 2026, before any of these results was seen. Script: `backtests/better_fund_round52.py`. Rudolph: "50% was just an example, the point is improving on an existing good fund so i think test all 3 ways you mentioned."

**In plain words:** one good fund, the Nasdaq-100, and three ways to get more out of it: step aside when it falls, hold less in wild times, and let the Bitcoin bot trade beside it. Also in combination.

**Why again?** [Round 51](../2026-12-26_Search_Round51.md) asked for 1.25 times the fund and used a changing basket of funds. Its verdicts stand. This round asks for any real improvement, on the one fund that people simply hold.

## The ways
| Way | What it does | Settings in trading days (main first) |
|---|---|---|
| Brake | Own the fund only above its average of the past n days, else cash | 200; 100, 300 |
| Calm | Own between 0 and 1.5 times, less when the past n days were wilder than its usual three years | 20; 10, 60 |
| Both | Brake and calm together | 200; 100, 300 |
| + bot | Holding, brake, calm and both, each with the Bitcoin bot beside it at the size of round 51 (0.43% risk a trade) | fixed |

Nasdaq-100 with dividends. Judged at a close, traded at the next close, 0.05% costs a side, borrowed money 1% a year above cash.

## What counts as a real improvement (set now)
At the same 20% worst drop, above cash:
- **On 1989 to 2012:** at least 1.1 times the growth of holding; ahead of holding at double costs, a day late and with both neighbours; better than 95% of the same moves at random times.
- **On 2013 to 2025, opened once:** exactly the same lines.
- A way is **good** only if it clears both. All three ways go to the check, whatever the old years say, because Rudolph asked to see all three. That is three chances, so a pass on the check alone means nothing.
- **S&P 500:** the same ways, shown as a cross-check. Good on the Nasdaq and worse than holding on the S&P 500 means probably luck.
- **With the bot:** better than plain holding + bot by 1.1 times at the same drop and ahead in 80% of reshuffled histories. These years were seen for the bot, so a pass means the paper race and no more.

This doesn't count to the 5 to 10 teams.

## Years
**2013 to 2025 is not fully unseen:** the 200-day brake on the Nasdaq was scored to 2025 before ([3x Nasdaq](../2026-12-23_Nasdaq3x_Trend_v1.md), with a calm version of its own). Holding less in wild times without the brake was not. 2026 stays closed.

## Traps
- The Nasdaq fell 83% in 2000 to 2002. One such crash decides 1989 to 2012.
- Growth at the same drop can improve while plain growth gets worse. Both are shown.
- The Nasdaq is a winner we know. This asks if holding it can be improved, not if it will keep winning.
