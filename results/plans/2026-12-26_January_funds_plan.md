# Plan: one check of owning small US funds every January

Written 26 December 2026, before 2017 to 2025 was opened. Rudolph agreed to this single check on 26 December 2026. Script: `backtests/closed_january.py`; prices, hedge and costs come from [round 31](../2026-12-26_Search_Round31.md).

## In plain words
In December people sell their losing investments to pay less tax. Some small funds get pushed below a fair price, like shops clearing stock before the year ends. In January the pushing stops and prices recover. We buy all of these funds in December and sell them at the end of January.

## The rule, fixed
- **What:** equal money in every US closed-end fund that trades at least $300,000 a day and has about a year of prices.
- **When:** one third of the money at 15, 10 and 5 weekdays before the end of the year. Everything is sold from 29 January.
- **Against:** index funds sold short in proportion, so that the market's own direction matters little.
- **Costs:** 0.10% per dollar traded for the funds, 0.02% for index funds, 0.5% a year for selling short. About two dollars traded a year per dollar.
- **The rest of the year** the money is idle and earns nothing here. Those days stay in the score.

## What the old years showed, July 2006 to 2016
Gain for the risk **0.90** ([numbers](../2026-12-26_January_funds_practice.json)), 0.79 at double costs. That is a bit more than the 0.80 of round 31, because that figure used less money in years with few losers. This rule is simpler and was written down before the check, but **it was found by looking at these same years**, so they prove nothing.

Starting in any other month scored between -0.51 and 0.03. The two winters around the 2008 crisis brought most of it.

## Pass bar for 2017 to 2025, once
As a helper for the Bitcoin bot, all of these:
1. gain for the risk 0.70 or more, and 0.50 at double costs;
2. 0.35 or more with every trade one day later;
3. at most 0.30 alike with the S&P 500 and with the Bitcoin bot;
4. the bot does better for its risk beside it than alone;
5. a profit in at least 60% of the years;
6. better than owning the same funds all year round;
7. better than the same trade started in at least 9 of the 11 other months.

If it also grows 1.1 times as fast as the S&P 500 above cash at the same 20% worst drop, at most three times the money, it counts as a star too. **Any miss of 1 to 7 drops it for good.** No refining round.

## Traps
- **Few winters.** Nine winters are nine bets, not 2,000 days. Even a pass earns "Potential" at most.
- **Costs are a guess,** and too low in a panic.
- **Selling index funds short** needs a broker such as Interactive Brokers.
- **At 10 to 100 times the size,** this breaks early: at $300,000 a day, one order should stay under about $10,000.
