# results/

Short summaries of every backtest and forward test, **including the ones that failed**.
One file per test, named `YYYY-MM-DD_market_strategy_test.md`, for example
`2026-12-20_US500_ORB_backtest.md`.

Each summary should say:
1. The pass/fail bar, written **before** the test ran.
2. Data used (file name from `docs/data-log.md`), spread, slippage and swap assumptions.
3. The numbers: trades, win rate, average win/loss, profit factor, max drawdown.
4. Pass or fail, and what we decided next.

Big MT5 HTML reports are ignored by git; keep them on your PC.
The project doc's results log stays the source of truth; these files hold the detail.
