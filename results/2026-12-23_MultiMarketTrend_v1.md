# Trend following across many markets v1 (2026-12-23)

**Verdict: FAIL, 0 of 6 versions. It paid well from 2000 to 2011 and has earned almost nothing since.** Prices after March 2024 were not used.
[Plan](plans/2026-12-23_MultiMarketTrend_v1_plan.md), committed before the run. Script: `research/multi_market/trend_v1.py`.
All numbers below: [`2026-12-23_MultiMarketTrend_v1.json`](2026-12-23_MultiMarketTrend_v1.json), unless another source is linked.

**In plain words:** we fished with 28 rods for 24 years. The first 12 years brought in good catches, above all in the 2008 crash. In the next 12 the fish mostly
stopped biting, and bait and boat costs ate what was left.

"Sharpe" = yearly return divided by how much it swings in a year. Higher is better; 0.5 was the bar. X = 18 markets a CFD broker typically offers. W = those plus
bonds and crops, 28 in all, which needs a futures broker.

## The six versions, 2000 to 2023, after costs
| Version | Trades | Profit factor | Sharpe, all years | 2000-2011 | **2012-2023** | A year at a 12% worst drop | Double costs, Sharpe | Beats random dates | Good years |
|---|---|---|---|---|---|---|---|---|---|
| Fast breakout, X | 1,575 | 1.26 | 0.40 | 0.64 | **0.11** | 2.1% | 0.33 | 95.5% | 18 of 24 |
| **Fast breakout, W** | 2,433 | 1.26 | 0.49 | 0.80 | **0.14** | 2.3% | 0.38 | 98.3% | 17 of 24 |
| Slow breakout, X | 989 | 1.23 | 0.25 | 0.63 | **-0.18** | 0.7% | 0.20 | 89.6% | 13 of 24 |
| Slow breakout, W | 1,505 | 1.34 | 0.44 | 0.76 | **0.07** | 1.5% | 0.37 | 96.9% | 15 of 24 |
| Momentum blend, X | 2,957 | 1.23 | 0.33 | 0.73 | **-0.13** | 0.9% | 0.24 | 95.2% | 17 of 24 |
| Momentum blend, W | 4,537 | 1.28 | 0.48 | 0.87 | **0.04** | 1.4% | 0.34 | 99.5% | 15 of 24 |
| *Needed* | *150* | *1.2* | *0.5* | | *0.3* | *4%* | *0.4* | *over 95%* | *15 of 24* |

## The pass bar for the best version (fast breakout, W)
| Check | Needed | Got | |
|---|---|---|---|
| 1. Profit factor | 1.2 on 150 trades | 1.26 on 2,433 | ok |
| 2. Worth the risk | 4% a year at a 12% worst drop | 2.3% | **miss** |
| 3. Still alive | Sharpe 0.5, and 0.3 since 2012 | 0.49 and 0.14 | **miss** |
| 4. Not luck | Beats 95% of 1,000 random dates | 98.3% | ok |
| 5. Spread out | 15 of 24 years up; no year or market over a third | 17 years; largest year 25%, largest market 12% | ok |
| 6. Double costs | Sharpe 0.4, still up since 2012 | 0.38, and barely up (0.01) | **miss** |
| 7. No single group | Sharpe 0.3 without any one group | Lowest 0.40 | ok |

All six versions miss checks 2, 3 and 6. All three versions on list X also miss check 7, and the slow breakout there misses 4 and 5 too.

## What we learned
1. **The edge was real, then faded.** Five of six versions beat 95% of random dates. But every version's Sharpe since 2012 is 0.14 or lower.
2. **More markets did help.** Adding bonds and crops raised the Sharpe ratio of all three signals. It did not rescue the last 12 years.
3. **A CFD broker with overnight fees kills it.** With 2.5% a year on open positions the best version falls to Sharpe 0.13 over all years and -0.29 since 2012.
   Rudolph's account is swap-free now, but this idea holds overnight all the time, which is what
   [Exness may withdraw it for](https://www.exness.com/blog/product/swaps-overnight-fees/).
4. **A few trades carry everything.** The best 5% of trades made 1.9 times the whole profit. About 60% of trades lose.
5. **It hardly moves with the BTC bot** (weekly correlation 0.08, 2018 to 2023) and slightly against the S&P 500 (-0.20). That would have made it a good partner, had it still earned something.
   The BTC side is booked by trade, not by open value, so its number is rough.
6. **Buying gains, not selling.** Nearly all profit came from longs: 263R against 13R for shorts (1R = 0.25% of the account).

## It doesn't fit a $25,000 account either
At 0.25% risk, one trade may lose $62.50. The smallest contract in our list with the smallest bet, the micro Canadian dollar, risks about $103, so it needs roughly $41,000.
Micro gold needs about $274,000, micro S&P 500 about $238,000 and coffee about $2.95 million (contract sizes from the data set's `instrumentconfig.csv`, end-of-2023 price swings,
4 daily moves to the stop). CFDs come in smaller sizes, but bring back the overnight-fee problem.

## Is the test fair?
- **Real funds say something similar, a bit better.** Their index made [5.3% a year since 2000 with a 21% worst drop](https://www.toptradersunplugged.com/trend-following-performance-report-december-2025/).
  Shrunk to a 12% drop that is about 3% a year. So **check 2 was strict: the real funds would miss it too.** Checks 3 and 6 fail without it.
- **2008 matches, 2022 doesn't.** 2008 was our best year (+16.8% at our size), as it was a great one for the funds. In 2022 the funds
  [made 27.4%](https://publishedresearch.cambridgeassociates.com/?p=19140) and we made 1.9%. Our bonds and currencies made money that year and our share indices lost some of it. Funds follow many more markets, interest rates above all.
  A larger list would probably look better than ours. It would also need a far larger account.
- **The funds have had a good 2026** ([14.4% to October](https://www.toptradersunplugged.com/trend-following-performance-report-october-2026/)), after
  [losing 20.4% from May 2024 to May 2025](https://publishedresearch.cambridgeassociates.com/?p=19140). Our data stops before both. One good year doesn't change a 12-year picture.
- A [2026 study](https://arxiv.org/abs/2607.01550) also finds that shorter-term trend following stopped paying reliably after about 2009, except in markets with a large minimum price step.

## What happens next
- By the plan: **the track closes, with no tuning.** Prices from April 2024 on stay unused for this idea.
- Someone who wants this exposure can buy a trend-following fund. That is an investment choice, not a bot.
- The BTC demo bot stays as it is.

## Limits
- Closing prices only: a stop hit during the day is filled at the next day's close.
- Each market gets the same risk. Real funds also shrink the whole portfolio when many markets move together. That was not tried.
- All 28 markets still trade today, a mild form of hindsight that flatters the result.
- Costs are today's, scaled to each year's price swings. Real costs before about 2005 were probably higher, so the good years are flattered.
- The momentum blend resizes only when its score changes, not every week. This was not spelled out in the plan.
- **Checked:** cutting prices off in mid-2012 leaves earlier positions unchanged (three markets, all signals), so nothing looks ahead. Made-up trending prices make money and made-up random ones don't.
  Trades add up to the daily results. The largest price jumps are real events (Brexit, the 2015 Swiss franc shock, March 2020), not data errors.
- Counting: 6 versions, counted apart from the 412 tries, because they are judged as whole accounts.
