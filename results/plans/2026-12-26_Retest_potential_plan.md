# Plan: retest the ideas marked as worth another try

26 December 2026, on Rudolph's request, written before any result. Six ideas, one frozen version each, no tuning.

**In plain words:** these pupils got a "could be something" on homework we had seen. Now each sits one exam it has never seen, with the same questions for everybody. Whoever fails is out. Nobody gets to practise again.

## What the better assessment is
- **Unseen prices only.** Older years or other countries, never scored for that idea.
- **Frozen rules,** copied from the version that earned the grade.
- **The strict bar for all,** the same as for the index dips on 26 December.
- **A range, not one number:** the average result with the range that holds 90% of 5,000 reshuffles of whole years.
- **Old years prove less than recent ones.** A pass on old years alone means "real once", so the later part of the exam is shown apart.

## The six
| | Idea, frozen version | Earned its grade on | Exam | Why it is worth it |
|---|---|---|---|---|
| R1 | US500 opening range: 30-minute box, first break until 11:30 New York, stop at the other side, out at 12:00 | December 2023 to 2025 | 2005 to 13 December 2023, minute prices | These prices weren't there when it was tested |
| R2 | Government bonds, own the last 3 trading days of the month, stop at 4 average days | US, October 1997 to 2025 | Other countries (UK, Germany, France, Italy, Japan, Canada, Switzerland) to March 2024, and the US from 1978 to September 1997 | Funds everywhere rebalance at month end, so it should work abroad too |
| R3 | Month-end laggard: with a gap of 2 points or more, own whichever of shares and bonds did worse, last 5 days | US, October 1997 to 2025 | UK, Germany, Japan, France, Switzerland to March 2024, and the US from 1982 to September 1997 | It had only 81 trades |
| R4 | Gold into the weekend: buy at Thursday's close, sell at Friday's close | June 2006 to 2025 | April 1975 to May 2006, daily prices | 31 years nobody here has looked at |
| R5 | Breakout after a quiet day: the smallest range of 7 days, out the same day | 2017 to 2025, six markets | The same four indices and gold, 2005 to April 2017 | We found older prices since |
| R6 | Share index above its 200-day average, otherwise cash | Nasdaq 1985 to 2025 | 10 other countries (UK, Germany, France, Spain, Netherlands, Switzerland, Sweden, Japan, Hong Kong, Korea), from their first futures price to March 2024 | The report of 23 December named other countries as its next test |

## Pass bar for R1 to R5: every line
1. Profit factor (won for every 1 lost) at least 1.2 after costs.
2. At least 150 trades. In R2 and R3 all countries of a month count as one trade.
3. Profitable in at least 75% of the years.
4. Worst drop 15R or less (R = the amount risked on one trade).
5. Better than 95% of random versions. R1: random entry time and side. R2 and R3: the same trade on other days of the month. R4: the same trade on another weekday. R5: random side.
6. Profit factor above 1.0 at double costs.
7. **Later part:** profit factor at least 1.1 in the last third of the exam's years.
8. R2 and R3 only: profit factor above 1.0 when bought and sold one day later. These files hold closing prices that are not all from the same minute.

## Pass bar for R6: every line
Equal money in every country that has prices, above cash. (1) At the same 20% worst drop at least 1.1 times the growth of holding the same mix. (2) Ahead of holding in at least two thirds of the countries. (3) Better pay for its risk than 95% of copies with the same trades moved in time. (4) Ahead in both halves of the years. (5) Still ahead at double costs.

## Costs, both ways together
R1 0.0146% of price (the Exness spread and slippage of the first test, as a share of price). R2 and R3 0.04%. R4 and R5 0.03%, no overnight fee. R6 0.05% each time it buys or sells. Older markets were dearer than this, so an old profit is flattered.

## What the result does
- **Pass:** Candidate for that idea, then Rudolph chooses if it gets a demo plan.
- **Miss:** Drop as an idea of its own. The locked teams of the paper race keep their players, because runners don't change.
- No second version, whatever the result. 6 settings are added to the tries count.

## Traps, written down first
- **R2 and R3 aren't fully unseen.** Round 30 traded shares against bonds at month end in the UK and Germany on 1997 to 2014, with another rule. So the years 2015 to March 2024 count as the cleanest.
- **R6:** trend rules were scored on several of these indices in the test of 28 markets, and the S&P 500 version failed in round 52. My expectation is a miss.
- **R4:** the exam ends each trade at the close of the New York gold market, a few hours before the original rule does.
- **R5:** a day that breaks both sides counts as a full loss, as in the first test.
- Six exams at once: with nothing real in them, the chance that one passes a 95% line by luck is about 1 in 4. That is why there are seven other lines.
- 2026 stays closed.

## Two questions without a pass bar (years already seen)
1. **What is left of the teams and the demo bot when the Bitcoin and ETH rules are replaced by simply owning the coin?** Same days, same worst drop, July 2020 to 2025.
2. **How likely is the best result by luck, given the number of tries?** The Bitcoin bot against random sides with the same exits, then corrected for the tries. And team C's pass on 2026: how often would at least one of four teams pass if none were better than the bot?

Run: `python backtests/retest_potential.py --test`, then `--exam`; `python research/retest_questions.py`

## Changed before the exams were run
- **R3's random comparison.** On made-up noise the first version "beat" 95% to 100% of random trades every time, so it was unfair: a month is only traded when the gap has grown large, so earlier days of that month are bad days by selection. Now the whole rule is run on months that end 5 to 15 trading days later. On 14 sets of noise it then beat 1% to 100%, spread out as it should be.
- **The first test of this idea (24 December) had the same flaw.** With the fair comparison its US result still beats 99% to 100%, so its grade doesn't change.
- Every exam also shows its result without the best five trades. That is information, not a line of the bar.
