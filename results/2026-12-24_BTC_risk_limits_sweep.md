# How far can the BTC bot's risk be pushed?

Run 2026-12-24. [Plan, written first](plans/2026-12-24_BTC_risk_limits_sweep_plan.md). Script: `backtests/btc_risk_limits_sweep.py`. Every number is in
[the results file](2026-12-24_BTC_risk_limits_sweep.json). 2026 prices not used. No new strategy settings, so the tries count does not change.

**In plain words:** we turned the bet size up until the account broke. It breaks just above 2.5% a trade. Loosening the "no trade bigger than 3x the account"
rule does rescue the growth at 3%, but not the falls: 1 run in 3 still loses half the account.

**Status:** research only. Nothing in the bot changed. A new profile, and any change to the 3x rule, needs Rudolph's OK.

## What the sweep shows
- **At 3% risk the 3x rule was the problem for growth.** It blocks 9 of 427 trades that earned +34.8R together. With a 5x limit nothing is blocked, and
  weak-edge growth goes from 5.0% to 12.2% a year.
- **It was not the problem for the falls.** With either limit about 1 weak-edge run in 3 falls by half.
- **On the weak edge, growth is nearly flat from 2.5% to 5%** with no limit at all (11.4% to 12.6%), while runs that fall by half go from 16.8% to 86.4%.
- **On the backtest edge, growth keeps rising to about 8%.** That is the trap: the setting that looks best on the backtest ruins the weak-edge account.
- **Highest setting that passes the plan's four rules: 2.5% with today's 3x limit.** 2.5% passes with every limit.

## The two candidates with their own brakes
Caps and kill switch chosen by the rules of the risk profiles plan.

