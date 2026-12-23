# Repairing the high scorers (plan, written before any run)

Committed 2026-12-23. Rudolph (14:46 UTC): "take some of the tests that returned a high profit factor but failed the other checks, and see
what tweaks you can make to those to possibly pass the tests and be more reliable?"

**The pass bar does not get easier. Each repair fixes one named reason for failing. The BTC bot on demo stays as it is.**

## Override
The ETH and Bitcoin plans both said "no second round of settings", and the coins plan said tuning stops. Rudolph asked for this round after
seeing all three fail. Still open: Exness's real costs for ETH, and the missed data gate.

## Which tests, and why these
| Test | PF | Why it failed | In this round? |
|---|---|---|---|
| ETH pick: 30 bars, trail 6 ATR, longs only, touch | 2.86 (BTC 3.03) | Under 150 trades; 2018 (ETH) or 2022 (BTC) lost | **Yes** |
| Bitcoin pick: the same, enter after the close | 3.26 (ETH 2.75) | Under 150 trades; 2022 lost on both | **Yes** |
| Quietest third, first stop 3 ATR, both directions | 2.09 on BTC | One losing year | **Yes** |
| Current rules (the demo bot) | 1.61 BTC, 1.79 ETH | One losing year (BTC); drop over 15R (ETH) | **Yes**, and it is the yardstick |
| US500 gap fade, 5-day hold | 1.42 | 101 trades; only 0.6R better than always buying | No: that is the index rising, not an edge. More trades need more history |
| ADA and BNB, current rules | 1.53, 1.50 | Drop, losing years, random | No: they are the winners of an eight-coin test that failed |

## The repairs
1. **Too few trades: trade Bitcoin and ETH together, half the risk on each.** Same rules, no new setting. Used in every version. Bitcoin on Exness
   prices, ETH on Binance prices, costs as before.
2. **Buying in falling years:** (a) nothing, (b) also sell short, at half the size of a buy, or (c) buy only when the last daily close is
   above its 200-day average.
3. **A few giant trades make all the profit:** (a) nothing, or (b) take profit on half the trade at +3R, and let the other half run.

**16 versions, 15 of them new (tries 373 -> 388):** touch or close entry x 3 answers to falling years x 2 profit rules = 12; quiet market x 2 profit rules;
current rules x 2 profit rules (the plain current rules are the yardstick, not a new try).

## Pass bar
All four must hold for the ONE version picked, on Bitcoin + ETH together. R counts both coins, each trade risking 0.5R.
1. **Fixed bar, 2018-2025:** PF >= 1.2, 150+ trades, every year profitable, worst drop <= 15R, beats 95% of random (random direction, or random
   long entries for longs only), and two-sided versions beat always-long.
2. **Clearly better:** PF at least 0.10 above the current rules on the same two coins.
3. **Years it wasn't picked on:** pick on 3 years, trade the next, 2021-2025. 3 of 5 years profitable, joined PF >= 1.2, and PF and total R both above
   the current rules in those years.
4. **Coins nobody has looked at:** LTC, QTUM, IOTA, XLM, ICX, ONT, VET, LINK, 2018-2025. A higher PF than the current rules on 5 of 8, **and** PF >= 1.2
   for the eight added together. The second half is new and makes the bar harder: "better on 8 of 8" did not save the last version.

The eight are the next oldest dollar pairs in Binance's archive that still trade at the end of 2025 (no stablecoins). They were chosen by start
date, from file names only. Their prices are downloaded after this plan is committed.

**If it fails, trend repairs stop and the demo decides.** If it passes, the next step is its own demo account, only if Rudolph says so.

## How the one version is picked
Among versions that clear the fixed bar: the highest middle PF of itself and its neighbours (one choice different). If none clears it, the
highest among all. The year-by-year check does the same on its 3 training years, with 57 trades instead of 150.

## Definitions
- The daily average uses Binance closes at 00:00 UTC, completed days only. Bitcoin's and ETH's start in August 2017, so it is ready in March 2018.
- The +3R sale is a limit order, valid from the 4-hour bar after entry. If a bar could hit both the stop and +3R, the stop counts. Each half pays its own costs.
- A year without trades is not a profitable year.
- Random direction: months flipped for both coins together. A flipped buy becomes a half-size sell in version (b), and the other way round.

## 2026
**Not used, and it can't be fresh proof here.** We know Bitcoin's 2026 result and saw today that a longs-only version failed on seven coins in 2026. The new
coins move with those, so their 2026 is not clean either. The repairs answer 2018 and 2022, which were on record before that check. But knowing about
2026 may still have made shorts look attractive to me, so the only clean final check is new demo trades.

## Traps
- **This is a third round on the same years.** Every extra round makes a lucky pass more likely. Check 4 is the only truly new evidence.
- Bitcoin and ETH move together, so doubling the trade count does not double the evidence.
- Part of the answer is already known: without repairs, touch loses a little in 2018 and close loses in 2022 on the pair.
- Coins that still trade in 2025 are survivors, which flatters buying.
- Taking profit early usually lowers PF in a trend system. It is here for reliability, not for the score.
