# Bitcoin Mondays, refined (v2): Drop

**Result: failed the check on 16 other coins, 4 of 7 lines missed. The idea is dropped, with no second round.** 2026 was not used.
Plan, committed before any run: [v2 plan](plans/2026-12-24_BTC_Mondays_v2_plan.md). Script: `backtests/btc_mondays_v2.py`.
All 12 versions with every trade: [results file](runs/2026-12-24_BTC_MONDAYS_v2.json). The check: [json](2026-12-24_BTC_MONDAYS_v2_other_coins.json).

**In plain words:** following Bitcoin's weekend move for one more day looked good on Bitcoin, and better with a trend filter. On 16 other coins
the same rule barely made money, and following the last two days on any other night did nearly as well. So Mondays are not special.

(R = the amount risked on one trade. PF, profit factor = money won divided by money lost. ATR = the average daily range of the last 20 days.)

## The check on 16 other coins, 2018 to 2025, run once
Picked version: follow the weekend move, **only on the side of the 200-day average**, stop 2 ATR, out after 24 hours. No overnight fee.

| Line | Needed | Got | |
|---|---|---|---|
| Profit factor | 1.2 | 1.08 | **miss** |
| Trading weeks | 150 | 392 | ok |
| Worst drop | 15R or less | 3.4R | ok |
| Beats random directions | 95% | 93.8% | **miss** |
| Beats the same rule on other nights | 95% | 72.7% | **miss** |
| Beats always buying | more than -8.8R | +1.8R | ok |
| Profitable years | 6 of 8 | 5 of 8 (2021, 2023 and 2025 lost) | **miss** |

- **It is fragile:** +1.8R in eight years, and at double costs it loses money (PF 0.98). The assumed 0.10% spread is probably too kind to the small coins.
- **Most of what was left came from Bitcoin itself:** coin trades in the same direction as Bitcoin's weekend move had PF 1.10. The 888 that went the other way had 0.96.
- 11 of 16 coins made money. ETH had PF 1.24, but picking it now would be choosing the winner afterwards.
- **The original rule on the same coins** (for information): 408 weeks, PF 0.99, -0.4R.

## Step 1: 12 versions on Bitcoin, March 2018 to 2025
| Version | Trades | PF | Total R | Worst drop | Beats random direction | Beats other nights |
|---|---|---|---|---|---|---|
| Any move, both directions, stop 2 (the original) | 408 | 1.34 | +17.7 | 4.0 | 99.0% | 98.1% |
| Any move, both directions, stop 1 (also in v1) | 408 | 1.30 | +32.2 | 9.0 | 98.8% | 96.5% |
| **Any move, with the 200-day average, stop 2 (picked)** | 226 | 1.57 | +15.9 | 3.0 | 99.2% | 99.1% |
| Any move, with the 200-day average, stop 1 | 226 | 1.51 | +29.5 | 5.8 | 99.2% | 98.7% |
| Move of 0.5 ATR or more, both directions, stop 2 | 127 | 1.74 | +13.0 | 3.2 | 98.7% | 97.8% |
| Move of 0.5 ATR or more, both directions, stop 1 | 127 | 1.66 | +24.4 | 7.0 | 98.9% | 96.4% |
| Move of 0.5 ATR or more, with the average, stop 2 | 74 | 2.14 | +12.3 | 2.7 | 98.7% | 98.7% |
| Move of 0.5 ATR or more, with the average, stop 1 | 74 | 2.11 | +24.2 | 4.9 | 98.9% | 98.8% |
| Move of 1 ATR or more, both directions, stop 2 | 45 | 3.70 | +13.7 | 1.3 | 99.7% | 99.7% |
| Move of 1 ATR or more, both directions, stop 1 | 45 | 4.09 | +28.4 | 1.9 | 100.0% | 100.0% |
| Move of 1 ATR or more, with the average, stop 2 | 31 | 3.43 | +10.7 | 1.4 | 98.8% | 99.0% |
| Move of 1 ATR or more, with the average, stop 1 | 31 | 4.00 | +22.6 | 2.0 | 99.4% | 99.7% |

The four "any move" versions qualified. The rest trade 4 to 16 times a year, under the 20 the plan asks for.
The pick tied with its stop 1 twin; I kept the one closer to the original, and wrote that down before the check.

## What about the versions with a PF of 4?
**A look after the fact, not part of the plan, and not counted as tries** (`research/btc_mondays_big_moves_look.py`). Bigger weekend moves did not carry over either.
On the 16 coins, with stop 2, all four versions fell to a PF of 1.10 to 1.17, and none beat more than 94.0% of random directions or 72.2% of other nights.
On Bitcoin those high scores rest on 31 to 45 trades in eight years.

## Checks
- **The script reproduces v1:** 408 of its 409 trades, with identical results. The missing one (5 March 2018) is one day short of the 200 days the average needs.
- **Costs:** no overnight fee in the main case. With the listed Exness fee the picked version's PF is 1.55 on Bitcoin and 1.08 on the other coins.
- **One basket:** the 16 coins share the risk equally and each week counts once, because they move together.
- **Limit:** the coins move with Bitcoin, so this was an easier check than truly separate prices. It failed anyway.
- **Tries:** 10 new, on top of the count in [STATUS.md](../STATUS.md).

## What this leaves
Nothing to build. The Bitcoin demo bot is unchanged.
