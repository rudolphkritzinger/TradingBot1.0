# Switching the Bitcoin bot's risk profile

**In plain words:** same bot, bigger or smaller bets. You switch by loading a different settings file, like choosing Eco or Sport in a car.

> **DEMO ONLY.** The demo test stays on Safe. A bigger profile doesn't make a weak bot good, it only makes wins and losses bigger.

| | Safe | Balanced | Bold | Extra Bold | Extreme |
|---|---|---|---|---|---|
| File in `config/profiles/` | `BTC_trend.set` | `BTC_trend_balanced.set` | `BTC_trend_bold.set` | `BTC_trend_extra_bold.set` | `BTC_trend_extreme.set` |
| Risk per trade | 0.25% | 0.5% | 1% | 2% | 2.5% |
| Daily loss cap | 1% | 1.5% | 3% | 4% | 5% |
| Weekly loss cap | 3% | 2% | 4% | 8% | 10% |
| Kill switch (drop from the account's peak) | 12% | 20% | 30% | 50% | 60% |

Where the numbers come from, and how far each can fall: [the report](../results/2026-12-24_BTC_risk_profiles.md).
Extreme has its own report: [how far the risk can be pushed](../results/2026-12-24_BTC_risk_limits_sweep.md).

## How to switch

1. **Wait until no Bitcoin trade is open.** An open trade keeps its old size but would get the new profile's brakes.
2. Going **down** a profile (Bold to Safe, for example), first look at the drop from the peak in the bot's hourly `HEARTBEAT` line in the
   Experts tab. **If it is already bigger than the new profile's kill switch, the kill switch fires as soon as you load the file.**
3. Click the BTC chart, press **F7**, open **Inputs**, click **Load**, pick the file, click **OK**.
4. In the Experts tab, check the `risk settings` line shows the new numbers.

The bot remembers the account's peak and the kill switch when you switch. Loading a new file does not clear a kill switch that has fired.

## Bold, Extra Bold and Extreme need the newer bot

Version 0.2.0 refuses anything above 0.5% a trade. Version 0.2.3 accepts up to 2.5% on Bitcoin and still 0.5% on every other market.
Balanced works on every version. To install 0.2.3, copy the `mql5/` folders across and press **F7** in MetaEditor, then run `TB_SelfTest`
([steps](btc-trend-bot.md)). Recompiling restarts the running bot, so do it when no trade is open.

## Live account

Still blocked in the code until step 9 passes. The project doc then starts live at **0.125%** a trade for the first 50 trades, below every
profile.
