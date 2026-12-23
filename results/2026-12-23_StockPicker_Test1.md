# Test 1 result: Qullamaggie-style stock picker vs random stocks

**Failed. None of the three versions passed, and version A (which had to pass for the idea to live) failed all four rules.**
July 2016 to December 2025, 114 months, after costs. 2026 was not downloaded.
Plan and pass bar, fixed first: [version 2](plans/2026-12-23_StockPicker_Test1_v2_plan.md).

A = 20 strongest stocks by 1, 3 and 6-month gain. B = A resting quietly. C = B with a clean-chart score of 70+.

| | A | B | C | Whole list |
|---|---|---|---|---|
| Average picks a month | 20.0 | 3.7 | 0.6 | all |
| Total return | -90.2% | -1.3% | -9.9% | -9.9% |
| Typical (median) random portfolio | -19.6% | -3.8% | -2.4% |  |
| Random portfolios beaten (needs 95%) | 0.0% | 55.2% | 14.0% |  |
| t-statistic of monthly lead (needs 2) | -0.66 | -0.32 | -0.44 |  |
| Years ahead of the list (needs 7 of 10) | 2 | 3 | 3 |  |
| Worst drop (limit 1.5x the list = 91.7%) | 97.5% | 34.9% | 14.5% | 61.1% |
| **Pass?** | **Fail** | **Fail** | **Fail** |  |

For context: IWM (small companies) 143.0%, QQQ (Nasdaq-100) 511.9%, dividends included, no costs.

Why the whole list (-9.9%) trails IWM so badly: before costs the list made 50.6%. Paying a full round trip on every stock every
month (about 0.45% a month) took the rest. The remaining gap is what the list holds: only jumpy stocks (3.5%+ a day), all in equal
amounts, while IWM holds calmer companies too and gives bigger ones more weight. Costs hit the picker, the random portfolios and the
list in the same way, so they do not decide the race.

## By year

| Year | A | B | C | Whole list |
|---|---|---|---|---|
| 2016 | -5.6% | -0.2% | -0.4% | 13.0% |
| 2017 | 5.3% | 9.9% | 1.9% | 11.3% |
| 2018 | -19.2% | 3.0% | 1.3% | -22.1% |
| 2019 | -0.7% | 1.3% | -1.5% | 18.6% |
| 2020 | 47.5% | 5.9% | -0.1% | 19.6% |
| 2021 | -34.8% | -9.6% | -1.1% | -8.8% |
| 2022 | -45.3% | -8.9% | -3.7% | -35.6% |
| 2023 | -61.9% | -4.4% | -3.8% | 1.5% |
| 2024 | -28.9% | -14.1% | -2.3% | 2.5% |
| 2025 | -13.5% | 20.2% | -0.5% | 6.2% |

2016 is July to December.

## What it means

- The strongest stocks did worse than every one of the 1,000 random portfolios. The typical A pick lost 3.8% in its month. The
  best (QMMM, September 2025) gained over 2,300% and A still lost 90%.
- The largest losers include stocks that had just spiked: GME and KOSS after January 2021, and several tiny listings in 2023-2025.
- B and C held about 4 and 0.6 stocks a month and were mostly in cash, so they are weak evidence either way.

## What it does not mean

- Entries, stops and exits were left out on purpose, so this says nothing about Qullamaggie's own results.
- C used the clean-chart rule before Rudolph's blind check of 200 charts, so it tests the rule, not his eye.

## Data

- Alpaca daily bars, 21,135 tickers. Its asset list leaves out many dead stocks (Twitter, for one), so every 1-4 letter ticker was tried.
- Gate passed: 5 of 5 known departed stocks present; 3.2% to 6.1% of liquid stocks left each year; 99.8% of WIKI's liquid stocks
  present in 2016-2017; 99.9% of closes within 0.5%.
- Two gate changes after its first run, before any result: tickers without a name were being skipped, and the upper volume limit
  went from 1.05 to 1.15 because Alpaca shows 6.8% more volume than WIKI.
- 51 wrong split records ignored and 501 missing ones repaired; 14 spin-offs and pay-outs fixed from a hand-read list. These
  hand choices are in [panel.py](../research/stock_picker/panel.py).
- Weak spots: about 1,480 dead tickers have no name, so a few dead funds may remain. A collapsed stock counts at its last price,
  which flatters every portfolio.

Files: [numbers](2026-12-23_StockPicker_Test1.json), [every pick](2026-12-23_StockPicker_Test1_picks.csv),
[code](../research/stock_picker/). These 3 versions are not in the dashboard, which only holds tests measured in R per trade.
