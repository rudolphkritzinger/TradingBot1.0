# A "defender" next to the Bitcoin trend bot (2026-12-23)

**Verdict: FAIL. None of the 24 versions passed, and adding the best one to the trend bot made it worse.** Tries 388 to **412**. 2026 was not used.
[Plan](plans/2026-12-23_BTC_Defender_v1_plan.md), committed before the run. Script: `backtests/btc_defender_v1.py`.
All versions and trades: [`runs/2026-12-23_BTC_DEFENDER_v1.json`](runs/2026-12-23_BTC_DEFENDER_v1.json).

Claude ran the plan on Rudolph's go-ahead for steps 1 to 3. Rudolph had been sent the plan but had not yet replied to it.

## What happened
- **23 of 24 versions lost money after costs.** Only one ended above zero.
- **The defending part worked.** All 24 earned money in the trend bot's 41 losing months, from +3.5R to +45.3R, and 17 reached the +8.9R we asked for.
- **It costs more than it pays.** All 24 lost money in the remaining months, and 23 lost more there than they had earned. Even before costs, no version got above PF 1.15.
- The "stretched price" idea was the worst: PF 0.74 to 0.99. A stretched Bitcoin price more often keeps going.

## The picked version against the bar
Failed breakout within 1 bar, target the other side of the range, only in wild markets.

| Check | Needed | Got | |
|---|---|---|---|
| Fixed bar: PF | 1.2 | 1.07 | miss |
| Trades | 150 | 341 | ok |
| Every year profitable | 8 of 8 | 3 of 8 | miss |
| Worst drop | 15R or less | 28.4R | miss |
| Beats random direction | 95% | 90.5% | miss |
| Beats always-long | yes | yes | ok |
| Earns in the bot's losing months | +8.9R | +20.0R | ok |
| Years it wasn't picked on | 3 of 5 up, PF 1.2 | 3 of 5 up, PF 1.07 | miss |
| ETH, unchanged | PF 1.2 | 1.12 (379 trades) | miss |

Its total was +15.7R, and one year (2024, +33.6R) made more than all of it. At double costs it breaks even.

## Side by side (for information, since the defender failed)
| | Total | Worst drop | Total / drop | Losing years |
|---|---|---|---|---|
| Trend bot alone, full risk | +149.3R | 12.2R | 12.2 | 2022 (-2.8R) |
| Half bot + half defender | +82.5R | 10.4R | 7.9 | 2021 (-2.0R) |
| Trend bot alone, half risk | +74.7R | 6.1R | 12.2 | 2022 (-1.4R) |

The pair turned 2022 positive (+1.1R), but 2021 negative. Compared with simply running the bot at half risk, the defender added 7.9R and 4.3R of extra
drop. **Lower risk on the trend bot is a better brake than this defender.**

## What this means
1. **Switching would need to know the future.** The defender earns in the bot's bad months, but we only know which months those are afterwards. The market
   labels we can know in time did not make any version pass.
2. By the plan, there is no second round of settings on these Bitcoin prices.
3. If the idea continues, the defender should come from another market, where it can earn on its own. That needs its own plan.

## Limits
- The same Bitcoin prices as 388 earlier tries. The best of 24 is flattered by being the best.
- Before 2021 the spread is assumed (0.10%), which hurts strategies that trade often. But the picked version's gain also came almost entirely from 2024.
- ETH uses Binance prices and assumed costs.
- Checked: cutting the price history short in 2022 gives the same earlier trades for all 24 versions, so no version looks into the future.
- At 10 to 100 times the size, the entry right after a bar closes would slip first.
