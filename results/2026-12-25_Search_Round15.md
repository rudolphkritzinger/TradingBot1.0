# Search round 15: trends in hundreds of coins. Good on old prices, nothing after 2022, dropped

25 December 2026. [Plan](plans/2026-12-25_Search_Round15_plan.md) · script `backtests/coin_round15.py` · numbers: [April 2020 to 2022](2026-12-25_Search_Round15_practice.json), [check](2026-12-25_Search_Round15_check.json)

## In plain words
We made a small bet on every coin in the direction it was already moving. In the wild years 2020 and 2021 that paid well. One team was good enough as a partner for the bot, and then it earned nothing in 2023 to 2025.

## The six players, April 2020 to 2022
Main setting, at a 20% worst drop. Holding Bitcoin grew 9.9% a year at the same drop.

| Player | Growth a year | Gain for the risk | At double costs |
|---|---|---|---|
| Both ways | 19.7% | 0.90 | 0.83 |
| Up only | 13.7% | 1.10 | 1.06 |
| Up only, compared with Bitcoin | 6.0% | 0.58 | 0.47 |
| Both ways, compared with Bitcoin | 2.3% | 0.30 | 0.12 |
| Down only, compared with Bitcoin | -2.6% | -0.34 | -0.47 |
| Down only | -2.8% | -0.19 | -0.23 |

Nearly all of it came from 2021. Betting on falling coins lost money, even though most small coins fall for years: on the way down they keep jumping up.

Four of 15 teams cleared the first lines for a star. None was locked as one, because they stayed ahead in fewer than 80% of reshuffled histories. One was locked as a partner: **both ways + up only + up only compared with Bitcoin.**

## The one check on 2023 to 2025: missed

| Partner line | Result | Needed |
|---|---|---|
| Gain for the risk taken | **-0.04** | 0.70 |
| At double costs | **-0.20** | 0.50 |
| Moves with Bitcoin / with the bot | 0.28 / 0.13 | 0.30 or less |
| Half bot, half partner | **0.78** | more than 1.21, the bot alone |
| Years with a profit | **1 of 3** (+12.4%, -6.8%, -6.8%) | 2 |

## What was checked
- Hiding the future changes nothing in the past, and no coin gets more than 5% of the account.
- 0 of 40 searches with players that earn nothing locked a team. As in round 7, that count can't warn about an edge that fades. _Counted again the same day after a mistake, with the same outcome, see [round 17](2026-12-25_Search_Round17.md)._
- It didn't pass, so the extra looks for a pass (without the 25 coins already seen, and against the helper) weren't needed.

## What it means
**Grade: Drop.** Still four teams. "Up only, compared with Bitcoin" lost 60.9% and 56.3% in 2024 and 2025 at full size. Turning it around now would be fitting to the answer, so we don't.

**Pattern across rounds 7, 12 and 15:** choosing on 2020 to 2022 keeps finding things that worked in one wild coin market. New coin ideas picked only on those years deserve little trust.
