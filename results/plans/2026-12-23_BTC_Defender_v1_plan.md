# A "defender" next to the Bitcoin trend bot (plan, written before any run)

Committed 2026-12-23. Rudolph (15:04 and 15:06 UTC) suggested an adaptive strategy and approved three steps: map the conditions, find a defender, look at both
side by side. Step 1: [condition map](../2026-12-23_BTC_Condition_Map.md).

**The idea in one sentence:** when a Bitcoin move on 4-hour bars overshoots and fails, trade back towards the middle, because the failed moves that cost the
trend bot money should pay a strategy that bets on them failing.
**What would prove it wrong:** after costs, overshoots keep running as often as they come back.

The demo bot, its account and all bot code stay unchanged.

## 24 versions (tries 388 -> 412)
Bitcoin, 4-hour bars, Exness prices, 2018 to 2025, one position at a time, both directions. Written for a sell; a buy is the mirror.

| Idea | Enter | Stop | Target | Choices |
|---|---|---|---|---|
| **A. Failed breakout** | Price goes above its 20-bar high, then a bar closes back below it. Sell at the next bar's open | 0.5 ATR above the highest price since the break | See choices | Fails within 1 or 3 bars x target 20-bar average or other side of the range |
| **B. Stretched price** | A bar closes far above the 20-bar average. Sell at the next bar's open | See choices | 20-bar average | 2 or 2.5 standard deviations away x stop 2 or 3 ATR |

Each of those 8 runs with three market filters, using the map's labels known at entry: **always, only sideways, only wild.** 8 x 3 = 24.

Shared rules: out after 30 bars (5 days). Target and stop are fixed at entry. No entry at 20:00 UTC (rollover). Skip the trade if the target is closer than half
the stop distance. If one bar touches both stop and target, the stop counts. The average, range and ATR use completed bars only.
Costs as for the trend bot: recorded spread (0.10% before 2021), 0.01% slippage per side, real swap (buys pay, sells don't).

## Pass bar for the defender (step 2)
All four must hold for the ONE version picked.
1. **Fixed bar:** PF >= 1.2, 150+ trades, every year 2018-2025 profitable, worst drop <= 15R, beats 95% of random direction, beats always-long.
2. **It defends:** in the trend bot's 41 losing months (-89.3R together) it earns at least +8.9R, a tenth of that loss.
3. **Years it wasn't picked on:** pick on 3 years, trade the next, 2021-2025. 3 of 5 years profitable and joined PF >= 1.2.
4. **Another coin:** the same version, unchanged, on ETH 2018-2025: PF >= 1.2. ETH prices were used for trend tests, never for fades.

**How the one version is picked:** among versions that clear the fixed bar, the highest middle PF of itself and its neighbours (one choice different).
If none clears it, the highest among all, and the verdict is fail. The year-by-year check picks by the same score on its 3 training years.

## Pass bar for side by side (step 3)
Trend bot at half risk plus the picked defender at half risk, against the trend bot alone at full risk (+149.3R, worst drop 12.2R).
1. Total R divided by worst drop is at least 10% better.
2. The worst drop is smaller.
3. 2022 is profitable and no other year turns into a loss.

If the defender fails step 2, step 3 still runs once with the picked version, for information only. It can't become a pass.
No switching rule is tested in this round.

## After this
- **Pass:** only a candidate. 2026 is already used for Bitcoin, so new demo trades are the only clean proof. A demo needs its own account, bot code and Rudolph's OK.
- **Fail:** no second round of settings on these prices. The next idea would be a defender on another market, with its own plan.

## Traps
- **Same Bitcoin prices, again.** 388 tries came before this, so a pass by luck is more likely than it looks.
- The filters come from a map made on the same years. Check 4 is the best protection against that, but ETH moves with Bitcoin.
- Betting against moves wins often and loses big when a move keeps running. The hard stop caps this, but gaps can jump it.
- Before 2021 the spread is assumed, not recorded.
- At 10 to 100 times the size, the entry right after a bar closes would slip first.
