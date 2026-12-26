# Plan: search round 32, companies that are mostly a pile of cash

Written 26 December 2026, before any result was seen. Script: `backtests/shell_round32.py`, data: `backtests/shell_data.py`. Every number here is Claude's choice unless it links to a source.

## In plain words
A blank-cheque company (SPAC) collects about $10 a share, locks it up in government bills, and has a year or two to buy a business. If it finds none, holders get their cash back. So a share that sells for less than its cash is like a banknote sold at a discount, with a free lottery ticket stapled to it: if the company announces an exciting deal, the share can jump.

Why it could work: many buyers find these companies boring, and the first investors want to sell early to free up their money. The return doesn't need Bitcoin, or a rising market.

## The four players

| Player | Buys | Main setting | Two neighbours |
|---|---|---|---|
| Floor | 0.5% or more below its cash, in the first year; sold 1% above it | 0.5% | 0%; 1% |
| Old | the same in the second year, when the deadline nears | 0.5% | 0%; 1% |
| Widest | the widest discounts of all, in the first two years; sold when no longer in the widest half | widest 20% | 10%; 33% |
| Ticket | as Floor, but kept until 5% above the cash, to give the jump more room | 0.5% | 0%; 1% |

That is 12 versions.

- **Cash per share** is estimated: $10 plus what government bills earned since the first day. The real number is in company reports that we can't reach from here.
- **Finding them without names.** Names change after a merger, so a list by name would miss the winners and the wrecks. Instead I look for shares that stayed between $9.30 and $10.70 with tiny swings for their first 20 trading days. That finds 1,016 companies from 2016 to 2025, including those that later merged, collapsed or closed. A few other shares that start at $10 slip in, such as small bank listings.
- **Decided at the last close of a week, traded at the next close.** Equal money, at most 5% in one company, and the rest stays in cash.
- **Hard stop:** out for good once a share closes 15% below its cash, looked at every day. That usually means it bought a business and fell.
- **Only companies that trade $100,000 a day or more.**
- **Costs, worked out before any result:** 0.2% to 0.6% a year, at 0.10% for every dollar traded.

**Two repairs before any result:** companies that had already merged and collapsed first counted as "below their cash", which is why the hard stop also blocks new buys. And 379 single wrong prices (far off both neighbours, which agree) were replaced by the price before.

## Prices
- **Search:** July 2017 to 2020. **One check, only for a locked team:** 2021 to 2025. 2026 is cut off while reading.
- The search years are short, because our prices start in 2016 and there were few of these companies then.

## Pass bar
Teams of 1 to 4 players, at most 3 locked.

**As a helper for the Bitcoin bot:** gain for the risk 1.0 or more, 0.7 at double costs, 0.8 for the middle neighbour, at most 0.30 alike with the S&P 500, a profit in 60% of the years.
**As a star:** gain for the risk 0.70, growth at least 1.1 times holding the S&P 500 at the same 20% worst drop, ahead at double costs too, and at least half the neighbours ahead.
**Both:** gain for the risk 0.5 or more with every trade one more day late, and at least 0.2 higher than owning all of these companies the same way. Otherwise the picking adds nothing.

**The check, once.** A helper needs 0.7, and 0.5 at double costs, at most 0.30 alike with the S&P 500 and the Bitcoin bot, a better result for the bot beside it, a profit in 60% of the years, 0.35 one more day late, and more than owning all of them. A star must grow 1.1 times holding, and beat it at double costs. A team that meets both bars sits both exams.

**Luck:** the same search is repeated 40 times with players that earn nothing.

## Traps
- **2020 was a boom year for these companies.** If the profit comes only from 2020, it isn't an edge. I report each year.
- **Thin trading.** The last price of the day may not be one you could get. The extra day of delay tests part of this.
- **Handing the share back for its cash isn't in the prices,** so real results could be a bit better near a merger.
- **Low risk also means low growth.** Sizing it up needs borrowed money, and the interest above bills isn't in the costs.
- **At 10 to 100 times the size:** $100,000 a day means one order should stay under a few thousand dollars, so this breaks early.
