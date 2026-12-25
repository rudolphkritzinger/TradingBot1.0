# Plan: search round 10, hold the strongest funds from one wide list

Written 25 December 2026, before any result was seen. Scripts: `backtests/fund_round10.py`, data `backtests/fund_data.py`.
Rudolph asked for a bot built around strong funds. There are 4 teams so far.

## In plain words
Which fund does best changes every decade, so we can't pick today's winner and test it on its own past. Instead, a rule looks at a wide list once a month, using only what was known then, and holds the few funds that rose most. If a fund did worse than cash, its share stays in cash.

## The rule
1. **List:** at each month end, the 100 most traded US funds of the past six months: sectors, countries, gold and other raw materials, bonds, styles, currencies. A fund needs a year of prices. Left out: borrowed money, bets on a fall, fear funds, single stocks, coins.
2. **Rank** by the rise above cash.
3. **Hold the strongest few.** Skip a fund that moves almost exactly (above 0.95) like one already picked, so that two gold funds don't fill two places.
4. **Trade** at the close of the next day. Sell what dropped out.

**24 versions:** rise over 3, 6 or 12 months, or the average of the three; hold 3, 5 or 10 funds; equal money, or less money in wilder funds.
**Costs:** 0.10% of every amount bought or sold, 0.20% in the double-cost test. Everything is counted above the cash rate, and the account may be at most twice its own size.

## Split
April 2006 to 2015 picks (2008 included). 2016 to 2025 checks once.

**Not all fresh:** rounds 4, 5, 7 and 8 tested relatives (strongest of three, sectors, countries, US industries). How the big funds did after 2015 is public knowledge. The mixed list has not been scored here before.

## Pass bar on old prices
| | Group 1: by itself | Group 2: a partner for the bot |
|---|---|---|
| Must | grow 1.1 times holding SPY and the Nasdaq fund at the same worst drop (20% at most), and 10% a year | earn at least 1.0 for the risk taken (gain divided by swings, a year) |
| Double costs | still ahead of holding | at least 0.7 |
| Neighbours | half or more ahead of holding | middle one at least 0.8 |
| Other | ahead in 80% of 1,000 reshuffled histories | moves with stocks at 0.60 or less |

At most 3 of group 1 and 2 of group 2 are locked, no two moving together above 0.80. Then 40 searches in which the order of the funds is random, to see whether picking the strongest adds anything.

## One check on 2016 to 2025
- **Group 1:** 1.1 times holding at the same drop, ahead at double costs, 90% of reshuffled histories, a profit in 8 of 10 years. It counts towards the 5 to 10 teams only if, from July 2018, it also grows 1.1 times the Bitcoin bot at the same drop and moves with it at 0.60 or less.
- **Group 2:** at least 0.7 for the risk taken (0.5 at double costs), 0.60 or less with stocks, 0.30 or less with the bot, a profit in 8 of 10 years, and half bot, half partner pays better for the risk than the bot alone. It does not count towards the 5 to 10.

Any miss is a miss.

## Traps
- **Funds that closed before November 2017 are missing from 2006 to 2015.** That flatters the old years somewhat. From 2016 closed funds are included as far as Alpaca lists them, but some are missing.
- A ticker can pass from a dead company to a new fund. The loader removes those it can detect; six were removed and 15 missed funds added by hand.
- Holding a month has **no hard stop**. Any bot built from this needs one, and that changes the results.
- Leaders can turn together. In March 2020 and 2009 such rules were hurt by the bounce.
- The fund list is US only. South Africans can hold such funds through a broker such as Interactive Brokers; each fund's availability is not confirmed.
- At 10 to 100 times the size: the 100 most traded funds are deep, so this scales better than most ideas here.
- 2026 stays locked.
