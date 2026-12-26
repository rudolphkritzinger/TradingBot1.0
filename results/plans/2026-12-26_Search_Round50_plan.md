# Plan: search round 50, follow what the big investors report

Written 26 December 2026, before any result was seen. Script: `backtests/holders_round50.py`.

**In plain words:** every large investor in the US must publish which shares it holds, 45 days after each quarter ends. We own the companies that more and more of them are buying, and bet against the ones they are leaving. The list changes four times a year.

**Why it could work:** big funds need months to build a position, so the first reports may show buying that isn't finished. **Why it may not:** everybody can read the same reports.

Single US companies failed in rounds 11, 18, 20 and 38. Those used prices, news and quick trades. This is another source, held for about three months.

## The players
| Player | Owns, and bets against the opposite | Share of the list on each side (main first) |
|---|---|---|
| Joined | Most investors who are new, minus those who left | 10%; 5%, 20% |
| Added | Most investors who bought more, minus those who sold some | 10%; 5%, 20% |
| Crowded | Hardest for the big investors to get out of, in days of trading. This may be a danger instead of a gain; I test only this direction | 10%; 5%, 20% |

The 500 most traded US companies of that month, dead ones included. At least 50 investors must hold it. When most holders look "new" at once, the company only changed its registration number, so it is skipped. Equal money on both sides; what is left of the market's move is hedged with an S&P 500 fund.

Reports count only from the day after they were public. Changed on the first trading day from the 20th of February, May, August and November, at the next open. Costs 0.05% a side and 1% a year for borrowing shares. 9 versions, 7 teams.

## Years
Old: 23 August 2016 to June 2018, and July 2018 to 2020. Kept aside: 2021 to 2025; those reports aren't downloaded. Strong stocks and price trends were scored on those years in other tests, but nothing built on these reports. 2026 stays closed.

## The bar on old prices (unchanged)
Both stretches judged as one (`judge_together`), holding the S&P 500 fund as the comparison. Four and a third years are short, so the helper line is higher:
- **Helper:** gain for the risk at least 1.05 (2.2 divided by the root of the years), at least 0.5 at double costs, moves with the market at 0.30 or less.
- **Star:** gain for the risk at least 0.7, and at the same 20% worst drop at least 1.1 times the growth of holding, at least 10% a year, still ahead at double costs.
- Always: each stretch at least 0.3, 0.35 when a day late, neighbours at least 80% as good, 60% good years, beats 95% of lists drawn by chance.

At most two are locked.

## The one check, unchanged
The same as in [round 49](2026-12-26_Search_Round49_plan.md), with 90% of lists drawn by chance.

## Traps
- **Only 18 changes of the list** in the old years, so luck weighs heavily.
- Big companies' shares ran away in 2020. Buying what funds buy can be the same as buying what already rose.
- Reports leave out bets against shares, so we see only half of what these investors do.
