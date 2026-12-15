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

## Results dashboard (compare tests visually)

Every backtest also writes one **standard results file** to `runs/<test_id>.json`
(format and helper: `backtests/results_format.py`). It holds the pass bar, data, costs,
and every trade of every variation, failures included.

- `holdout_log.json` lists every use of the 2026 hold-out, formal or not. Hold-out results never go in `runs/`.
- `dashboard/build_dashboard.py` checks all files and bakes them into `dashboard/index.html`
  (equity curves, drawdowns, profit per year, a sortable table of every variation, pass bars, hold-out log).
  Open it in a browser; Claude republishes the online copy after each new test.

Adding a test: in the backtest script call `write_results(...)`, run it, then
`python results/dashboard/build_dashboard.py`.

### Dashboard v2 (2026-12-15)
`build_dashboard.py` now writes a light `index.html` (every setting's numbers + one point per week)
and `dashboard/trades/<test>.json` (full trade lists, loaded only when you press Trades; git-ignored,
rebuilt from `runs/`). Plain-English test names, timeline order, re-checks and the current candidate
live in `dashboard/notes.json`: add one line there for each new test.
