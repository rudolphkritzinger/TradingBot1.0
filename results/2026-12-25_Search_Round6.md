# Search round 6: a coin bot as one voice of many

25 December 2026. [Plan](plans/2026-12-25_Search_Round6_plan.md) · script `backtests/team_round6.py` · numbers: [old prices](2026-12-25_Search_Round6_practice.json) · extra looks: `research/team_round6_details.py`

## In plain words
We let one coin bot back in as an ordinary member. Many teams were strong on old prices, but nearly all still got their strength from the bot. One came very close to the rules, and Rudolph let it take the exam. It failed clearly: from 2023 to 2025 it grew half as fast as the Bitcoin bot.

## Result
**0 of 14,352 teams met the rules set beforehand. The near miss then took its one check and missed.**

| 2023 to 2025, at the same 20% worst drop | Growth a year |
|---|---|
| **Near-miss team** | **20.1%** |
| The same team without its bot | 9.8% |
| First team | 83.9% |
| Bitcoin bot | 42.1% |
| Holding Bitcoin | 42.2% |

- It missed 6 of 8 lines: against the bot, against holding, at double costs (15.9%), at half the fees (16.2%), in reshuffled histories (35%, needed 90%), and without its bot. It did make money every year and leaned little (0.47).
- With the size fixed on the old prices it grew 39.9% a year with a 25.9% worst drop. The bot did 37.9% with 18.1%.
- **What went wrong:** the bond trend player lost about 8 points a year, the five funds added almost nothing, and the coin fees shrank ([numbers](2026-12-25_Search_Round6_check.json)).

On old prices, July 2018 to 2022:
- 239 teams were as strong as the first team.
- 16 of those also met the rules on costs and neighbours.
- All 16 then missed a rule on leaning or on difference. 15 kept less than half of their growth without the bot, 8 moved too closely with the Bitcoin bot, 7 with the ETH bot.

**The near miss:** Bitcoin bot + month-end bonds + bond trend + other coins' fees + coins in uptrends + fear premium + five funds in uptrends.

| | This team | Needed |
|---|---|---|
| Growth a year at a 20% drop | 55.5% (first team 44.6%, bot 32.5%) | 40.2% |
| Beats the bot in reshuffled histories | 84% | 80% |
| Moves with the Bitcoin bot | 0.58 | 0.60 or less |
| Moves with the ETH bot | 0.35 | 0.60 or less |
| Growth without its bot | 26.1% a year, so 47% is left | 50% left |

It met everything except the last line. That line and the 0.60 were Claude's reading of "dont lean too heavily", so Rudolph decided: "Yes, check it once". The line went to 45% before the check was opened.

The fastest team of all grew 95.0% a year, but did not meet the bar.

## What to doubt
- This was a second try on the same old prices, after round 5 failed.
- **The luck count did not warn us.** 40 searches with players that earn nothing locked no team at all, and still this team failed. The count only covers players with no edge at all. It can't see players whose edge has faded, such as the coin fees, or that had a lucky stretch.
- The check years are fresh for the fund players, not for the Bitcoin bot, the fees or coins in uptrends.
- The limits of round 5 apply. 2026 was not used.

## How it was checked
A separate calculation gave the same growth in both periods.

## Next
Dropped, no second look. The search carries on with players from other sources.
