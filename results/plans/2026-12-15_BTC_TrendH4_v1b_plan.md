# BTC trend breakout H4 v1b: re-test with real swap, then 2026 once (plan, written before the run)

Written 2026-12-15 13:30 UTC, committed before the run. Rudolph (13:21 UTC): "You can now retest on swap data.
If it still clears except for 2022, run the 2026 check once like you suggested."

## What changes from v1 (T1)
Only the BTC cost model. Same 18 settings, same rules, same data (BTCUSDm M1, Feb 2018 to Dec 2025).
- Swap from the BTCUSDm MT5 specification (screenshot 2026-12-15): swap long -1047.3 points = -10.473 USD per BTC
  per night; swap short 0; charged Mon-Thu x1 and Friday x3 (weekend), none Saturday/Sunday.
- Main run: swap as a % of price, 10.473 / 45,500 = 0.0230% per night for longs, 0 for shorts
  (assumes the broker scales swap with price, as v1 did).
- Stress (reported only): a fixed 10.473 USD per night for longs at every price. This is far harsher in 2018-2020,
  when BTC traded at 3,000-10,000.
- Spread: recorded SPREAD column from 2021 (today 640 points = 6.40 USD, as Rudolph read it), 0.10% of price before 2021
  (unchanged, conservative). Slippage 0.01% per side (unchanged).
Re-running the same 18 settings with corrected costs is not a new idea; the tries count stays at 286.

## Gate to the 2026 hold-out
Setting: 20-bar breakout, trailing stop 4 ATR, 200-bar filter (id n20_k4_sma200), frozen before this run.
Go to 2026 only if, with real swap, it passes PF >= 1.2, 150+ trades, DD <= 15R, beats 95% of random directions and
beats always-long, and its only losing in-sample year is 2022.
Hold-out bar (once, frozen settings): 2026 profitable with profit factor >= 1.1. Only this one setting is computed
on 2026. The result is logged in results/holdout_log.json whatever it shows. Then, if it passes: demo forward test.
