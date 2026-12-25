# Plan: search round 20, special moments in a company's life

Written 25 December 2026, before any result was seen. Script: `backtests/moments_round20.py`, data: `backtests/company_data.py` and `backtests/news_data.py`. Every number here is Claude's choice unless it links to a source.

## In plain words
At some moments people trade for other reasons than price. When a company is being taken over, many owners sell at once and leave the last few percent to whoever waits for the deal to close. When a company has just come to the stock market, hopes are high and insiders are not allowed to sell yet. We trade on those moments, and hold for months, so costs matter less than in [round 18](../2026-12-25_Search_Round18.md).

## The five players

| Player | Rule | Main setting | Two neighbours |
|---|---|---|---|
| Own companies that are being taken over | Price jumps 15% or more against the S&P 500, the company files a paper on an agreement or event (8-K, item 1.01 or 8.01) around that day, and the next 3 days each move 1.5% or less. Hold until it stops trading, at most 250 sessions | 15% | 10%; 25% |
| Own companies after a share split | One share becomes 1.5 or more | hold 120 sessions | 60; 250 |
| Bet against companies after a reverse split | Several shares are glued into one, mostly by weak companies | hold 120 | 60; 250 |
| Bet against new listings | From session 45 after the first trading day | until session 250 | 125; 375 |
| Bet against new listings when insiders may first sell | Around day 180, when the usual selling ban ends: from some sessions before until 5 after | 10 before | 5; 20 |

That is 15 versions.

- **New listings:** a company that first appears in our prices after 20 January 2016. Empty shells that wait for a merger hardly move, so a company must swing at least 1% a day.
- **Same as round 18:** companies at $5 or more with $2 million a day in trading, trades at the close one session after we know, $1 of index funds against $1 of shares, a hard stop at a 25% loss, and the same trading costs.
- **Different:** at most 5% of the account per company, because these moments are rarer. Borrowing shares costs 10% a year for new listings and 15% after a reverse split.

## Prices
- **Search:** July 2016 to 2020.
- **One check, only for a locked team:** 2021 to 2025. A fund that owns takeover companies was already seen on 2023 to 2025 in [round 7](../2026-12-25_Search_Round7.md), so for that player only 2021 and 2022 are really unseen. Shares were scored there for strength, trends and nothing else.
- **2026 stays locked.**

## Pass bar
Exactly that of [round 18](2026-12-25_Search_Round18_plan.md): a star needs 1.1 times holding, 10% a year and a gain for the risk of 0.70; a partner needs a gain for the risk of 1.0, at double costs 0.7, middle neighbour 0.8, and 0.30 or less with the S&P 500. The same lines for the check, and the same 40 searches for luck.

## Traps
- **A takeover that fails falls hard,** often straight through the stop. Those falls are in the prices.
- **The last price is what we get** when a company stops trading. For a takeover that is close to right. Extra pay-outs in shares are missed.
- **Shares of new companies can be impossible to borrow,** or cost far more than 10%. If one of these players passes, real borrowing costs come first.
- **Some "new listings" are old companies with a new ticker** that our repair of names missed.
- **Spin-offs are left out:** our list holds only 4 of them before 2021.
- **Platform:** a US stock broker with an automatic connection, such as Interactive Brokers.
- **At 10 to 100 times the size:** borrowing shares of small new companies runs out first.

## Correction, written after the first run and before the second
The first run lost on all 15 versions but one, and nothing was locked. It also showed a mistake in this plan. A company that is being taken over hardly follows the stock market any more: its price sticks to the bid. Setting $1 of index funds against it is then simply a bet against the whole market (it moved with the S&P 500 at -0.78). That is not the idea.

So there is a sixth player, and only for this reason: **own companies that are being taken over, without index funds.** Same rule, same three settings, same bar. Its results are above the interest on cash. That makes 18 versions. The other four players hardly move with the market (-0.09 to 0.07), so they stay as they are.
