# Bitcoin trend breakout: the 40 ETH versions, repeated on Bitcoin (plan, written before any run)

Committed 2026-12-23. Rudolph (14:39 UTC): "Can you redo the tests but with bitcoin instead of eth to find a version with a nice and
high profit factor?"

**The BTC bot on demo stays exactly as it is, whatever this finds.**

## Override
The [coins plan](2026-12-23_Coins_TrendH4_plan.md) said rule tuning stops because stage 1 failed. Rudolph asked for these tests after seeing
that. His reason: find a Bitcoin version with a high profit factor. A new version starts its own track at step 4.

## Start point
BTC on Exness prices with Exness's real swap and recorded spread, Feb 2018 to Dec 2025, as in
[v1b](../runs/2026-12-15_BTC_TRENDH4_v1b.json). Current rules `n20_k4_sma200`: PF 1.61, 427 trades, +149.3R.

## Pass bar for "a better Bitcoin version"
All four must hold for the ONE version picked:
1. **Fixed bar on BTC 2018-2025:** PF >= 1.2, 150+ trades, every year profitable, worst drop <= 15R, beats 95% of random, beats
   always-long (longs-only versions: beats 95% of random long entries instead of the last two).
2. **Clearly better:** PF >= 1.71 (0.10 above the current rules).
3. **Works on years it wasn't picked on:** pick on 3 years, trade the next one, 2021 to 2025. At least 3 of 5 years profitable, joined PF
   >= 1.2, and joined PF and total R both above the current rules in the same five years.
4. **Works on markets it wasn't picked on:** higher PF than the current rules on at least 5 of 8 others (ETH, EOS, XRP, TRX, ADA, ETC,
   NEO, BNB).
If any fails, there is no new Bitcoin version and no second round of settings.

## The fair final check
**Bitcoin's 2026 prices can't be it.** They were used once, for the current rules, so we already know how that year went. They stay out of
this test. If a version passes, the check is a **new demo test on its own demo account**, beside the running bot. The coins' unused
2026 prices could be an earlier, extra check, but only once and only if Rudolph says so (that question is already open for ETH).

## 40 new versions (tries 333 -> 373)
- **Grid A:** breakout 10/20/30 bars x trail 4/6 ATR x entry touch/close x both sides/longs only. 23 new.
- **Grid B:** quiet market (off / below the middle / quietest third) x first stop 1.5/2/3 ATR x agree with **ETH's** 200-bar trend (off/on).
  17 new. On ETH this last filter was Bitcoin's trend. Bitcoin already follows its own trend, so the mirror image is used. In check 4,
  the other coins use ETH's trend and ETH uses Bitcoin's.
- Everything else, including how the one version is picked (best middle PF of itself and its neighbours) and the random baselines, is
  as in the [ETH plan](2026-12-23_ETH_TrendH4_v2_plan.md).

## Traps
- **One answer is already known.** The ETH pick (30 bars, 6 ATR, longs only) was run on Bitcoin as a cross-check and scored PF 3.03. If it is
  picked here too, that is not new evidence, and its check 4 has mostly been seen as well.
- **These Bitcoin years have been used for 18 settings already.** The best of many looks better than it is. The luck estimate is reported.
- Longs only benefits from Bitcoin's rise since 2018.
- A few trades make most of the profit, and longs only with a wide trail means few trades, so the 150-trade line may be missed again.
- Reported only: PF at double cost, PF for 2022-2025 alone (the edge faded there on other coins), PF without the best five trades.
