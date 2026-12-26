# Search round 32: companies that are mostly a pile of cash. Good numbers, but only from late 2020, dropped

26 December 2026. Plan: [round 32](plans/2026-12-26_Search_Round32_plan.md) · scripts `backtests/shell_round32.py`, `backtests/shell_data.py` · numbers: [search](2026-12-26_Search_Round32_practice.json) · extra looks: `research/shell_round32_details.py`

## In plain words
A blank-cheque company (SPAC) holds about $10 a share in cash until it buys a business. We bought those that sold for less than their cash. In their first year that scored well for the risk. But simply owning all of these companies scored just as well, and nearly all the profit came from the boom in the second half of 2020. So our picking added nothing, nothing was locked, and 2021 to 2025 stays unopened.

## The search, July 2017 to 2020
Gain for the risk taken, after costs.

| Player | Main setting | Double costs | Neighbours | One more day late | Only up to June 2020 |
|---|---|---|---|---|---|
| Ticket: first year, kept until 5% above the cash | **1.49** | 1.41 | 1.55; 1.43 | 1.48 | 0.45 |
| Floor: first year, sold 1% above the cash | 1.20 | 1.05 | 1.25; 1.32 | 1.23 | 0.43 |
| Widest discounts | -0.26 | -0.49 | -0.57; -0.25 | -0.41 | -0.66 |
| Old: second year | -0.49 | -0.56 | 0.09; -0.65 | -0.69 | -0.95 |
| *Owning all of them* | *1.55* | | | *1.45* | *0.81* |

A team had to score at least 0.2 more than owning all of them, so 1.75. The best had 1.49.

## Year by year, above cash
| | 2017 (half) | 2018 | 2019 | 2020 | of which July to December 2020 |
|---|---|---|---|---|---|
| Ticket | -0.9% | 0.6% | 3.8% | 15.7% | 15.8% |
| Owning all | -0.7% | -1.1% | 3.6% | 37.7% | 27.4% |

## What was checked
- Hiding the future changes nothing in the past, for all four players and for owning all.
- 0 of 40 searches with players that earn nothing locked a team.
- Before any result, I fixed two faults: collapsed companies that only looked "below their cash", and 379 single wrong prices.
- **Not checked:** the real cash per share. I estimated it as $10 plus the interest on government bills.

## What it means
**Grade: Drop**, 12 versions. Still four teams.

- **Companies in their second year lost money.** A discount near the deadline was more often a warning than a bargain.
- **No refining round.** Any change I could make now would be tuned to the same six good months. I also didn't ask for a check on 2021 to 2025 for owning them all, because the reason to expect profit there is the boom itself.
