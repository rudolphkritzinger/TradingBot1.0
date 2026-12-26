# Plan: search round 43, lend dollars to people who buy coins with borrowed money

Written 26 December 2026, before any result was seen. Script: `backtests/lending_round43.py`. Every number is Claude's choice unless it links to a source.

## In plain words
Some traders on the Bitfinex exchange borrow dollars to buy more coins than they can pay for. Other customers lend them those dollars and get interest, day by day, like a small bank. We test being that bank. We don't guess where any price goes. The danger is the exchange itself, so we charge for that.

## The three players

| Player | What it does | Main setting | Neighbours |
|---|---|---|---|
| Short | lends for 2 days at a time, always | - | - |
| Long | lends for 30 days, one thirtieth of the money every day | - | - |
| Picky | 2-day loans, only while they pay more than some % a year, otherwise US treasury bills | 10% | 7%; 15% |

That is 5 versions.

- **Rate:** the lower of a day's first and last loan, earned from the next day.
- **The exchange keeps 15%** of the interest ([fees](https://bitfinex.com/fees)).
- **10% of the money** always waits between loans.
- **A charge of 5% a year for the exchange failing.** In August 2016 every customer lost 36% ([Wikipedia](https://en.wikipedia.org/wiki/Bitfinex)). Once in ten years would be 3.6% a year. I take more, because other lenders disappeared completely.
- **Everything is measured above treasury bills,** since idle dollars can earn that without this risk.

## Prices
- Daily rates from Bitfinex itself, from 31 July 2016. **The hack was on 2 August 2016, so it falls inside the test.**
- **Search on two stretches:** August 2016 to 2019, and 2020 to 2022. **One check:** 2023 to 2025. No lending rate was ever looked at in this project. The teams already earn the related futures fees, so this is a cousin, not a stranger. **2026 was not downloaded.**

## Pass bar
**On both old stretches:** at least 3% a year above treasury bills after all charges; still above zero with 20% of the money waiting and a 10% charge; a gain in 60% of the years. On the first stretch it must also end above treasury bills **with the real 36% loss** in place of the yearly charge, without counting that customers were repaid by April 2017.

**The check, once:** at least 2% a year above treasury bills, still above zero on the harsher terms, a gain in 60% of the years.

**What a pass would mean:** a use for idle dollars beside the bots, graded Potential. **It can't count as one of the 5 to 10 teams,** because lending can't be scaled up to a 20% worst drop.

## Traps
- **The steady line hides the risk.** Such a business looks perfect until the day it's gone. No gain-for-risk figure is used here for that reason.
- **A stop doesn't help** if the exchange closes. Only a small amount per exchange does.
- **Platform:** South Africans seem to be allowed on the main exchange but not on its futures ([overview](https://www.datawallet.com/crypto/bitfinex-supported-and-restricted-countries)). This needs checking with Bitfinex before any money.
- **At 10 to 100 times the size:** a few hundred thousand dollars is small beside the loans made each day.
