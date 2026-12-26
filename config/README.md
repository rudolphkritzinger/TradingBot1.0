# config/

`profiles/` holds one MT5 settings file (`.set`) per market. Same bot core,
different numbers per market.

| File | Market | Status |
|---|---|---|
| `US500_risk.set` | S&P 500 (Exness US500) | Risk values confirmed 2026-12-14. Demo only. |
| `BTC_trend.set` | Bitcoin (Exness BTCUSDm), BTC trend breakout H4 bot | Confirmed risk values; strategy settings frozen from v1b. Demo only. |
| `BTC_trend_balanced.set` | Bitcoin, same bot | Balanced: 0.5% a trade. Demo only. [How to switch](../docs/btc-risk-profiles.md) |
| `BTC_trend_bold.set` | Bitcoin, same bot | Bold: 1% a trade. Demo only. Needs bot version 0.2.1 or newer |
| `BTC_trend_extra_bold.set` | Bitcoin, same bot | Extra Bold: 2% a trade, can halve the account. Demo only. Needs bot version 0.2.2 or newer |
| `BTC_trend_extreme.set` | Bitcoin, same bot | Extreme: 2.5% a trade, the highest that passed the risk sweep. Demo only. Needs bot version 0.2.3 |
| `ETH_trend.set` | Ethereum (Exness ETHUSDm), ETH trend breakout H4 bot | Same rules and risk values as Bitcoin, on its own demo account. Demo only. |
| `TeamC.set` | Bitcoin and ETH on one account, team C demo bot | Same rules and risk values; both coins may be open at once. Demo only. [Guide](../docs/team-c-bot.md) |
| USOIL | | Parked |

Lines starting with `;` are comments; MT5 ignores them.

Never put your Exness login, password or server here.
