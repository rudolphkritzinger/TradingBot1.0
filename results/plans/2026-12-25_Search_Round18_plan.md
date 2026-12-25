# Plan: search round 18, company news

Written 25 December 2026, before any result was seen. Script: `backtests/news_round18.py`, data: `backtests/news_data.py`. Every number here is Claude's choice unless it links to a source.

## In plain words
Prices sometimes react slowly to news. When the bosses of a company spend their own money on its shares, they may know something. And after surprising results, some buyers and sellers only act weeks later. We follow both kinds of news in hundreds of companies, with a small bet on each. We set the same amount of index funds against it, so it hardly matters which way the whole market goes.

## Why now
On 23 December I set aside copying bosses' purchases and following results, after reading studies that say both have weakened. Neither was tested here. There is now a free record that says when each filing became public, to the second, so we can test it instead of believing it. The studies are a reason to expect little.

## The six players

| Player | Rule | Main setting | Two neighbours |
|---|---|---|---|
| Three bosses buy | At least 3 different directors or officers bought within 30 days, for $100,000 together | hold 60 sessions | 2 bosses; hold 120 |
| The chief or finance chief buys | One of them, or both, bought for $100,000 within 30 days | hold 60 | $250,000; hold 120 |
| Two bosses buy after a fall | At least 2 bosses, $100,000 together, share price 30% or more below its one-year high | hold 60 | 20%; 40% |
| Own companies after good results | Price did 5% or more better than the S&P 500 on the day of the news | hold 40 | 8%; hold 60 |
| Bet against companies after bad results | 5% or more worse, only companies with $10 million a day in trading | hold 40 | 8%; hold 60 |
| Own companies just before results | From 5 sessions before the date expected from last year until the close after the news, or 5 sessions after the expected date | 5 before | 3; 10 |

That is 18 versions.

- **Purchases that count:** bought at the market price (within 15% of the closing price), filed within 10 days, no automatic buying plan.
- **Companies:** US companies, dead ones included, at $5 or more, with $2 million or more a day in trading (middle of the past 60 sessions).
- **When we trade:** always at a close at least one session after the news was public. "Before results" sells at the first close after the news.
- **Size:** equal amounts, at most 2% of the account per company, at most $1 of shares per $1 of account. Against it: half an S&P 500 fund, half a fund of smaller companies (IWM).
- **Hard stop:** a position is closed at a 25% loss, or at the next opening price if that is worse.
- **Costs per trade:** 0.07% to 0.26% of the amount, by how busy the share is, from [our own spread check](../2026-12-23_SmallMid_cost_check.md) plus 0.03%. Borrowing shares costs 2% a year, funds 0.5%.

## Prices
- **Search:** July 2016 to 2020.
- **One check, only for a locked team:** 2021 to 2025. US shares were scored there before, for strong shares and trends, never for company news.
- **2026 stays locked.** No price from 2026 is used. The news files run into 2026, and those rows are dropped.

## Pass bar
Teams of 1 to 4 players, equal risk. All results are above the interest on cash.

**Star (at most 3 locked),** sized to a 20% worst drop, but never more than $1 a side per $1 of account:
- grows at least 1.1 times as fast as holding the S&P 500 or the Nasdaq at the same drop, and at least 10% a year;
- gain for the risk at least 0.70;
- still ahead of holding at double costs, and with at least half the neighbour settings;
- ahead in at least 80% of reshuffled histories.

**Partner (at most 2 locked):** gain for the risk at least 1.0, at double costs 0.7, middle neighbour 0.8, and moves with the S&P 500 at 0.30 or less.

**The check on 2021 to 2025, once:**
- Star: 1.1 times holding, ahead at double costs, ahead in 90% of reshuffled histories, every year positive. It counts towards the 5 to 10 teams only if it also grows 1.1 times as fast as the Bitcoin bot at the same drop and moves with it at 0.60 or less.
- Partner: gain for the risk 0.7, at double costs 0.5, moves at 0.30 or less with the S&P 500 and with the bot, makes the bot better, at least 4 of 5 years positive.

**Luck:** the same search is repeated 40 times with players that earn nothing.

## Traps
- **The day after the news matters most.** We trade a session later, so part of the move is gone. That is the honest version.
- **Some companies announce first and file later the same day.** Then the measured reaction can miss part of the move.
- **A company that stops trading leaves at its last price.** After a collapse the real price can be worse. After a takeover it is right.
- **Shares that fall hard can be expensive or impossible to borrow.** 2% a year is a guess.
- **Platform:** this needs a US stock broker with an automatic connection, such as Interactive Brokers. Hundreds of small positions also need fractions of shares on a small account.
- **At 10 to 100 times the size:** the smaller companies would move against us first.
