# Data check: free US stock prices for the stock picker (2026-12-23)

| Source | Failed stocks included? | Verdict |
|---|---|---|
| Quandl WIKI | Only from April 2014 | Checked in full below. Not enough alone |
| Stooq | No, in a 5-stock check | Not usable for a fair test |
| Alpaca, free plan | Yes, from 2016 | **Checked and used for Test 1** ([result](../results/2026-12-23_StockPicker_Test1.md)) |

## Quandl WIKI

**Verdict: not good enough to pass or fail Test 1.** It contains no failed or departed stock before April 2014, so a
2005-2025 test on it would be biased. Only April 2014 to March 2018 is usable, about four years. No strategy test was run.

In plain words: up to 2014 the archive is like a school photo with everyone who dropped out already cut out.

Script: [research/wiki_data_check.py](../research/wiki_data_check.py). File: `WIKI_PRICES.csv`, 1.8 GB, from
[Kaggle](https://www.kaggle.com/datasets/marketneutral/quandl-wiki-prices-us-equites) (a third-party copy; licence not
confirmed, so private research only, and the file is not in the repo).

| Check | Result |
|---|---|
| Size | 15.4 million daily rows, 3,199 stocks, 1962 to 2018-03-27 |
| Stocks that left the market in the archive | 728, and **the first one left on 2014-04-01** (includes takeovers and ticker changes) |
| Left per year, 1998-2013 | 0 every year |
| Left per year, 2014 / 2015 / 2016 / 2017 | 102 / 194 / 216 / 193 |
| New listings per year, 2015-2017 | 10 to 12, against 49 to 160 in 1998-2013, so recent IPOs are mostly missing |
| Price errors since 1998 | 260 closes or opens outside the day's range and 554 rows with a missing price, out of 12.2 million: clean |
| Tradable list (Test 1 limits: $3+, $5M+ a day, ADR 3.5%+) | about 240 to 440 stocks a month in 2014-2017 |

### What it can and cannot do

- **Cannot** run the approved Test 1: that needs 21 years with failed stocks included.
- **Can** give a rough first look over April 2014 to December 2017 (45 months). That is too short to pass the bar. If the
  picks' monthly lead swings by about 5% (an assumption), they would need to win by about 1.5% a month to rule out luck.
- **Years before 2014 don't work as a one-way filter either.** Survivor-only data can hurt the picker as well as help it:
  beaten-down stocks that stayed in the data are the ones that recovered, which flatters the random picks. So neither a
  pass nor a fail there means much. The same goes for any source without failed stocks, such as Stooq.

## Stooq

Looked up five stocks that left the market in 2022-2024 on stooq.com: Twitter (TWTR), Silicon Valley Bank (SIVB), First
Republic (FRC), Activision (ATVI) and Splunk (SPLK). All five came back as "does not exist in the database", while Apple
(AAPL) loaded normally. The bulk file was not downloaded: it sits behind a captcha, and I assume it matches the
website.

## Alpaca (what the documents said before we checked)

- The [free plan](https://docs.alpaca.markets/us/docs/about-market-data-api) covers US stocks since 2016, 200 requests a minute.
- Another project [reports prices for 4,176 stocks that stopped trading](https://github.com/nick-fournier/portfolio-lab/pull/14) from it.
- **Must be checked first:** whether an email-only practice account gets prices from all exchanges or only from the small
  IEX exchange. IEX-only volume would break the $5M-a-day limit.
