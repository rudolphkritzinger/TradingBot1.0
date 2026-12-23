# Trend breakout on other coins: stage 1 and stage 2 (plan, written before any run)

Committed 2026-12-23 before any coin price was downloaded. Rudolph approved it at 08:57 UTC ("Run it: other coins first").
Reader's version: https://claude.ai/artifact/TdirehRGWPZ9DLu86CW7Ah. This file adds the exact definitions.
The BTC bot on demo is not changed.

## Pass bars
- **Stage 1** (frozen rules `n20_k4_sma200` on 8 coins, 2018-2025). The basket must clear the fixed bar: PF >= 1.2 after
  costs, 150+ trades, every year 2018-2025 profitable, worst drop <= 15R, beats 95% of random-direction runs, beats
  always-long. AND at least 5 of 8 coins have PF >= 1.2 on their own.
  Near miss = only "every year" fails, by exactly one year: Rudolph decides. Any other miss = fail, and stage 2 is cancelled.
- **Stage 2** (one chosen version, on the 4 confirm coins): clears the fixed bar; PF at least 0.10 above the frozen rules;
  higher total R / worst drop; better total R in at least 5 of 8 years; and PF >= 1.2 on Exness BTC.
- **Stage 3**: 2026, once, on the final frozen version: profitable and PF >= 1.1. Not run without a stage 1 pass.

## Data
- Binance public archive, spot 1-minute monthly files, checked against Binance's own checksums. Only files up to 2025-12 are
  downloaded, so 2026 cannot leak in.
- Coins: ETH, EOS, XRP, TRX, ADA, ETC, NEO, BNB (USDT pairs). Highest USDT volume Jul-Dec 2018 after BTC, among pairs that
  traded on all 184 days. EOS data stops in 2025-05; it adds nothing after that.
- Data check gate: frozen rules on Binance BTC vs Exness BTC over the same dates up to 2025. At least 90% of the Exness
  trades must appear on Binance (same 4-hour bar, same side). Otherwise stop. Not a new try.

## Definitions
- Costs on every coin: 0.10% spread per round trip, 0.02% slippage per side, long swap 0.0230% of price per night
  (Mon-Thu x1, Fri x3), shorts 0. Double-cost PF also reported.
- Basket: every trade counts at 1/8 of its R (1/number of coins in the group). Year = entry year.
- Worst drop: the larger of the drops measured in entry order and in exit order.
- Random direction: 1,000 runs. In each run every calendar month is kept or flipped at random, for ALL coins together,
  because coins move together.
- Always-long: the same entries, all taken long.
- Tries: stage 1 = 8 (285 -> 293). Stage 2 = 23 (-> 316).

## Stage 2 details (only if stage 1 passes)
- 24 versions: breakout 10/20/30 bars x trail 4/6 ATR x entry touch/close x both sides/longs only.
- Close entry: the last completed bar closed beyond the N-bar level that stood before it; enter at the next bar's open.
  All other rules are the same.
- Choose on BTC (Exness), ETH, XRP, ADA, NEO: highest median PF of the version and its neighbours one choice away
  (10-20 and 20-30 are neighbours, 10-30 are not). Tie: fewest changes from the current rules.
- Confirm once on EOS, TRX, ETC, BNB. If it misses, the current rules stay.
- Longs-only versions: random long entry times instead of random direction, and no always-long check.

## Traps
Coins are highly correlated, so 8 coins are far fewer than 8 independent tests. Costs for coins are assumptions, not Exness
quotes. Closed-trade drops understate open losses when several coins fall together.

## Override (2026-12-23 09:33 UTC, before the stage 1 run)
The data gate was missed (87.4%, bar 90%; [data check](../2026-12-23_Coins_data_check.md)). Rudolph chose "Continue on Binance data":
the mismatch is mostly 2018-2020, and 94.0% of trades match since 2021. The stage 1 pass bar is unchanged.
