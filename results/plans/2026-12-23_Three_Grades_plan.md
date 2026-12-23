# Three grades for research ideas (definitions, fixed before past tests were graded)

Written 2026-12-23. Rudolph asked whether the pass bar was too strict for a first look (18:07 UTC) and agreed to three grades (18:14 UTC).
Agreed: the three grades, what each means, and one round of refining. **Chosen by Claude: every number below.**

**In plain words:** a first look now asks "is this worth a second look?" The strict bar is kept for the last step before demo.

## Drop
Anything that is not Potential or Candidate. That includes an idea that makes money but beats fewer than 80% of random versions.

## Potential
One version of the idea must meet all four:
1. **Makes money after costs:** profit factor above 1.0 (whole-account tests: total return above zero), at the costs of the test's main case.
2. **Beats most random versions:** better than **at least 80%** of the random runs that the test's own plan describes. No random comparison = no grade until there is one.
3. **Not one lucky setting:** at least **half of its neighbours** (one choice different, one step away) also make money after costs. Skipped if there is only one version.
4. **Enough trades to say anything:** **30 or more**. Whole-account tests are exempt: they are judged on the random comparison.

The version that leads is the one with the best middle score of itself and its neighbours, not the best score.
Each Potential idea gets its weakness written down and **one** round of refining, with a reason for each change written before the run.
The count of rounds starts today.

## Candidate
The strict bar, met **on prices the version was not refined on**:
- Profit factor 1.2+, 150+ trades, worst drop 15R or less, better than 95% of random runs, and better than always-long where that check applies.
  A test whose plan replaced the fixed bar keeps its own bar.
- **Profitable years:** tests of up to 3 years, every year. Tests of 4 years or more, at least **three quarters of the years, rounded up** (4 of 5, 6 of 8, 7 of 9, 18 of 24).
  A part-year counts if it holds 6 months or more.
- The once-only 2026 check stays as it is: profitable, profit factor 1.1+.

**Prices it was not refined on** = dates or markets that nobody had used to pick or change this version. Picking the best of several versions counts as refining.
Year-by-year blind picking (choose on older years, trade the next) counts only if the list of versions was written before anyone saw results on those prices.

**After the one round:** pass = Candidate. Miss = Drop, with no second round. If there are too few unseen prices to judge, it waits as Potential.
A version that already failed a check on unseen prices is a Drop.

## Why these numbers
- **80%:** 50% is a coin flip and 95% is the final bar. At 80%, one worthless setting in five still gets through, and more when many are tried. That is the price of a softer first look, and why the last step stays strict.
- **Three quarters of the years:** a coin-flip strategy makes money in both of 2 years 25% of the time, but in 6 or more of 8 years only 14% of the time. So the rule for long tests is still harder to pass by luck than the two-year rule it was written as.
- **30 trades:** the same smallest number the demo test uses.

## Honest limits
- Claude had already seen the headline results of several past tests (including the gap fade: profit factor 1.42, better than 90% of random) in the project notes. The numbers were fixed before the results files were opened for grading, but not blind.
- Grading adds no new price tests and no tries.
- Unchanged: the demo pass bar for the BTC trend bot, all risk limits, and the hard block on the live account.
