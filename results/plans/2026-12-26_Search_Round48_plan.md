# Plan: search round 48, Bitcoin shares that open late to Bitcoin's news

Written 26 December 2026, before any result was seen. Script: `backtests/coinstock_round48.py`, data `backtests/coinstock_data.py`.

**In plain words:** Bitcoin trades day and night. The shares of Bitcoin miners and coin exchanges sleep when New York is closed. If Bitcoin jumps at 3 in the morning, those shares have to catch up at the bell, and they may catch up too little or too much. We bet on the correction, and use Bitcoin the other way round so that its own direction cancels out.

**Why it may still work after 2022** (now required for coin ideas): these shares are closed for more than two thirds of the week, and are owned by people who often don't trade coins. That doesn't go away when coin markets grow up. The coin funds of 2024 may have weakened it, though.

## The players
| Player | What it does | Settings (main first) |
|---|---|---|
| Open | At 09:35 New York: is the share off from where Bitcoin's night puts it? In a bar later, out at the close | link to Bitcoin from the past 60 days; 30, 120 |
| Days | A share that ran away from Bitcoin over some days is bet back, for one day | 3 days; 1, 5 |
| Evening | At 15:50: did the share follow Bitcoin's day? In at the close, out at 09:35 | 60 days; 30, 120 |

Only when the gap is larger than its usual size. 27 shares, failed companies included, each only on days when it traded at least 2 million dollars a day and stood above 1 dollar. At most 10% of the money in one share.

**Costs each way:** 0.05% plus half a cent per share, 0.05% for the Bitcoin leg, and 20% a year for shares sold short overnight. 9 versions, 7 teams.

## Years
Old: 2018 to 2020 and 2021 to 2022. Kept aside: 2023 to 2025, not downloaded. 2026 stays closed.

## The bar
On old prices, by the first change of the [search method](../../docs/search-scorecard.md): both stretches judged as one, gain for the risk at least 0.98 (2.2 divided by the root of 5 years), 0.5 at double costs, 0.35 when late, neither stretch below 0.3, neighbours at least 80% as good, 60% good years, better than 95% of copies with random directions, and it moves with Bitcoin at 0.30 or less. At most two locked. Then **the one check, unchanged:** at least 0.70 for its risk, 0.50 at double costs, 0.35 late, 60% good years, beats 90%, at most 0.30 with Bitcoin and with the bot, and the bot does better with it.

## Traps
- **Few shares before 2021.** Only about two a day were busy enough in 2018 to 2020, so that stretch says little, and nearly all the weight lies on 2021 and 2022.
- Wild shares have wide gaps between buying and selling price at the bell. My cost may be too low there, which is why double costs count.
- Borrowing such shares can cost far more than 20% a year, or be impossible.
- I may have missed failed companies, which makes old results look too good.
