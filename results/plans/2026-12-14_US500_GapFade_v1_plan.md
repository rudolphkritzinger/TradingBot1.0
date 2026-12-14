# US500 gap fade v1: plan (written before any results)

Written 2026-12-14, committed before the backtest was run. Approved by Rudolph ("go ahead with the gap fade test").

## Hypothesis
When the US500 opens well away from the previous 16:00 New York close, part of that overnight
move is taken back once the full market trades. Fading the gap (selling gaps up, buying gaps down)
from 9:45 New York pays more than it costs.

What would prove it wrong: gaps keep running in the gap direction, or fill too rarely to cover costs.

## Rules
- Previous close = 16:00 NY close of the previous full session (must be the previous business day).
- Gap = 9:30 NY open minus previous close, measured in ATR (average 9:30-16:00 range of the previous 20 sessions).
- No entry before 9:45 NY (confirmed risk rule). Skip if the gap already filled before entry.
- One trade per day, flat by 12:00 NY. 0.25% risk per trade, hard stop on every trade.
- Costs: 0.60 points round trip + 0.10 slippage per side. Stop checked first on every bar.

## Grid: 24 settings (3 x 2 x 2 x 2)
| Rule | Options | Why |
|---|---|---|
| Gap size | 0.10 / 0.25 / 0.40 x ATR | From gap sizes only (no profits looked at): keeps ~3 in 4, ~1 in 2, ~1 in 3 of days |
| Entry | 9:45 market / wait for a bar closing back past the 9:30 open (by 10:30) | Does waiting for the fade to start help? |
| Target | full fill (previous close) / half fill | Gaps often fill only partly |
| Stop | beyond the 9:30-to-entry extreme / fixed 0.25 ATR (both at least 0.10 ATR) | Structure stop vs plain distance |

Fixed (not varied): time exit 12:00 NY, max 1 trade a day. Entry "at the open" is NOT tested: it breaks the confirmed skip-first-15-minutes rule.

## Pass bar (all must be true)
1. Profit factor 1.3+ after costs (raised from ORB's 1.2: tries 25-48 across strategies; 1.3 is also the doc's default step 6 bar)
2. 150+ trades
3. Profitable in 2024 and in 2025 separately
4. Worst drawdown 15R or less
5. Better than 95% of 200 random-entry runs (same days, coin-flip side, random entry 9:45-10:30, same stop/target distances)
6. Profit factor 1.0+ with double spread and slippage
7. At least half of its one-step neighbours have profit factor 1.1+
8. Later, once only, on frozen settings: 2026 profitable with profit factor 1.1+

If none pass: log it as failed and do not add variations.

## Data
Build period Dec 2023 to Dec 2025 only. 2026 is not loaded into the test at all.
