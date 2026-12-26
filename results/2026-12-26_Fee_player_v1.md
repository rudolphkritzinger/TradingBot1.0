# The Bitcoin and ETH fee player by itself: passed, but the income is fading

26 December 2026. [Plan and pass bar](plans/2026-12-26_Fee_player_plan.md), written before the run · numbers: [full backtest](2026-12-26_Fee_player_v1.json), [unseen exam](2026-12-26_Fee_player_v1_exam.json) · script `backtests/fee_player_v1.py`

## In plain words
Owning Bitcoin and ETH and selling a contract on the same amount earned 10.5% a year on the money used, with a tiny worst drop. It passed all six lines. But most of that came in 2020 and 2021. In 2025 and 2026 it earned less than plain US Treasury bills.

## The pass bar
| Line | Needed | Got | |
|---|---|---|---|
| 1. Double costs | Makes money in both halves | 12.5% and 3.0% a year | Pass |
| 2. Beats US Treasury bills | In both halves | 16.0% against 1.1%, then 5.1% against 4.5% | Pass, narrowly in the second half |
| 3. Worst drop | At most 3% of the account | 1.4% | Pass |
| 4. Good years | 5 of 7 | 6 of 7 | Pass |
| 5. Neighbours | 7 of 9 | 9 of 9 | Pass |
| 6. Unseen exam, June to December 2019 | Makes money, drop at most 3% | +4.5% on the money used, drop 1.0% | Pass |

Halves: January 2020 to June 2023, and July 2023 to 23 November 2026. Growth is on the money used, which is 60% of the account.

## Year by year
| | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|---|
| Fee player | 21.2% | 35.9% | -0.9% | 6.3% | 11.1% | 2.6% | 0.6% |
| US Treasury bills | 0.4% | -0.1% | 1.4% | 5.0% | 5.2% | 4.2% | 3.7% |

2026 runs to 23 November; its Treasury bill figure is a yearly rate.

## How much to believe
- **The emergency exit never fired.** No pair lost 2%, not even in the crashes of March 2020 and November 2022. So the backtest shows it does no harm, not that it would save us. It has to be forced on the practice account.
- **The unseen exam is short:** 7 months, 10 trades, on another exchange (Deribit).
- **All other years were seen before,** in rounds 3 and 4 of the search. Prices are Binance's, not Bybit's.
- **An exchange failure isn't in the numbers.** Losing the money in the pair once would cost about 20 years of income at the second half's pace (100% / 5.1%).

## What was checked
- Worked out again with separate, daily code: 10.5% a year, and every year within 0.7 points.
- The first run was thrown away. The contract prices for 2026 were missing, and the pair wasn't brought back to its set size when prices rose. Both were mistakes in the script. The rules and the bar were not changed.

## What it means
**Grade stays Potential, and it may join the Bybit bot on the practice account.** It isn't a Candidate, because the income has shrunk to less than cash pays. It earns its place only on money that would otherwise sit idle at the exchange, next to the two trend bots.
