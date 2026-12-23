# Test 1 plan, version 2: stock picker vs random stocks, on free data

**Status: draft, waiting for Rudolph's approval. Nothing has run.** It replaces the data and the test years of the
[approved version 1](2026-12-23_StockPicker_Test1_plan.md), because QuantConnect asks for a payment card before any backtest.
Why this data: [free-stock-data-check.md](../../docs/free-stock-data-check.md).

## Pass bar (fixed before the test; all must hold, July 2016 to December 2025, after costs)

1. Picker's total return beats at least 95% of 1,000 random portfolios built the same way. *(unchanged)*
2. Average monthly lead over the whole tradable list has a t-statistic of 2 or more. *(unchanged)*
3. Beats the tradable list in at least 7 of 10 calendar years (2016 is a half year), and no single year supplies more than
   half of the total lead. *(was 14 of 21, the same two-thirds share rounded up)*
4. Worst drop no more than 1.5 x the tradable list's worst drop. *(unchanged)*

2026 stays locked: it is not downloaded until this passes.

## What changes from version 1

| | Version 1 | Version 2 |
|---|---|---|
| Data | QuantConnect | Alpaca free plan, daily bars since 2016 |
| Years | 2005-2025 (21) | July 2016 to 2025 (9.5); the first six months feed the 6-month gain |
| Hard markets covered | 2008, 2020, 2022 | 2020 and 2022 only |
| Who runs it | Pasted into a website | Claude, in Python |
| Versions tested | A, B, C, D | A, B, C. D (industry groups) waits, as this data has no industry labels |

Tradable list, monthly timing, random baseline, costs and the rules of A, B and C are as in version 1.

## Data gate (before the test; no returns of the picks are looked at)

- Twitter, Silicon Valley Bank, First Republic, Activision and Splunk are all present up to their last trading day.
- Stocks leave the data in every year from 2016, at a rate close to WIKI's 6-7% a year.
- Volumes cover all exchanges: for 2016-2017, prices and volumes match the WIKI archive.
- If the gate fails, the test does not run and Rudolph gets the choice again: QuantConnect with a card, or Norgate.

## Watch out

- 9.5 years is about half the evidence of version 1, so a real but small edge can fail the bar.
- Known gap: a stock that collapses after leaving the exchange may lose more than its last listed price shows.
- WIKI (April 2014 to mid 2016) is run as an extra look only. It does not count toward the bar.
- Tries: 3 (A, B, C) instead of 4.

## Approved, and details fixed before the run (2026-12-23)

Rudolph went ahead with this plan by opening the Alpaca account and saving its key. Data gate: **passed**
([check_alpaca.py](../../research/stock_picker/check_alpaca.py)). Fixed in the code before any picker result was seen:

- 114 holding months, first bought 1 July 2016, last sold at the close of 31 Dec 2025.
- Ranking: number of windows (21/63/126 days) in the top 2% of all US stocks, ties broken by average rank. Top 20, 5% of the
  money each; empty places stay in cash.
- Costs: 0.3% round trip at $50M+ a day rising to 0.5% at $5M, plus $0.005 a share each way. Everyone pays a full round trip
  every month, the list and the random portfolios too.
- Clean score: eight features at 12.5 points; a feature with several parts gives an equal share per part met. The "pause" is the
  last 20 days. Rudolph's blind check of the score on 200 charts has **not** been done, so C tests the rule, not his eye.
- Worst drop is measured on month-end values.
- A stock that stops trading counts at its last price. This flatters real collapses (Silicon Valley Bank last traded at $106).
