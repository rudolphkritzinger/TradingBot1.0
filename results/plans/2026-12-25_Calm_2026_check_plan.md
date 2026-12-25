# Do calm markets really matter? One check on 2026 (plan, written before any 2026 download)

Written and committed 2026-12-25. Rudolph approved this use of the 2026 prices the same day ("You can run the 2026 check").

**In plain words:** calm markets looked like the bot's best times. Now we look once at 2026 prices of 15 other coins, which nobody has sorted by calm and wild before.

## The check
- Coins: ETH, XRP, TRX, ADA, ETC, NEO, BNB, LTC, QTUM, IOTA, XLM, ICX, ONT, VET, LINK. Binance prices, January to the last full month in the archive. EOS stopped trading.
  2026 prices of the first seven were used on 23 December for another question (a different ETH version), not for calm against wild.
- Trades: the demo bot's frozen rules, assumed costs, no overnight fee.
- Calm = 14-day price range in the lowest third of its past 365 days. Wild = the highest third. Same code as [the certainty tests](2026-12-25_BTC_Certainty_Dial_plan.md).

## Pass bar (as on the decision card)
All three:
1. calm trades beat wild trades on average, each coin's results divided by its own usual spread;
2. that gap beats 90% of 5,000 runs with the labels shifted to other trades (same shift for every coin);
3. calm beats wild on at least 10 of the 15 coins (two thirds, if a coin has fewer than 5 trades in 2026).

**Pass:** draft a calm dial for the demo, for Rudolph's OK. **Miss:** the idea is dropped, and the bot keeps one risk level.
Not part of the bar, shown for information: whether calm trades made money at all in 2026.

## Rehearsal on past years
The same check on each year from 2020 to 2025 passed in 2022, 2023 and 2025 and missed in 2020, 2021 and 2024. So even if calm matters as much as it did in the past, one year passes only about half
the time. A pass is therefore good evidence, and a miss is weaker evidence against. The rule for a miss stays as Rudolph approved it.

## Traps
- One look only: the script refuses a second run, and the use goes in `results/holdout_log.json`.
- The coins move together, so 15 coins are not 15 separate proofs.
- It says nothing on its own about 5% a trade.
