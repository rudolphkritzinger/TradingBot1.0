# Search round 57: ETH that pays a reward. More income, but one bad hour rules it out, Drop

26 December 2026. Plan: [round 57](plans/2026-12-26_Search_Round57_plan.md) · scripts `backtests/stake_data.py`, `backtests/stake_round57.py` · [all numbers](2026-12-26_Search_Round57.json)

## In plain words
Staked ETH does earn more inside the funding-fee trade. But on 10 October 2025 its price on Binance fell to a fifth of its value for a moment. With borrowed money, the exchange could have sold us out at that price.

## The fee player alone, half of the account in BTC and half in ETH
| | February 2021 to 2022 | 2023 to 24 December 2025 |
|---|---|---|
| Income a year, plain ETH | 16.5% | 8.8% |
| **Income a year, all of the ETH staked** | **20.1%** | **11.4%** |
| The same, with no reward assumed before June 2023 | 18.0% | 11.1% |
| Gain for the risk, plain ETH | 9.4 | 15.1 |
| **Gain for the risk, all staked** | **3.9** | **7.0** |
| Worst drop, plain ETH | 0.8% | 0.1% |
| Worst drop, all staked | 2.0% | 1.4% |

## The bar
| Line | Result |
|---|---|
| 1. At least 1.1 times the income, normal and double costs | Met in both periods, by both versions |
| 2. At least the same gain for the risk | **Missed** in both periods, by both versions |
| 3. No fixed team gets worse at the same 20% worst drop | Met: all four did between 0.3 and 2.8 points a year better |

Line 3 sizes every team with hindsight, so read only the differences and not the levels. Half of the ETH staked gave 18.3% and 10.1% a year, and missed line 2 as well.

## The bad hour
On 10 October 2025, between 21:00 and 22:00 UTC, staked ETH traded as low as **0.20 ETH**. An hour earlier it was 1.08. It closed that hour at 0.92 and was back at 1.06 three hours later. Daily closes show only a 1.4% loss for that day, so the yearly numbers above are too kind. The older staked coin was down 11% at its lowest hours in 2021.

## What we learn
- The second income is real: about 2.5 points a year since 2023, without any assumption.
- It adds a danger that sits exactly where it hurts most: on the day everything falls, the coin that backs our bet falls further than the bet earns.
- It could only work with no borrowed money at all, and with the staked coin kept apart from the money that backs the bet. The bet then needs extra dollars that earn little, which takes back part of the gain. Not tested.

## Traps
- The 3.5% reward before June 2023 is a guess. The line without it is shown.
- The fees of all these years were seen before. The staked prices were not.
- The staking service itself can fail, and no price history shows that.
- This was never a fifth team, only a better version of an old player.
