# Plan: the four teams on 2026, once

Written 26 December 2026, before any 2026 result was seen. Rudolph's yes: "Test on 2026 now" (26 December). It replaces the [plan of 25 December](2026-12-25_Team_2026_check_plan.md), which covered the first team only.

**In plain words:** 2026 is a sealed exam. All four teams sit it on the same day, with the same questions, and nobody gets to sit it twice.

## What runs
| Team | Players |
|---|---|
| First team + helper | Bitcoin bot, Nasdaq trend, month-end bonds, weekend gold, Bitcoin/ETH fees, helper |
| Team A | Bitcoin bot, ETH bot, Nasdaq trend, Bitcoin/ETH fees, coins in uptrends |
| Team B + helper | Bitcoin bot, ETH bot, other coins' fees, coins in uptrends, gold trend, helper |
| Team C | Bitcoin bot, ETH bot, both kinds of fees, index dips |

Rules, costs and sizes are the ones locked for the [paper race](../../docs/paper-race.md). Days: 1 January to 23 November 2026. The last week of the November files is held back, because the month-end bond trade is only complete once the next month has begun. The other two runners of the race are not worked out, so their 2026 result stays unknown.

## The bar
**Pass, all of these:**
1. At its locked size, the team makes money.
2. Sized to the same worst drop (20%, or less if the money limits come first), it grows at least 1.1 times as fast as the Bitcoin bot, and it grows.
3. At that same drop it grows faster than holding Bitcoin.
4. And faster than holding the Nasdaq.
5. With double costs it still beats the bot.

**Out:** at its locked size, the team falls deeper than its end line in the race: 23.4% (first team), 21.7% (A), 25.6% (B), 27.7% (C). Then it is dropped and leaves the race.

**In between is a miss:** the team keeps the grade Potential and stays in the race on new prices, but nothing is built from it, and 2026 gives no second look.

## How much this exam can tell
From a rehearsal on July 2020 to 2025, 300 reshuffled exams of the same length (`research/four_teams_2026.py --rehearse`):

| | First team | A | B | C | At least one | All four |
|---|---|---|---|---|---|---|
| A team as good as in 2020 to 2025 passes | 54% | 61% | 65% | 46% | 85% | 28% |
| A team that earns nothing passes | 0% | 1% | 2% | 2% | 4% | 0% |
| A team that earns nothing is out | 52% | 59% | 58% | 50% | | |

- **A pass means a lot, a miss means little.** Even a good team misses about four times in ten.
- In the real years 2021 to 2025, on the same days of the year, the first team passed four times, A and B three times, and C three times. All four missed 2022, when they lost 10% to 16% at the size used for comparing.
- The four share players, so four passes are not four proofs.

## What is not fair about it
- **The Bitcoin bot has already seen 2026.** Its own check used that year. The ETH bot has the same rules. So the bots' part of the result is not new.
- The bot runs on Binance prices here, as in the race, because there is no free Exness file.
- Funding fees need an account outside Exness, and an exchange that fails is not in these numbers.

## What it uses up
2026 for these four teams and for all their players. It stays closed for everything else.
