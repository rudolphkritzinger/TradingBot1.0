# Plan: search round 37, funds with built-in leverage that lose value over time

Written 26 December 2026, before any result was seen. Script: `backtests/leverage_round37.py`, data: `backtests/leverage_data.py`. Every number here is Claude's choice unless it links to a source.

## In plain words
A 3x fund moves three times as much as its index, every day anew. To stay at 3x it must buy after every rise and sell after every fall. In a market that goes up and down without getting anywhere, it bleeds. Most of these funds come in pairs: one for up, one for down. We borrow both, sell them, and buy them back later. Their moves cancel, and what they bleed is ours.

**Who pays us?** Day traders who hold these funds longer than a day. **What hurts?** A long march in one direction, and the fee for borrowing the funds.

Others have tried: [a study of the Nasdaq pair](https://quantpedia.com/shorting-leveraged-etfs-the-role-of-borrowing-costs-and-rebalancing-in-volatility-decay-strategies/) found that borrowing fees halved the yearly return, from 3.9% to 2.1%. [An older study](https://math.nyu.edu/inmemoriam/avellaneda/LETF_Dobi_Avellaneda_Sept2012.pdf) found several pairs that still paid after fees in 2009 to 2011, mostly silver, Brazil, China and property.

## The four players

| Player | Bets against | Main setting | Neighbours |
|---|---|---|---|
| Both | every pair, made equal again every few days | 5 days | 1; 21 |
| Wild | only the third of the pairs that swings most | 60 days | 20; 120 |
| Aimless | only the half that moved a lot without getting anywhere | 20 days | 10; 60 |
| Leaky | only the third whose two sides together lost most over the past year | 250 days | 125; 375 |

That is 12 versions. Wild, Aimless and Leaky are renewed every 5 days.

- **Pairs:** 71 pairs on shares, sectors, countries, metals, oil, gas, bonds and currencies, 30 to 34 of them in use at a time from 2010. No coin funds and no fear-index funds. Each fund must trade $1 million a day.
- **Decided at one close, traded at the next.** Calmer pairs get more money, at most 10% in one pair.
- **Costs, worked out before any result:** 4.8% to 6.7% a year for every dollar sold. That is 5% a year for borrowing, and 0.05% for every dollar traded. The older study found 1.5% to 8.8%, mostly 4% to 7%, so 5% is about the middle. Double costs means 10%.
- **No sizing up.** Brokers ask for security of about 90% of the value for a borrowed 3x fund (from memory), so I allow at most $1 sold for every $1 of our own.
- **No hard stop yet.** In a crash one pair can lose a lot in a day. A bot would need one, and a daily loss cap and a kill switch.

## Prices
- **Search:** July 2009 to 2016. Funds that closed before November 2017 are missing.
- **One check, only for a locked team:** 2017 to 2025, with closed funds. So 2018 and March 2020 are in it. 2026 is never downloaded.

## Pass bar
Teams of 1 to 4 players, at most 3 locked. Days without a bet count as zero and stay in the score.

**As a helper for the Bitcoin bot:** gain for the risk 1.0 or more, 0.7 at double costs, 0.8 for the middle neighbour, at most 0.30 alike with the S&P 500, a profit in 60% of the years.
**As a star:** gain for the risk 0.70, growth at least 1.1 times holding the S&P 500 at the same 20% worst drop, ahead at double costs too, and at least half the neighbours ahead.
**Both:** 0.5 or more with every trade one more day late. A team that picks pairs must also score 0.2 more than taking all pairs.

**The check, once.** A helper needs 0.7, and 0.5 at double costs, at most 0.30 alike with the S&P 500 and the Bitcoin bot, a better result for the bot beside it, a profit in 60% of the years, 0.35 one more day late, and for pickers more than taking all pairs. A star must grow 1.1 times holding, and beat it at double costs. A team that meets both bars sits both exams.

**Luck:** the same search is repeated 40 times with players that earn nothing.

## Traps
- **Borrowing is the whole question.** The real fee changes daily and jumps when many people want the same fund. Sometimes there is nothing to borrow, and the lender can ask a fund back at the worst moment.
- **It wins small and often, and loses big and seldom.** A steady line can hide that.
- **At 10 to 100 times the size,** the small pairs run out of shares to borrow first.
