# Plan: search round 34, one team of the near misses

Written 26 December 2026, before the team was calculated. Script: `backtests/near_miss_round34.py`. Every number here is Claude's choice unless it links to a source.

## In plain words
Several rounds ended with something that earned, but too little alone. If such ideas earn at different times, together they are steadier, like three weak rowers in one boat. Rudolph asked for this: combine edges that work, even small ones.

## Who joins: a rule, not a choice
Every idea from rounds 14 to 33 joins if its best team:
1. scored 0.5 or more for its risk after costs, in its search years;
2. moves at most 0.30 like the S&P 500 or Bitcoin;
3. still has unopened years after its search years, and doesn't wait for an answer from Rudolph.

| Member | From | Score then | Why it was dropped |
|---|---|---|---|
| Funds that must rebalance | [round 30](../2026-12-26_Search_Round30.md) | 0.76 | below 1.0, and weak one day late |
| Blank-cheque companies, kept for the jump | [round 32](../2026-12-26_Search_Round32.md) | 1.49 | no better than owning all of them, mostly late 2020 |
| Preferred shares: cheap and January | [round 33](../2026-12-26_Search_Round33.md) | 0.80 | below 1.0 |

Left out by the rule: closed-end funds in January (waits for Rudolph), Bitcoin's dated future (no later years left), bought Bitcoin options (too much like Bitcoin).

Each keeps exactly the settings and costs it had. **One version, no tuning.** Each month, a member gets money by how calm its past year was, so all carry about the same risk. The team only trades while at least two members are running.

## The two steps
- **Search years:** 2012 to 2020, using only years each member has already been tested on.
- **One check, only if the team passes the first step:** 2021 to 2025, unopened for all three. The rebalancing prices end in March 2024. 2026 stays locked, and so do 2015 to 2020 for the rebalancing idea.

## Pass bar, as a helper for the Bitcoin bot
| | Search years | Check |
|---|---|---|
| Gain for the risk | 1.0 | 0.7 |
| At double costs | 0.7 | 0.5 |
| One more day late | 0.5 | 0.35 |
| Years with a profit | 60% | 60% |
| Alike with the S&P 500 (check: and the Bitcoin bot) | 0.30 at most | 0.30 at most |
| Better result for the bot beside it | | yes |

Any miss means Drop. **Even a pass wouldn't count towards the 5 to 10 teams by itself,** because a helper isn't a star. I would then test it beside our four teams.

**Luck:** the team is built 400 times from the same members with their gain taken out.

## Traps
- **The members were picked because they looked good.** So the first step is easy to pass and proves little. Only the check counts.
- **Earlier helpers and stars lost most of their score in their check:** 1.12 became 0.22 in [round 24](../2026-12-25_Search_Round24.md), and 1.23 became 0.35 in [round 28](../2026-12-25_Search_Round28.md).
- **Five check years are few.** Even a team that is truly good could miss.
- **It needs a broker for US stocks and futures,** and the small papers and companies can't take large sums.
