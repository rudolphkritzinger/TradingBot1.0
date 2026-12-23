# Stock trend v1: new highs with a wide trailing stop (2026-12-23)

**Failed. None of the three versions passed.** All made money after costs, but less than simply holding a small-company fund, and less than
buying random stocks with the same stops. 2017 to 2025. The locked 2026 prices were not downloaded.
Plan and pass bar, fixed first: [plan](plans/2026-12-23_StockTrend_v1_plan.md).

**In plain words:** the safety line worked, the shopping list didn't. A stock at a new high was no better a buy than any other stock on the list.

A = plain. B = only buys while small companies are rising. C = skips the jumpiest fifth. L = large stocks, comparison only.

| Median of 1,000 accounts | A | B | C | L | IWM fund |
|---|---|---|---|---|---|
| Total return | 68.6% | 65.3% | **87.6%** | 92.1% | **104.7%** |
| Growth a year | 6.0% | 5.7% | 7.2% | 7.5% | 8.3% |
| Worst drop | 37.1% | 36.0% | 32.2% | 25.9% | 41.3% |
| Profit factor | 1.41 | 1.45 | 1.56 | 1.77 | |
| Trades | 354 | 292 | 347 | 312 | |
| Profitable years of 9 | 7 | 6 | 7 | 6 | 7 |
| Share of profit from the best year | 43% | 52% | 39% | 45% | |
| Unlucky / lucky quarter of accounts | 50% / 90% | 46% / 87% | 68% / 106% | 80% / 106% | |
| Accounts that beat IWM | 13% | 11% | 27% | 26% | |
| Median random account, same stops | 127% | 45% | 130% | 144% | |
| Needed to beat 95% of random | 258% | 125% | 221% | 245% | |
| At double costs | 54% | 52% | 68% | 84% | |

## Against the pass bar

| Line | A | B | C | L |
|---|---|---|---|---|
| Profit factor 1.2+, 150+ trades | Pass | Pass | Pass | Pass |
| Beats IWM | **Fail** | **Fail** | **Fail** | **Fail** |
| Beats 95% of random accounts | **Fail** (11%) | **Fail** (69%) | **Fail** (17%) | **Fail** (12%) |
| Drop no deeper than IWM | Pass | Pass | Pass | Pass |
| 6 of 9 years, no year over half | Pass | **Fail** | Pass | Pass |
| Beats IWM at double costs | **Fail** | **Fail** | **Fail** | **Fail** |

## Median return by year

| Year | A | B | C | L | IWM |
|---|---|---|---|---|---|
| 2017 | 15.8% | 15.9% | 16.0% | 15.6% | 14.6% |
| 2018 | -13.3% | -10.3% | -10.1% | -11.6% | -11.1% |
| 2019 | 16.2% | 14.2% | 18.4% | 25.2% | 25.4% |
| 2020 | 19.8% | 20.4% | 25.0% | 32.1% | 20.2% |
| 2021 | 10.6% | 17.4% | 10.7% | 12.7% | 14.3% |
| 2022 | -17.8% | -21.9% | -16.3% | -13.8% | -20.5% |
| 2023 | 3.4% | 3.6% | 1.4% | 6.2% | 16.8% |
| 2024 | 12.7% | 18.7% | 16.7% | 11.6% | 11.4% |
| 2025 | 12.6% | 2.0% | 10.1% | -1.5% | 12.7% |

## Why it failed

- **New highs add almost nothing.** Before costs, every signal averaged +4.9%. The whole list, bought on the same days with the same stop, averaged +3.8%.
  The published study suggested about 11.8% ([cost check](2026-12-23_SmallMid_cost_check.md)), so the real gain was less than half the estimate.
- **After a crash it buys the wrong stocks.** The March 2020 crash emptied the accounts. Stocks at new highs then were the calm ones, up 26.7% on average.
  Random stocks bought in the same two months, mostly beaten down, gained 66.5%. Leaving out all of 2020, the accounts' trades still made less than
  the list on the same days (3.1% against 3.9%), so 2020 widened the gap but did not create it.
- **A few winners carry everything.** In the middle account of A, the best 7% of trades made 2.1 times the total profit; all others together lost money.
- **Costs were not the killer.** Without any costs A would have made about 85%, still behind IWM.
- **Small companies added nothing.** The large-stock comparison did slightly better with a shallower drop.
- **Shrunk to our 12% kill switch**, A would have grown about 2.2% a year and C 2.6%.

A real momentum fund did far better over the same years: XMMO, which holds dozens of mid-size stocks, made 374% (18.9% a year, worst drop 36.7%; Alpaca prices,
dividends included). We picked that fund knowing it had done well, so it is a yardstick, not proof.

## What it does not mean

- It does not show that trailing stops are bad: the random accounts with the same stops did better than IWM (127% against 105%). That line is a finding made after the
  fact and leans on buying right after the 2020 crash. It is not a strategy to run.
- It says nothing about the Bitcoin bot, which is unchanged.

## Checks

- 300 trades were worked out again with separate pandas code and matched; one account of 340 trades was rebuilt from its trade log and matched.
- Counting stocks that stopped trading without a takeover on record as 30% losers lowers A to 40%. Shell companies are 0.1% of signals by name, and 1% of signals are nearly
  motionless stocks.
- The biggest winner is GameStop (51 times the money, August 2020 to January 2021), a real move. Capping every gain at three times the money barely changes A (68%) and
  lowers random to 115%, so the verdict doesn't depend on freak winners.
- The same years were used by the failed [stock picker](2026-12-23_StockPicker_Test1.md), so this was not a fresh look. A fail on reused prices is still a fail.

**By plan the track closes: no tuning on these prices.** 4 versions counted, apart from the 412, because they compare whole accounts.

Files: [numbers](2026-12-23_StockTrend_v1.json), [code](../research/stock_picker/stock_trend_v1.py), [diagnosis](../research/stock_picker/stock_trend_v1_diagnosis.py).
