# Search round 9: selling stock market insurance. Nothing beat holding

25 December 2026. [Plan](plans/2026-12-25_Search_Round9_plan.md) · script `backtests/option_round9.py` · [numbers](2026-12-25_Search_Round9_practice.json)

## In plain words
We played the insurance company for the US stock market, with the loss on each position limited from the start. It wins nearly nine times out of ten, but the wins are small, and one bad month takes back many of them. Simply holding stocks did better for the same worst drop.

## Result, 2010 to 2019, real option prices
Growth a year above cash. "Risk pay" is gain divided by swings; higher is better.

| | Trades | Won | Growth | Worst drop | Risk pay | Moves with stocks |
|---|---|---|---|---|---|---|
| Sell a month of insurance | 460 | 89% | 4.5% | 18.1% | 0.62 | 0.78 |
| Sell a week of insurance | 496 | 87% | 2.9% | 9.2% | 0.64 | 0.66 |
| Only when fear is dear | 316 | 89% | 2.6% | 13.5% | 0.45 | 0.63 |
| Only after a fall | 47 | 89% | 0.6% | 4.8% | 0.38 | 0.50 |
| **Best team** (after a fall, a year's call, call spreads) | | | **11.8%** | 20% | 0.83 | |
| Holding SPY, sized to a 20% drop | | | 12.4% | 20% | 0.87 | |
| Holding the Nasdaq fund, sized to a 20% drop | | | **14.4%** | 20% | 1.01 | |

- 41 teams from 24 versions: **0 grew faster than holding, 0 over the bar, 0 good enough as a partner for the bot.** Nothing was locked, so **2020 to 2025 was not opened**.
- The other three players: both sides at once lost 0.5% a year, near against far insurance lost 2.1%, and a year's call made 8.1% but moves almost exactly like stocks (0.92).

## Why
1. Most of the income is ordinary stock market risk: it moves with stocks at 0.78.
2. The far insurance that limits the loss eats a good part of the premium. That is the price of a hard stop.

## What was checked
- Hiding the future changes nothing in the past.
- No position lost more than its limit, except near against far insurance, up to 1.21 times, because of the cost of closing it.
- The 40 luck searches were not run, because there was nothing locked to compare them with.
- The first sizes in the [numbers file](2026-12-25_Search_Round9_practice.json) are capped at 2.5% of the account per position, so some players never reach a 20% drop. They are compared with holding at their own drop.

**Grade: Drop.** 2010 to 2019 of SPY options is used; 2020 to 2025 is still sealed.
