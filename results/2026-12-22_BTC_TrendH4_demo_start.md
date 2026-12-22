# BTC trend bot: demo start and brake drills (2026-12-22)

**In plain words:** the bot was switched on on the practice (demo) account. Before that, every safety brake was
pulled once on purpose, and each one stopped or closed a trade the way it should. Now the real strategy runs.

Read off the MT5 Experts and Trade tabs on Rudolph's PC by Claude (screen read only; Rudolph did every click).
Server time is UTC+0; Johannesburg is UTC+2.

## Setup

| Item | Value |
|---|---|
| Account | Exness demo **492047911** (Exness-MT5Trial9), new demo opened 2026-12-20 after the old one (477958508) lost its server connection |
| Balance | $25,000 (topped up 2026-12-22 from $8,000) |
| Leverage | 1:100 (changed from 1:200 on 2026-12-22; the bot's guard refused to trade at 1:200) |
| Compile (2026-12-20) | `TB_SelfTest`, `BTC_TrendH4`, `US500_Skeleton`: 0 errors, 1 warning each (version string not in Market format, harmless) |
| Self-test (2026-12-20) | `44 passed, 0 failed`, `account is DEMO (bot will run)` |

## Brake drills (strategy = Plumbing drill)

| Time (server) | Brake | What happened | Result |
|---|---|---|---|
| 08:57 | Leverage guard | `GUARD BLOCK: account leverage 1:200 is above 1:100` | PASS |
| 09:02 | Bot's own Allow Algo Trading off | `ORDER FAIL ... 10027 auto trading disabled by client` (setup slip, fixed) | n/a |
| 09:04 | Plumbing | BUY 0.20 at 45,525.49, stop 45,219.09; risk $62.50 = 0.25% of $25,000; closed 09:14 at the drill's 10-min hold | PASS |
| 13:22 | News pause | `GUARD BLOCK: news pause: ADP Nonfarm Employment Change at 2026-12-22 13:15` | PASS |
| 13:47 | Daily loss cap (0.01%) | BUY 0.20 at 45,125.84 opened, then `closed BTCUSDm #3578904716 daily loss cap hit (0.15% >= 0.0%)` | PASS |
| 14:05 | Kill switch (0.01%) | BUY 0.20 at 45,301.28 opened, then `KILL SWITCH: equity 24980.63 is 0.14% below peak 25015.04`, `closed BTCUSDm #3578950761 kill switch is on` | PASS |
| 14:06 | Reset | Bot removed, `TB_KillSwitch` and `TB_PeakEquity` deleted (F3), reattached with `BTC_trend.set` | done |

Drill cost: day loss 0.24% of the account (from the guard status line), within the 1% daily cap.

## Real strategy started 2026-12-22 14:07 server time

- `strategy: BTC trend breakout H4 v1b (n20_k4_sma200)`, DEMO account
- `risk 0.25%, day cap 1.0%, week cap 3.0%, kill 12.0%, streak 4`
- `drop from peak 0.00% / 12.0% (peak 24981.17)`: kill switch reset
- First bar line: `new H4 bar 2026.12.22 12:00 20-bar high 47454.24, low 44405.06, ATR 824.66, SMA200 52417.89, last close 45219...`

Step 9 (demo forward test) Part A starts here. This file covers Part A item 5 (brake drills logged before start).
