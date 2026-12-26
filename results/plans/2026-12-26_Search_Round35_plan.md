# Plan: search round 35, mispriced odds on a prediction market

Written 26 December 2026, before any result was seen. Script: `backtests/odds_round35.py`, data: `backtests/odds_data.py`. Every number here is Claude's choice unless it links to a source.

## In plain words
On Kalshi, a US exchange, a contract pays $1 if something happens, such as "New York gets above 75 degrees today", and nothing if not. The price is the crowd's guess of the chance. On race tracks people pay too much for long shots, because a small bet with a huge prize is fun. If that happens here too, we can take the other side: hundreds of small bets on what is likely, each priced a little too low. The result doesn't depend on Bitcoin or on shares going up.

## The four players

| Player | Bets | Main setting | Neighbours |
|---|---|---|---|
| Unlikely | against anything that costs 15 cents or less | 15 | 10; 20 |
| Likely | on anything that costs 85 cents or more | 85 | 90; 80 |
| Toss | against the middle, 30 to 70 cents, because people like to buy "yes" | 30 | 40; 20 |
| Follow | in the direction of a move of 10 cents or more since yesterday | 10 | 5; 20 |

- **When:** once a day at 15:00 UTC (17:00 in South Africa), on contracts about that same day. Two other moments count as neighbours too: 17:00 UTC, and 20:00 UTC the day before. That makes 20 versions.
- **What:** weather, share indices, currencies, oil, interest rates, petrol prices, polls and a few statistics. **No sport and no coins.**
- **Price paid:** the first price that someone really paid for that side in the two hours after the decision, plus 1 cent, plus Kalshi's trading fee (7% of price times one minus price, rounded up to a whole cent; the rate is from memory). That is about 2 cents on a 93-cent bet. No real trade on that side means no bet.
- **Bet size:** 1% of the money per contract, at most 3% per question. The loss on a bet is limited to what it costs, so no separate stop is needed for one bet. A bot would still need a daily loss cap and a kill switch.
- **Only contracts with 100 or more traded in the day before.**

## Prices
- **Search:** July 2021 to 2023, 21,399 contracts. **One check, only for a locked team:** 2024 and 2025.
- The source file also holds January 2026. Those lines are cut while reading, and contracts about 2026 are left out.

## Pass bar
Teams of 1 to 4 players, at most 3 locked. Days without a bet count as zero and stay in the score.

| As a helper for the Bitcoin bot | Search | Check |
|---|---|---|
| Gain for the risk | 1.0 | 0.7 |
| At double costs | 0.7 | 0.5 |
| Middle neighbour | 0.8 | |
| Two hours late | 0.5 | 0.35 |
| Alike with the S&P 500 (check: and the bot), by week | 0.30 at most | 0.30 at most |
| Years with a profit | 60% | 60% |
| Against betting "no" on everything | 0.2 better | better |
| Better result for the bot beside it | | yes |

I also show the growth at a 20% worst drop, to see if it could be a star. Whether it is one gets decided on the check years, against holding the S&P 500 and the Bitcoin bot.

## Traps
- **Small market.** Half of the contracts traded fewer than 838 pieces the day before, so one bet could be a few hundred dollars at most in those years. Trading grew a lot in 2025.
- **Many bets, few independent ones.** Ten questions about the same Nasdaq close are one bet. That is why money per question is capped.
- **The law is unclear.** South Africa [isn't on Kalshi's blocked list](https://www.datawallet.com/crypto/kalshi-restricted-countries), but the 2004 gambling law bans most online gambling, and [nobody has ruled on prediction markets yet](https://startpolymarket.com/countries/south-africa/). Leaving out sport helps, but doesn't settle it. This needs an answer before any real money.
- **At 10 to 100 times the size,** the small markets break first.
