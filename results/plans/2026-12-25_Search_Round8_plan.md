# Plan: search round 8, strong companies and long history, without coins

Written 25 December 2026, before any result on these prices was seen. Script: `backtests/team_round8.py`, data: `backtests/long_data.py`.
Rudolph, the same evening: "Test as many theories as necessary till you find something", with a fund that holds "the fastest growing companies only" as an example.

## In plain words
Picking today's best funds and testing them on the years that made them the best always looks good. So we don't pick funds. We take groups of US companies as they were known at the time, dead companies included, back to 1970. First we see which kind of company did best. Then we see whether a simple rule beats just holding them.

## The nine new players
The groups are remade by a professor's fixed recipe ([Ken French's library](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html), read from a [copy](https://www.kaggle.com/datasets/nikitamanaenkov/famafrench-factors-and-portfolios)). "In uptrends" means held only above its own 200-day average, traded one day later.

| Player | What it holds | Closest real fund (my guess) |
|---|---|---|
| Fastest-growing companies in uptrends | The fifth of companies that grew their assets fastest | None that I know |
| Popular growth stocks in uptrends | The fifth with the highest price for what they own | IWF, VUG |
| Most profitable companies in uptrends | The fifth with the highest profit for what they own | QUAL |
| Strongest big stocks in uptrends | Big companies in the top 30% over the past year | SPMO, MTUM |
| Strongest small stocks in uptrends | The same with small companies | XSMO |
| 5 strongest of 49 industries | Each month, only those that beat cash | Sector funds |
| Strong against weak big stocks | Own the strongest, sell the weakest | Two sides, needs selling short |
| Profitable against unprofitable companies | Own the most, sell the least profitable | Two sides, needs selling short |
| The day of a Fed decision | US stocks from the close before to the close of the day, 8 times a year ([dates](https://www.kaggle.com/datasets/johnsonhincken/fomc-decisions-and-market-reactions-1994-2026)) | SPY |

**Four from before** may join: US stocks around month end, month-end bonds, bond trend, gold trend (bonds and gold from 2005, real fund prices).
A player joins only if it made money at double costs in 1990 to 2012, and did not lose in 1970 to 1989.

**Costs a year (fees and trading inside the group):** 0.3% for growth, popular and profitable, 1% strongest big, 2% strongest small, 1.5% strong against weak, 0.8% profitable against unprofitable, 0.2% industries. Plus 0.05% for each switch. My estimates.

## Split
| Years | Use |
|---|---|
| 1970 to 1989 | Extra hurdle for each player |
| 1990 to 2012 | Old prices: pick here. Holds the crashes of 2000 and 2008 |
| 2013 to August 2025 | One check, for locked teams only |

## Pass bar on old prices
Every team of 1 to 5 players with at least one new player. Equal risk, at most 2 times the account. Everything is measured above the cash rate, at the same worst drop (20% at most). A team must:
1. grow at least 1.1 times as fast as holding US stocks and as holding the Nasdaq (from 1999), and at least 10% a year;
2. still beat both at double costs;
3. have half or more of its neighbours ahead of holding, and 12 or more entries a year (it was 50; these years are five times as many);
4. beat both in 80% of 1,000 reshuffled histories;
5. differ from the other locked teams (0.80 or less, not just one player added).

At most 5 are locked. Then 40 searches with players that earn nothing, for luck.

## One check on 2013 to August 2025
1.1 times holding US stocks and the Nasdaq at the same drop, ahead at double costs, 90% of reshuffled histories, and a profit in at least 10 of the 13 years. Any miss is a miss.

**Does it count towards the 5 to 10 teams?** Only if it also grows 1.1 times as fast as the Bitcoin bot at the same drop from July 2018 to August 2025, and moves with it at 0.60 or less. A team that beats holding but not the bot is reported as a possible partner for the bot.

## Which of these years were already used
- The nine new players: never scored here on any year. Close relatives were: the plain Nasdaq trend on 1985 to 2025, 9 sector funds on 2018 to 2025.
- Month-end bonds: 1998 to 2025. Bond and gold trend, stocks around month end: 2018 to 2025.
- So the check is fresh for the new players only.

## Traps
- **Anyone who follows markets knows roughly how 2013 to 2025 went.** That knowledge is mine too, and it can't be erased.
- These groups are paper portfolios. A real fund holds fewer stocks and trades later.
- Costs were higher before 2000 than I assume.
- A growth stock, a strong stock and a strong industry often are the same company. A team of those is one bet.
- I expect less growth than the coins gave. The Bitcoin bot's best years came from a market that rose many times over.
- 2026 stays locked, and these files end in August 2025.
- At 10 to 100 times the size, small stocks and selling short break first.
