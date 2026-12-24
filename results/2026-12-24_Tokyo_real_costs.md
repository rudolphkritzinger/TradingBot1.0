# Tokyo payday dollars: does it survive the real Exness spread?

**Result: yes. With the spread Exness really charged on each night, the 2022-2025 trades keep a profit factor of 1.39 (1.42 with my assumed cost).**
No new rule was tested, so no new tries. From 2026 only the spread was read, never the direction of the price.

**In plain words:** getting in and out normally costs about 1 pip (0.01 yen), less than I assumed. The exception is a payday on a Monday: the trade then opens just
after the weekend, when Exness charges about 12 times as much.

Source: [Exness tick history](https://www.exness.com/tick-history/), `USDJPYm` (Standard account), January 2022 to December 2025, October and November 2026.
Scripts: `research/exness_spread.py`, `research/tokyo_fix_costs.py`, `research/tokyo_fix_real_costs.py`.

## The spread on paydays
| | Typical (median) | Average | Highest |
|---|---|---|---|
| Buying at 17:55 SA time, not after a weekend | 1.1 pips | 1.0 | 2.8 |
| Buying just after the weekend (Monday paydays) | **12.9 pips** | 14.8 | 35.0 |
| Selling at 02:55 SA time | 1.1 pips | 1.5 | 35.0 |

- Whole trade: 0.0073% of the price on a normal night, **0.050% after a weekend**. The average gain in 2022-2025 is 0.048%, so Monday paydays have to do better than average just to break even.
- **Overnight the spread jumps:** in a typical 2025 payday night it reached 35 pips for a moment. That is almost half the way to the 0.5% stop, so a stop could be hit by the spread alone.
- Raw Spread and Zero accounts showed no spread at either moment on normal nights, but they charge a commission, which this data doesn't show.

## The same trades with real costs, 2022 to 2025
Spread found for 278 of the 280 trades.

| Cost | PF | Total | 2022 | 2023 | 2024 | 2025 |
|---|---|---|---|---|---|---|
| Assumed, 0.012% | 1.42 | +19.6R | 7.6 | 4.9 | 0.9 | 6.2 |
| **Measured each night** | **1.39** | **+18.2R** | 7.1 | 4.7 | 0.5 | 5.8 |
| Measured, plus 0.005% slippage a side | 1.26 | +12.6R | 5.7 | 3.3 | -0.8 | 4.4 |
| Measured, doubled | 1.21 | +10.2R | 5.0 | 2.9 | -1.5 | 3.8 |

## Is it fading?
| | Paydays beat other nights by | Certainty (t; 2 is the usual line) |
|---|---|---|
| 2005-2017 | 0.066% | 5.3 |
| 2018-2021 | 0.030% | 2.3 |
| 2022-2025 | 0.038% | 2.0 |

It is about half as strong as before 2018, but still there. In 2022 paydays were no better than other nights: the dollar rose on both.
**Another tester is less positive:** a [Forex Factory test](https://www.forexfactory.com/thread/1407332-gotobi-tokyo-fix-anomaly-7-years-of-usdjpy-tick) of the same 9-hour version got a profit factor of 1.36 on 2022-2026,
close to ours, but rejected it under its own rules. A commenter there found almost nothing left after costs since 2019. I have not checked their work.

## Limits
- The spread here stands in for costs on Oanda prices. The next test should use Exness's own buy and sell prices, including the stop.
- Next plan: [Tokyo v2](plans/2026-12-24_TokyoFix_v2_plan.md).
