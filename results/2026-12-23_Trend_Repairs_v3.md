# Repairing the high scorers (2026-12-23)

**Verdict: FAIL. None of the repaired versions passed. The most reliable rules, on Bitcoin and ETH together, are the ones the demo bot already
uses.** 15 new versions, tries 373 to **388**. 2026 was not used. [Plan](plans/2026-12-23_Trend_Repairs_v3_plan.md), committed before the run and before
the new coins' prices were downloaded. Script: `backtests/trend_repairs_v3.py`. All versions and trades:
[`runs/2026-12-23_BTCETH_TRENDH4_v3.json`](runs/2026-12-23_BTCETH_TRENDH4_v3.json).

Every version trades Bitcoin (Exness prices and costs) and ETH (Binance prices, assumed costs) together, half the risk on each, 2018 to 2025.

## Did each repair work?
| Problem | Repair | What happened |
|---|---|---|
| Too few trades | Trade Bitcoin and ETH together | **Fixed.** All versions now have 162 to 833 trades, and the worst drops are smaller |
| Losing in falling years | Half-size shorts | **Half fixed.** 2018 turned from about 0 to +15.6R, but 2022 went from +0.1R to -2.5R (touch entry), and it earned less than always buying |
| Losing in falling years | Only buy above the 200-day average | **No.** It sat out 2022 completely, still lost a little in 2018, and gave up a third of the profit |
| A few giant trades | Sell half at +3R | **Made it worse.** PF fell by 0.2 to 0.7 in every version, because the giant trades are the whole point of a trend system |

## The versions that matter
| Version | PF | Trades | Total | Worst drop | Losing years | Fixed bar |
|---|---|---|---|---|---|---|
| **Current rules (the demo bot's)** | 1.69 | 833 | +163.1R | 13.2R | **none** | **clears all** |
| 30 bars, trail 6, longs only | 2.95 | 269 | +165.4R | 8.1R | 2018 (-0.6R) | misses one |
| The same, after the close | 3.01 | 235 | +148.3R | 8.7R | 2022 (-4.9R) | misses one |
| Quietest third, first stop 3 ATR | 2.07 | 437 | +101.2R | 7.6R | 2022 (-6.5R) | misses one |

The current rules with half off at +3R also clear the fixed bar, but with a lower PF (1.49) and less profit (+116.0R).

## The four checks
The rule set in advance picks among versions that clear the fixed bar, so it picked the **current rules**.
1. Fixed bar: **pass**. 2. PF 0.10 above the current rules: **miss** (they are the current rules).
3. Years not picked on, 2021-2025: **pass**. Blind picks made PF 2.33, +71.4R against 1.40, +64.3R. They were all longs-only versions.
4. Coins nobody had looked at: **miss**. See below.

## Eight coins nobody had looked at (LTC, QTUM, IOTA, XLM, ICX, ONT, VET, LINK)
| Rules | PF, all eight | Total at 1/8 risk each | Losing years |
|---|---|---|---|
| Current rules | **1.08** | +19.1R | 2023, 2025 |
| Longs only, 30 bars, trail 6, after the close (*) | 1.70 | +62.4R | 2018, 2022, 2025 |

(*) **A look after the fact, not part of the plan** (`research/trend_v3_fresh_coins_look.py`). It is the best-scoring new version, and it can't turn this into
a pass. It beat the current rules on 7 of 8 coins and 94.2% of random buying (we ask for 95%). XLM alone made +181.0R of the +499.6R.

## What this means
1. **The demo bot's rules, on Bitcoin and ETH together, are the most reliable thing we have:** every year profitable, drop 13.2R, better than 99.9% of
   random. That was the yardstick, not a new discovery: ETH was picked as the best of eight coins, so expect less in future.
2. **The trend edge is not general.** On eight new coins the same rules barely break even. Bitcoin and ETH may be special, or lucky.
3. **The longs-only versions are bets on rising coins.** They do well across coins in rising years, lose in falling ones, and failed on seven coins in
   [2026](2026-12-23_ETH_TrendH4_v2_2026_check.md).
4. **More tuning on 2018-2025 won't settle anything.** After 388 tries on old prices, new demo trades are the only clean evidence.

By the plan, trend repairs stop here.

## Limits
- Third round on the same years. Bitcoin and ETH move together, so 833 trades are worth fewer than they look.
- Exness's ETH spread and overnight fee are still unknown. At double costs the current rules on the pair keep PF 1.57.
- The best of 16 versions would typically reach PF 1.92 by luck, and 2.46 one time in 20.
- At 10 to 100 times the size, slippage on stops would hurt first, and both coins often stop out together.
