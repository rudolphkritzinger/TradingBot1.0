# backtests/

Python backtest scripts, one per strategy idea, e.g. `us500_orb_backtest.py`.

Rules every script must follow:
- Read data from `../data/` and never change the raw file.
- Include spread, slippage and swap/overnight costs. A test without costs doesn't count.
- Only use information available at the moment of the trade (no look-ahead).
- Keep an out-of-sample period untouched until the final check.
- Save a summary to `../results/`.
- Write the standard results file with `results_format.write_results()` so the results dashboard shows the test.
