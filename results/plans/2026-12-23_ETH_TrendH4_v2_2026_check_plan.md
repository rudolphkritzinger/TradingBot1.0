# New ETH trend version: one check on 2026 prices (plan, written before any 2026 coin price was downloaded)

Committed 2026-12-23. Rudolph tapped "Yes, one 2026 check" (14:43 UTC) on the card: "I log an override and run the frozen version once on 7
coins' 2026 prices. It passes if it makes money overall with a profit factor of 1.1 or more."

## Override
The [ETH plan](2026-12-23_ETH_TrendH4_v2_plan.md) allowed this check only if the version passed all four checks. It missed one (131 trades
against 150, and 2018 lost 3.3R). Rudolph chose to go ahead. The missed data gate and Exness's unknown ETH costs also stay open.

## Frozen version
`n30_k6_touch_long_qoff_s2_btcoff`: 30-bar breakout, longs only, 200-bar average filter, first stop 2 ATR, trailing stop 6 ATR, enter on the
touch. Nothing is changed or chosen here.

## Data
ETH, XRP, TRX, ADA, ETC, NEO, BNB. EOS is out because the archive has no 2026 file for it. Binance 1-minute prices, checksums
checked, full months of 2026 only (up to the last one in the archive). Same assumed costs as before. Bars run on from 2025 so the averages
are ready. A trade counts if it is entered on or after 2026-01-01. One still open at the end closes at the last price.

## Pass bar (one run, no second try)
All seven coins' trades added together, 1R risked on each:
1. Total R above 0, **and**
2. PF 1.1 or more.

**If it passes:** the version has earned the question "own demo account?", nothing more. **If it fails:** ETH tuning ends and the version is dropped.
Either way, these coins' 2026 prices are used up, and the BTC demo bot stays as it is.

## Reported, but not part of the bar
Each coin alone (ETH first), the current rules on the same coins, random long entries in 2026 with the same exits, PF at double cost, PF without
the best trade, how many trades were still open at the end, worst drop, and how much each coin's price moved.

## Traps
- **The coins move together,** so seven coins are much less than seven separate tests.
- **One big trade can decide it.** PF without the best trade is reported for that reason.
- Longs only depends on the market: a bad 2026 for coins would be a real stress test, a good one an easy pass. The random long entries show which.
- PF 1.1 is a low bar. It says "still alive", not "proven".
