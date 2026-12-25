# Search round 12: bet against newly listed coins. A partner for the bot passed, with a warning

25 December 2026. [Plan](plans/2026-12-25_Search_Round12_plan.md) · script `backtests/coin_round12.py`, data `backtests/perp_data.py` · numbers: [April 2020 to 2022](2026-12-25_Search_Round12_practice.json), [check](2026-12-25_Search_Round12_check.json) · extra looks: `research/coin_round12_details.py`, `research/coin_round12_with_bot.py`

## In plain words
For the first time, something that does not lean on the Bitcoin bot passed its check. It bets against newly listed coins and against coins with a high funding fee, and owns Bitcoin, ETH and older coins for the same amount. It moves with neither Bitcoin nor the bot. But it is a helper, not a star: it grew far more slowly than the bot, and it lost heavily in the second half of 2025.

## The team
**New coins against Bitcoin and ETH + new coins against older coins + low-fee against high-fee coins**, equal risk. Locked on April 2020 to 2022 as a partner (group 2). It cleared the partner lines there, and none of the 7 teams was locked in group 1: 4 cleared its first lines, but not the line on reshuffled histories.

| Partner lines | April 2020 to 2022 (needed) | 2023 to 2025 (needed) |
|---|---|---|
| Gain for the risk taken | 1.12 (1.0) | **0.98** (0.7) |
| The same at double costs | 0.84 (0.7) | **0.65** (0.5) |
| Moves with Bitcoin | 0.02 (0.30) | **0.02** (0.30) |
| Moves with the Bitcoin bot | | **0.02** (0.30) |
| Half bot, half partner, against 1.21 for the bot alone | | **1.54** |
| Years with a profit | | **2 of 3** (2) |

All five lines passed. **It does not count towards the 5 to 10 teams**: at a 20% worst drop it grew 10.2% a year in 2023 to 2025, against 42.7% for the bot and 37.3% for holding Bitcoin.

## The warning
| Quarter | 2023 | 2024 | 2025 |
|---|---|---|---|
| 1 | -0.2% | +13.9% | +0.2% |
| 2 | +24.0% | +8.2% | +25.6% |
| 3 | +0.2% | +8.9% | **-20.9%** |
| 4 | +8.4% | +24.8% | **-19.4%** |

$1 on each side per $1 in the account.

- **The last two quarters are the worst of all twelve.** The edge may be fading, for example because many people now make the same bet. Or it is a bad stretch. These prices can't tell.
- **Whether it helps the bot depends on the yardstick.** For the swings, yes: 1.54 against 1.21. For the worst drop, no: at the same 20% worst drop, bot and partner together grew 23.2% a year, and the bot alone 42.7%.
- With the size set on the old years for a 20% drop, the partner alone fell 38.5% in 2023 to 2025, and the two together 33.0%. The size rule was too bold.
- Without its best 10 days of 2023 to 2025, the gain for the risk falls from 0.98 to 0.45.

## The other players, April 2020 to 2022
| Player | Gain for the risk | At double costs |
|---|---|---|
| New coins against older coins | 0.78 | 0.68 |
| New coins against Bitcoin and ETH | 0.68 | 0.60 |
| Low-fee against high-fee coins | 0.55 | 0.18 |
| Attention against forgotten coins | 0.09 | -0.09 |
| Quiet against wild coins | 0.03 | -0.14 |
| Near against far from the high | -0.15 | -0.36 |
| Against coins that jumped in a week | **-1.00** | -1.13 |

Betting against pumps lost badly: coins that jumped tended to keep going for a while.

## What was checked
- Hiding the future changes nothing in the past. A second calculation, coin by coin, gives the same daily results.
- 0 of 40 searches with players that earn nothing locked a team. That count has never warned us, so it is weak comfort.
- Stops worked as planned, but often: 73 of 166 positions of the first player hit the 50% line on old prices.
- Not in the test: how much of each small coin could really be sold short, exchange failures, and stops filled worse than the line.

## What it means
**Grade: Potential.** It goes to the shadow race: followed on paper from 1 January 2027, before anyone builds it. Its look-backs fill up from January 2027 prices onward, so 2026 prices stay closed. It needs a crypto exchange with many coin futures. The three members' 2023 to 2025 prices are now used.
