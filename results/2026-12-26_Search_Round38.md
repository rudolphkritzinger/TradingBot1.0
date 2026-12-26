# Search round 38: US companies that are suddenly busy. A small effect, eaten several times over by costs, dropped

26 December 2026. Plan: [round 38](plans/2026-12-26_Search_Round38_plan.md) · scripts `backtests/busy_round38.py`, `backtests/busy_data.py` · numbers: [search](2026-12-26_Search_Round38_practice.json) · extra looks: `research/busy_round38_details.py`

## In plain words
Some mornings a company is suddenly far busier than usual. We joined its first move, or the day's last half hour, or bet against jumps that few people traded on. All 12 versions lost, every single year. The moves do go on a little: the best version earned 0.067% a trade before costs. But a trade costs about 0.2%, three times as much. Nothing was locked, and 2021 to 2025 was never downloaded.

## The search, February 2016 to 2020
Main settings. Gain for the risk taken; 1.0 was needed.

| Player | Before costs, per trade | Costs, per trade | Gain for the risk | One minute late | Neighbours |
|---|---|---|---|---|---|
| Quiet: bet against jumps few traded on | 0.036% | 0.165% | -3.44 | -3.60 | -3.17; -3.03 |
| Roomy: 20 busiest, wide stop | 0.046% | 0.217% | -3.36 | -4.58 | -4.93; -2.24 |
| Busy: 20 busiest, tight stop | -0.094% | 0.217% | -15.44 | -8.32 | -25.37; -8.08 |
| Late: 20 busiest, last half hour | 0.019% | 0.207% | -17.06 | -17.38 | -22.91; -12.71 |

## Why the published study looks so good
[The study](https://ideas.repec.org/p/chf/rpseri/rp2498.html) reports a gain for the risk of 2.81. I get close to that kind of number only by being kind twice: no costs at all, and no loss when the minute of entry also touched the stop. Then the tight stop scores 3.77.

| Tight stop, main setting | No costs | Normal costs |
|---|---|---|
| Kind reading of the entry minute | 3.77 | -3.36 |
| Harsh reading | -4.96 | -15.44 |

So the verdict doesn't hang on how that minute is read: with normal costs both readings lose, for all 12 versions. That's why I didn't look up single trades, as the plan allowed.

## What was checked
- Hiding the future changes nothing in the past, for all 12 versions.
- 0 of 40 searches with players that earn nothing locked a team.
- **The costs were measured, not guessed:** 600 random busy moments. At half of these costs all 12 versions still lose; the best has -0.35.
- Before any result, I halved my first estimate of the costs, because it charged the gap between prices twice. That didn't rescue anything.

## What it means
**Grade: Drop**, 12 versions. Still four teams.

Very fast firms with standing orders may earn this. We can't: each trade gives away more than it can win. Together with rounds 11, 18, 20, 35 and 36 this says that quick trades in and out aren't for us, unless one trade earns well over 0.2%.

## Dropped before testing: living off the swap-free account
Exness charges Rudolph no overnight fee. An idea that holds for weeks would profit from that. But [Exness can withdraw the status](https://get.exness.help/hc/en-us/articles/4402341895570-Swap-free-status) when an account regularly holds large positions overnight and doesn't trade mostly during the day. So it was not tested and not counted.

**This also matters for the Bitcoin bot,** which holds overnight. If the status goes, all accounts pay. The bot's approved backtest [included the fee](2026-12-15_Niche_v1.md), so its edge doesn't depend on it.