| | 2.5%, 3x limit (today's rule) | 3%, 5x limit |
|---|---|---|
| Daily / weekly loss cap | 5% / 10% | 6% / 12% |
| Kill switch | 60% | 70% |
| Yearly growth, backtest edge | 46.3% | 52.9% |
| Yearly growth, unseen years | 27.8% | 30.5% |
| Yearly growth, weak edge | 12.2% | 11.8% |
| Bad-luck drop, weak edge (1 in 20) | 57.7% | 65.7% |
| Falls by half at some point, weak edge | 14.8% | 32.4% |
| Three-year runs that lose money, weak edge | 24.0% | 28.1% |
| $10,000 in the real trade order, 2018 to 2025 | $215,275, worst drop 30.8% | $298,593, worst drop 34.0% |
| Biggest trade against the account | 2.8x | 4.7x |

## Why the trade-size limit exists
A stop can't help when the price jumps straight past it. The biggest jump across a pause in our price data is 12.2%. Hitting the biggest trade, in the wrong
direction, that would cost about 34% of the account at 2.8x and about 57% at 4.7x. The simulation contains almost no such hits, so it makes looser limits look safer than they are.

## All settings
No daily cap, no weekly cap, no kill switch.

| Trade-size limit | Risk | Trades blocked | Growth, backtest | Growth, weak | Growth, weak with late stops | Bad-luck drop, weak | Falls by half, weak | Broken because |
|---|---|---|---|---|---|---|---|---|
| 3x | 1% | 0 | +19.3% | +5.9% | +5.4% | 29.2% | 0.0% | earns less than Extra Bold |
| 3x | 2% | 1 | +38.2% | +10.3% | +9.1% | 50.3% | 5.3% | **passes** |
| 3x | 2.5% | 3 | +47.5% | +12.1% | +10.4% | 58.6% | 16.0% | **passes** |
| 3x | 3% | 9 | +41.6% | +5.0% | +3.3% | 67.4% | 36.5% | earns less than Extra Bold, halves too often |
| 3x | 3.5% | 13 | +42.1% | +2.0% | -0.1% | 75.2% | 57.1% | earns less than Extra Bold, halves too often, drop of 75% or more, loses with late stops |
| 3x | 4% | 20 | +43.7% | -0.1% | -2.5% | 80.1% | 71.6% | earns less than Extra Bold, halves too often, drop of 75% or more, loses with late stops |
| 3x | 5% | 51 | +26.9% | -12.7% | -15.4% | 89.0% | 92.0% | earns less than Extra Bold, halves too often, drop of 75% or more, loses with late stops |
| 3x | 6% | 104 | +30.4% | -11.0% | -14.2% | 89.3% | 93.8% | earns less than Extra Bold, halves too often, drop of 75% or more, loses with late stops |
| 3x | 7% | 155 | +27.0% | -11.3% | -15.1% | 88.8% | 94.1% | earns less than Extra Bold, halves too often, drop of 75% or more, loses with late stops |
| 3x | 8% | 203 | +13.4% | -17.3% | -21.3% | 90.5% | 96.2% | earns less than Extra Bold, halves too often, drop of 75% or more, loses with late stops |
| 3x | 10% | 270 | +5.7% | -18.6% | -19.1% | 90.9% | 97.5% | earns less than Extra Bold, halves too often, drop of 75% or more, loses with late stops |
| 3x | 12% | 327 | -22.5% | -32.9% | -33.3% | 94.0% | 98.4% | earns less than Extra Bold, halves too often, drop of 75% or more, loses with late stops |
| 5x | 1% | 0 | +19.3% | +5.9% | +5.4% | 29.2% | 0.0% | earns less than Extra Bold |
| 5x | 2% | 0 | +37.8% | +10.0% | +8.7% | 50.6% | 5.5% | earns less than Extra Bold |
| 5x | 2.5% | 0 | +46.6% | +11.4% | +9.7% | 59.0% | 16.8% | **passes** |
| 5x | 3% | 0 | +55.0% | +12.2% | +10.3% | 66.1% | 33.1% | halves too often |
| 5x | 3.5% | 1 | +63.6% | +13.2% | +10.8% | 71.9% | 48.6% | halves too often |
| 5x | 4% | 2 | +72.1% | +13.8% | +11.1% | 76.7% | 63.3% | halves too often, drop of 75% or more |
| 5x | 5% | 9 | +61.5% | +1.5% | -1.6% | 86.0% | 87.6% | earns less than Extra Bold, halves too often, drop of 75% or more, loses with late stops |
| 5x | 6% | 13 | +58.4% | -6.2% | -9.7% | 92.0% | 97.2% | earns less than Extra Bold, halves too often, drop of 75% or more, loses with late stops |
| 5x | 7% | 24 | +45.8% | -16.7% | -20.2% | 95.5% | 99.5% | earns less than Extra Bold, halves too often, drop of 75% or more, loses with late stops |
| 5x | 8% | 45 | +28.0% | -27.1% | -30.6% | 97.6% | 99.9% | earns less than Extra Bold, halves too often, drop of 75% or more, loses with late stops |
| 5x | 10% | 104 | +24.0% | -29.8% | -34.4% | 98.2% | 100.0% | earns less than Extra Bold, halves too often, drop of 75% or more, loses with late stops |
| 5x | 12% | 169 | -5.8% | -41.7% | -46.3% | 98.7% | 100.0% | earns less than Extra Bold, halves too often, drop of 75% or more, loses with late stops |
| 8x | 1% | 0 | +19.3% | +5.9% | +5.4% | 29.2% | 0.0% | earns less than Extra Bold |
| 8x | 2% | 0 | +37.8% | +10.0% | +8.7% | 50.6% | 5.5% | earns less than Extra Bold |
| 8x | 2.5% | 0 | +46.6% | +11.4% | +9.7% | 59.0% | 16.8% | **passes** |
| 8x | 3% | 0 | +55.0% | +12.2% | +10.3% | 66.1% | 33.1% | halves too often |
| 8x | 3.5% | 0 | +63.0% | +12.6% | +10.3% | 72.2% | 49.6% | halves too often |
| 8x | 4% | 0 | +70.2% | +12.6% | +10.0% | 77.3% | 64.6% | halves too often, drop of 75% or more |
| 8x | 5% | 0 | +83.0% | +11.4% | +8.1% | 84.9% | 86.4% | halves too often, drop of 75% or more |
| 8x | 6% | 2 | +96.3% | +10.8% | +6.6% | 90.0% | 96.2% | halves too often, drop of 75% or more |
| 8x | 7% | 3 | +104.0% | +6.9% | +2.0% | 93.6% | 99.1% | earns less than Extra Bold, halves too often, drop of 75% or more |
| 8x | 8% | 9 | +73.9% | -11.7% | -16.4% | 96.6% | 99.9% | earns less than Extra Bold, halves too often, drop of 75% or more, loses with late stops |
| 8x | 10% | 15 | +45.1% | -32.4% | -36.7% | 99.1% | 100.0% | earns less than Extra Bold, halves too often, drop of 75% or more, loses with late stops |
| 8x | 12% | 33 | +9.3% | -50.8% | -55.0% | 99.8% | 100.0% | earns less than Extra Bold, halves too often, drop of 75% or more, loses with late stops |
| off | 1% | 0 | +19.3% | +5.9% | +5.4% | 29.2% | 0.0% | earns less than Extra Bold |
| off | 2% | 0 | +37.8% | +10.0% | +8.7% | 50.6% | 5.5% | earns less than Extra Bold |
| off | 2.5% | 0 | +46.6% | +11.4% | +9.7% | 59.0% | 16.8% | **passes** |
| off | 3% | 0 | +55.0% | +12.2% | +10.3% | 66.1% | 33.1% | halves too often |
| off | 3.5% | 0 | +63.0% | +12.6% | +10.3% | 72.2% | 49.6% | halves too often |
| off | 4% | 0 | +70.2% | +12.6% | +10.0% | 77.3% | 64.6% | halves too often, drop of 75% or more |
| off | 5% | 0 | +83.0% | +11.4% | +8.1% | 84.9% | 86.4% | halves too often, drop of 75% or more |
| off | 6% | 0 | +93.3% | +8.8% | +4.6% | 90.2% | 96.4% | earns less than Extra Bold, halves too often, drop of 75% or more |
| off | 7% | 0 | +100.4% | +4.8% | +0.1% | 93.8% | 99.2% | earns less than Extra Bold, halves too often, drop of 75% or more |
| off | 8% | 0 | +104.1% | -0.1% | -5.4% | 96.2% | 99.9% | earns less than Extra Bold, halves too often, drop of 75% or more, loses with late stops |
| off | 10% | 0 | +103.6% | -12.7% | -18.5% | 98.6% | 100.0% | earns less than Extra Bold, halves too often, drop of 75% or more, loses with late stops |
| off | 12% | 0 | +91.7% | -26.7% | -32.7% | 99.6% | 100.0% | earns less than Extra Bold, halves too often, drop of 75% or more, loses with late stops |

## Limits
- 48 settings were compared, so the exact winner is partly luck. The shape is the solid part.
- Which few trades are blocked decides a lot at each limit, so the 3x and 5x lines jump around.
- Late stops are an assumption: three losing trades lose three times their size.
- Not simulated: news pause, spread filter, lot rounding.
- **If this ran 10 to 100 times bigger:** late stops hurt first, and they hurt most at the biggest trade sizes.
