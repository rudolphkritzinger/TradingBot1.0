# Plan: search round 36, be the shop, not the customer, on a prediction market

Written 26 December 2026, before any result was seen. Script: `backtests/shop_round36.py`, data and scoring from [round 35](../2026-12-26_Search_Round35.md). Every number here is Claude's choice unless it links to a source.

## In plain words
In round 35, people who bought in a hurry on Kalshi paid about a cent too much. That cent goes to whoever waits with a standing order, like a shop that earns the gap between its buying and selling price. Here we wait. The danger is that a shop sells most when its price tag is wrong: when news comes, the others know first.

A [2025 study of Kalshi](https://www.ucd.ie/economics/t4media/WP2025_19.pdf) found that people with standing orders on the likely side, 50 cents or more, earned 1.9% per bet after fees, while hurried buyers of long shots lost most of their money.

## The three players

| Player | Waits to buy | Main setting | Neighbours |
|---|---|---|---|
| Sure | the likely side, 50 cents or more | 50 | 70; 85 |
| Prize | long shots, 15 cents or less | 15 | 10; 20 |
| Crowd | what fell 5 cents or more within the hour | 5 | 3; 10 |

- **How:** six times a day (18:00 and 20:00 UTC the day before; 13:00, 15:00, 17:00 and 19:00 UTC on the day) we place an order 1 cent below the last price. It waits one hour. Orders 0 and 2 cents below count as neighbours. That makes 15 versions.
- **When an order counts as filled:** only if a later real trade goes at least 1 cent *through* our price. If the price only touches ours, others stood in the queue first, so we get nothing. This is strict on purpose.
- **Fee:** standing orders were [free in 2022](https://cftc.gov/filings/orgrules/rule091222kexdcm003.pdf), and [some markets charge a quarter of the normal fee now](https://www.oddsshopper.com/articles/prediction-markets/kalshi-fee-schedule-by-market). I charge that quarter everywhere.
- **Bet size:** 0.5% of the money per fill, at most 6 fills per question and 200 a day.
- **The same questions as in round 35:** weather, share indices, currencies, oil, rates, polls. No sport, no coins.

## Prices
**Search:** July 2021 to 2023. The same contracts were used in round 35, but for buying in a hurry, never for waiting. **One check, only for a locked team:** 2024 and 2025. Nothing from 2026.

## Pass bar
Teams of 1 to 3 players. Days without a fill count as zero and stay in the score.

| As a helper for the Bitcoin bot | Search | Check |
|---|---|---|
| Gain for the risk | 1.0 | 0.7 |
| Double fee and 1 cent worse | 0.7 | 0.5 |
| Middle neighbour | 0.8 | |
| Filled only when the price goes 2 cents through ours | 0.5 | 0.35 |
| Alike with the S&P 500 (check: and the bot), by week | 0.30 at most | 0.30 at most |
| Years with a profit | 60% | 60% |
| Against standing orders on everything | 0.2 better | better |
| Better result for the bot beside it | | yes |

## Traps
- **We can't see the queue.** Only a test with real orders shows how often we'd be filled. The strict rule should make this too harsh rather than too kind.
- **Professional shops** came to Kalshi over the years, so the gap may have shrunk. That is what 2024 and 2025 would show.
- **Little money fits.** The likely gain is a cent or so on each contract, and a typical trade in those years was about 65 contracts.
- **The law in South Africa is unclear,** as in round 35.
