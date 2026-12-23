# Cost check: small and mid-size US stocks (2026-12-23)

**In plain words:** before testing an idea we check the toll. Smaller stocks charge a bigger toll on every trade, so only ideas
that hold on for a big move can afford them. No strategy was tested here and no returns were calculated.

## Real spreads, from recorded quotes

780 usable of 800 quotes asked for, five fixed days in 2025. One full spread is what a round trip costs before commission and slippage.
Size groups are by money traded per day, because Alpaca has no company values.

| Money traded a day | Median 10:30 | Mean 10:30 | Median 15:50 | Mean 15:50 |
|---|---|---|---|---|
| $0.3-1M | 1.33% | 1.70% | 0.86% | 1.19% |
| $1-5M | 0.47% | 0.82% | 0.33% | 0.46% |
| $5-20M | 0.31% | 0.48% | 0.17% | 0.23% |
| $20-100M | 0.22% | 0.31% | 0.11% | 0.17% |
| Over $100M | 0.11% | 0.13% | 0.06% | 0.07% |

- Trading near the close is roughly half the price of trading an hour after the open.
- **Opening range breakout on the day's busiest stocks:** at 09:36 the median spread is 0.57 of the paper's stop distance
  (10% of a normal day's range); a quarter of the stocks have a spread wider than the whole stop.
  Those stocks were picked with the full day's volume, so this measures cost only.

## How many signals the proposed test would have

Rule counted: first 252-day high in 60 days, price $5+, $2M-$100M traded a day, 2017-2025.

| | Small/mid ($2-100M a day) | Large (over $100M a day) |
|---|---|---|
| Stocks on the list on an average day | 2,273 | 593 |
| Signals, 2017-2025 | 14,358 | 3,864 |
| Fewest / most in a year | 855 (2022) / 2,355 (2017) | 257 (2022) / 548 (2021) |
| Median signals a day | 5 | 1 |
| Median first stop distance (10 daily ranges) | 23.6% | 19.6% |

So there are plenty of trades, far more than a 25-place portfolio can take: which ones it gets is partly luck, and the test has to measure that.

## Expected move against cost

The published version averaged 0.50 times its first risk per trade, before costs
([AAII summary](https://www.aaii.com/investor-update/article/277265-all-time-high-trend-strategies-are-not-without-costs-and-risks)).
On a 23.6% stop that would be about 11.8% a trade, against a planned cost of 0.5-1.0% a round trip. That is 12 to 24 times the cost.
It is an estimate that borrows the paper's average for different stocks, not a result.

Code: [spread_check.py](../research/stock_picker/spread_check.py), [signal_count.py](../research/stock_picker/signal_count.py).
Quotes: [csv](2026-12-23_SmallMid_cost_check.csv).
