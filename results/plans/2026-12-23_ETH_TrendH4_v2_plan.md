# ETH trend breakout: deep dive and improvement tests (plan, written before any run)

Committed 2026-12-23. Rudolph (14:27 UTC): "do a deep dive on strategy 20 with the profit factor of 1.79 ... do some more tests to
see if you can push that profit factor even higher."

## Override
The [coins plan](2026-12-23_Coins_TrendH4_plan.md) said tuning stops if stage 1 failed, and it failed. Rudolph asked for ETH tests
anyway, after seeing that result. Still open in earlier steps for ETH: step 3 (the data gate was missed and overridden; Exness's real ETH
spread and overnight fee are unknown) and step 4 (ETH fails three checks of the fixed bar: worst drop 19.6R, beats 94.1% of
random, does not beat always-long). His reason: push the profit factor higher.

## Start point
ETH, Binance prices, Feb 2018 to Dec 2025, costs as in the coins plan. Current rules `n20_k4_sma200`: PF 1.79, 406 trades, +176.8R.
**ETH's 2026 prices stay locked**: not downloaded, not used. One final check, only if a version passes and Rudolph says so.

## Pass bar for "a better ETH version"
All four must hold for the ONE version picked:
1. **Fixed bar on ETH 2018-2025:** PF >= 1.2, 150+ trades, every year profitable, worst drop <= 15R, beats 95% of random, beats
   always-long (longs-only versions: beats 95% of random long entries instead of the last two).
2. **Clearly better:** PF >= 1.89 (0.10 above the current rules).
3. **Works on years it wasn't picked on:** pick on 3 years, trade the next one, 2021 to 2025. At least 3 of 5 years profitable, joined PF
   >= 1.2, and joined PF and total R both above the current rules in the same five years.
4. **Works on markets it wasn't picked on:** higher PF than the current rules on at least 5 of 8 others (BTC on Exness prices, EOS, XRP,
   TRX, ADA, ETC, NEO, BNB).
If any fails, the current rules stay and tuning on ETH ends. No second round of settings.

## 40 new versions (tries 293 -> 333)
- **Grid A, 24 versions,** the stage 2 grid written before any coin was tested: breakout 10/20/30 bars x trail 4/6 ATR x entry touch/close
  x both sides/longs only. 23 are new.
- **Grid B, 18 versions,** from what the spike study showed: enter only in quiet markets (off / below the middle / quietest third)
  x first stop 1.5/2/3 ATR x agree with Bitcoin's own 200-bar trend (off/on). 17 are new.
- The current rules sit in both grids. The two grids are not combined.

## Definitions
- Close entry: the last completed bar closed beyond the N-bar level that stood before it; enter at the next bar's open.
- Quiet: ATR (20 bars) / price, compared with its own previous 500 4-hour bars (at least 200). Only completed bars are used.
- Bitcoin trend: Binance BTC's last completed close against its 200-bar average, on the side of the trade.
- **How the one version is picked:** highest median PF of itself and its neighbours (one option apart, in one choice), so a lone lucky
  setting can't win. Tie: fewest changes from the current rules. The year-by-year check uses the same rule on its 3 training years.
- Random direction: 1,000 runs, whole months flipped. Random long entries: 1,000 draws from 2,000 random long entries with the same exits.
- Worst drop: the larger of entry order and exit order. Year = entry year.
- Reported only: PF at double cost, and how high the best of 41 versions would score by luck alone (months resampled 1,000 times).

## Traps
- **ETH was picked because it scored best of eight.** Its 1.79 is probably flattering, and this test starts from it.
- Grid B's quiet filter comes from looking at the winners, so ETH's own result can't prove it. Checks 3 and 4 carry the weight.
- A few trades make most of the profit. A change that catches or misses one of them moves PF a lot.
- Coins move together, so check 4 is weaker than eight separate tests.
