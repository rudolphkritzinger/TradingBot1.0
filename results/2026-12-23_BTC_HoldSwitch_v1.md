# Hold Bitcoin in uptrends, switch in downtrends (2026-12-23)

**Verdict: FAIL, 5 of 6 checks. It clearly beats buying and holding, but the demo bot alone still gives more for the risk.** 2026 was not used.
[Plan](plans/2026-12-23_BTC_HoldSwitch_v1_plan.md), committed before the run. Script: `backtests/btc_hold_switch_v1.py`.
All 18 versions: [`2026-12-23_BTC_HoldSwitch_v1.json`](2026-12-23_BTC_HoldSwitch_v1.json).

Rudolph had been sent the plan but had not replied to it. The coordinator chat chose to run it as written.

"Return for risk" = average growth per year divided by the worst drop. Higher is better.

## The pass bar, set before the run
The picked version: **hold 20% of the account while Bitcoin is above its 100-day average. Below it, let the demo bot trade sells only.**

| Check | Needed | Got | |
|---|---|---|---|
| 1. Better than just holding | Half the drop, 1.5x the return for risk | Drop 9.5% against 22.7%; 1.19 against 0.43 | ok |
| 2. Better than the demo bot alone | At least 1.71 (10% above the bot's 1.55) | 1.19 | **miss** |
| 3. The downtrend bot beats sitting in cash | Above 1.01 | 1.19 | ok |
| 4. Not luck | Beats 95% of 500 random calendars | 98.2% | ok |
| 5. Years it wasn't picked on, 2021-2025 | 3 of 5 up, above holding's 0.33 | 3 of 5 up, 0.43 | ok, just |
| 6. ETH, unchanged | Above holding ETH's 0.32 | 0.53 | ok |

## Main case: no overnight fee (22 March 2018 to 31 December 2025)
| | Total | A year | Worst drop | Return for risk |
|---|---|---|---|---|
| Always hold 20% | +106.1% | 9.7% | 22.7% | 0.43 |
| Hold in uptrends, cash in downtrends | +116.0% | 10.4% | 10.3% | 1.01 |
| **Hold in uptrends, bot's sells in downtrends (picked)** | +129.0% | 11.2% | 9.5% | 1.19 |
| Hold in uptrends, whole bot in downtrends | +142.0% | 12.0% | 10.1% | 1.19 |
| Demo bot alone, 0.25% risk | +46.3% | 5.0% | 3.2% | **1.55** |

The mix earned more in total because it took about three times the risk. With its risk raised three times, the demo bot alone had about the same worst drop (9.4%)
and grew faster (15.0% a year against 11.2%). That is only a way to compare them, **not advice to raise the bot's risk**: the step 7 test showed the kill switch fires far
more often at higher risk ([step 7](2026-12-20_BTC_TrendH4_step7.md)).

**With the overnight fee** the picture is the same: the pick 1.04, holding 0.33, the bot 1.47. Checks 1 and 2 give the same answers.

## Five times bigger, to compare with "just buy Bitcoin"
| $100 becomes | At the end of 2025 | Worst drop |
|---|---|---|
| Buy and hold | $986 | 77% |
| Hold in uptrends, cash in downtrends | $2,115 | 39% |
| Hold in uptrends, bot's sells in downtrends | $2,744 | 39% |
| Demo bot alone at 1.25% risk | $558 | 15% |

A 39% drop is over three times the 12% kill switch, so this size can't run under the project rules.

## What we learned
1. **The idea works as protection.** Selling below the 100-day average cut the worst drop by more than half. That is most of the gain.
2. **The bot helps a little in downtrends.** Its sells added 24.1R over 141 trades. It is a bonus, not the thing that prevents losses.
3. **It is fussy.** With the 200-day average the return for risk fell to between 0.47 and 0.61. A solid idea should not halve when the average changes.
4. **It is wrong most of the time.** 42 of 53 holds lost money, and 29 lasted a week or less. The three best holds made 79% of all the winning price moves.
5. **The unseen years are weak.** Picked blind, 2021-2025 gave 0.43. The demo bot gave 1.15 in the same years.
6. **It clashes with the 1% daily loss cap.** The picked version lost 1% or more on 76 days, even at 20%.

## What happens next
- By the plan: no second round of averages or sizes on these prices, and 2026 stays unused for this idea.
- The demo bot stays as it is.

## Limits
- Eight years hold only two or three big Bitcoin cycles, and one hold (September 2020 to April 2021, +357%) was much bigger than any other.
- The demo bot's settings were chosen on these same prices, which flatters it. But the blind re-pick in step 7 chose the same settings every year.
- Accounts are valued every 4 hours, so drops inside a 4-hour bar are not seen. The 20% hard stop never fired in the picked version.
- Holding real Bitcoin on an exchange was not costed; these are Exness prices and spreads. Before 2021 the spread is assumed (0.10%).
- Versions are judged as whole accounts, so they are counted apart from the 412 tries: 18 here, like the stock picker's 3.
- Checked: the engine reproduces all 427 demo-bot backtest trades (total within 0.3R), and cutting the prices off in mid-2022 leaves all earlier results of all 18 versions unchanged, so none looks ahead.
- At 10 to 100 times the size, selling the whole hold at one moment would slip first.
