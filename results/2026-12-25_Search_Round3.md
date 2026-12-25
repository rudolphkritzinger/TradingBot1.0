# Search round 3: a team of five beat the Bitcoin bot

25 December 2026. [Plan](plans/2026-12-25_Search_Round3_plan.md) · script `backtests/team_round3.py` · numbers: [old prices](2026-12-25_Search_Round3_practice.json), [check](2026-12-25_Search_Round3_check.json) · extra looks: `research/team_round3_details.py`

## In plain words
We let five players share the ball instead of one. When one had a bad month, the others often didn't, so the team could play harder for the same worst fall. It beat our Bitcoin bot and it beat simply holding, on old prices and on the check years. But four of the five players were first picked while looking at those check years, so it is not proof yet.

## Result
**Passed every line, first on 2018 to 2022 and then in its one check on 2023 to 2025. Grade: Potential, not Candidate**, because the check years were not fresh for most members.

Everything below is sized to the same worst drop, 20%. Growth per year:

| | July 2018 to 2022 | 2023 to 2025 |
|---|---|---|
| **Team of five, equal risk** | **44.6%** | **94.5%** |
| Bitcoin bot alone | 32.5% | 42.1% |
| Holding Bitcoin | 7.9% | 42.2% |
| Holding the Nasdaq | 6.8% | 28.3% |
| Team with double costs (bot with double costs) | 35.8% (26.6%) | 79.6% (33.4%) |
| Team with half the funding fee | 39.1% | 88.5% |
| Beats the bot in reshuffled histories | 96% | 100% (rounded) |

**Don't expect 94.5%.** That size was chosen with hindsight. With the size fixed on 2018 to 2022 and then used on 2023 to 2025:

| 2023 to 2025 | Growth per year | Total | Worst drop |
|---|---|---|---|
| Team, size fixed beforehand | 61.6% | +322% | 13.3% |
| Bitcoin bot, size fixed beforehand | 37.9% | +162% | 18.1% |
| Simply holding Bitcoin, nothing scaled | | **+430%** | 32.0% |
| Simply holding the Nasdaq, nothing scaled | | +135% | 22.8% |

So in plain money, **holding Bitcoin made more in those three years**, with a much deeper fall. Over July 2018 to 2025, at a 20% drop, the team made +2,112%; holding Bitcoin made +1,272% with a 76.6% drop.

## The team
Bitcoin bot; Nasdaq fund above its 200-day average; US bonds in the last 3 days of the month; gold from Thursday evening to Friday evening; funding fees on Bitcoin and ETH. Each gets the same amount of risk, reset monthly from its own past year. About 121 entries a year in the check.

What each adds, seen by leaving it out (growth at a 20% drop; information only):

| Left out | 2018 to 2022 | 2023 to 2025 |
|---|---|---|
| Nobody | 44.4%* | 94.5% |
| The Bitcoin bot | 12.9% | 18.7% |
| Nasdaq | 43.7% | 81.8% |
| Bonds | 43.1% | 85.9% |
| Gold | 47.5% | 98.1% |
| Funding fees | 30.7% | 82.8% |

*44.4 instead of 44.6 because this run includes the last bond trade of December 2022.

- **The Bitcoin bot does most of the work.** If its edge is not real, the team's isn't either. The demo test is still the test of that.
- **Without the fees the team lost to the bot on the old prices** (30.7% against 32.5%). Fees can't be earned on Exness.
- Gold didn't help. It stays in, because dropping it now would be picking after the fact.

## All 10 versions on old prices
| Version | Growth a year | Bot, same dates | Beats the bot in reshuffles | Verdict |
|---|---|---|---|---|
| All five, equal risk | 44.6% | 32.5% | 96% | **Locked** |
| All five, half to the bot | 39.9% | 32.5% | 94% | Passed, not the pick |
| Bot + funding fees | 44.3% | 32.5% | 93% | Missed: too few neighbours beat the bot |
| Bot + Nasdaq + bonds + gold, equal risk | 30.9% | 32.5% | 64% | Missed |
| Same, half to the bot | 30.9% | 32.5% | 65% | Missed |
| Bot + Nasdaq | 21.6% | 32.5% | 33% | Missed |
| Fees, Bitcoin and ETH, always | 15.4% | 20.8% | 41% | Missed |
| Fees, Bitcoin and ETH, only when paid | 14.5% | 20.8% | 38% | Missed |
| Fees, Bitcoin, always | 13.5% | 20.8% | 35% | Missed |
| Fees, Bitcoin, only when paid | 12.4% | 20.8% | 32% | Missed |

**Funding fees alone: Potential.** Up to 2022 they made 12% to 15% a year with a worst drop under 2% on daily prices, with three quarters of the account in it. Too little to beat the bot alone, useful as a teammate. Since then the fee has shrunk: 7.9%, 12.5% and 5.0% of the money in it in 2023, 2024 and 2025.

## What to doubt
- **The check years were not fresh.** The bot, Nasdaq, bonds and gold rules were chosen or graded with prices up to 2025. Only the fees were new here, and how those years went is broadly public.
- **One correction after the old-price run, before the check.** The plan counted two-member teams twice, because both weightings are identical there. Removing the twins changed the lock from "bot + funding fees" to "all five". The check was opened once, for the corrected lock only.
- **The size is bold.** With the size fixed beforehand the bot risks 1.34% a trade on average and 1.78% at most; the demo runs at 0.25%. The worst day was -5.1%. At the hindsight size it would go to 3.07%, above the 2.5% limit.
- **Our brakes are not in the test:** daily and weekly caps, losing-streak pause and kill switch.
- **Fees hide a risk that daily prices don't show:** an exchange can fail, or close the short side in a fast rise. They also have no ordinary hard stop, which our rules require, so an exit rule is needed before any build.
- **It needs more than one place to trade:** Exness for the bot and gold, a crypto exchange for the fees, and a place for US bonds. Moving money between them costs time, and none of that is in the test.
- **Luck:** 64 versions over all search rounds. The reshuffles cover luck in the order of the days, not luck in the choice of members.
- At 10 to 100 times the size, the fees shrink first.

## How it was checked
A separate calculation gave the same growth in both periods. Hiding the future did not change any earlier day. 2026 was not used.

## Next
The clean exam is [2026, once](plans/2026-12-25_Team_2026_check_plan.md). It needs Rudolph's yes. A pass there is likely but not certain even for a real team: 71% of past single years would have passed that bar.
