# Plan: search round 47, a mix that predicts nothing

Written 26 December 2026, before any result was seen. Script: `backtests/mix_round47.py`.

**In plain words:** instead of guessing which one goes up, own four different things at once: US shares, long US bonds, gold and a little Bitcoin. The wilder one gets less money. Once a month the sizes are put right again.

**Why it could last:** it doesn't need to be cleverer than anyone. The four are paid for different worries, so their bad years don't always fall together.

## The players
| Player | What it does | Settings (main first) |
|---|---|---|
| Equal worry | Size = 1 / usual daily swing | past 60 days; 30, 120 |
| Equal worry with a brake | The same, but only what stands above its long average; the rest in cash | 200 days; 100, 300 |
| Fixed | 5% Bitcoin, the rest in three equal parts | 5%; 3%, 10% |

Funds SPY, TLT, GLD, and Bitcoin at 21:00 UTC. Judged at a month-end close, traded at the next day's close. Costs 0.05% of what is traded. Money borrowed or not in use counts at the rate of US treasury bills. 9 versions, 7 teams.

## Years
Old: 2013 to March 2018 and April 2018 to 2022. Kept aside: 2023 to 2025. 2026 stays closed.

## The bar on old prices (first change of the [search method](../../docs/search-scorecard.md))
Both old stretches are judged as one:
- **Star:** gain for the risk at least 0.7, and at the same 20% worst drop at least 1.1 times the growth of the better of holding Bitcoin or the Nasdaq, at least 10% a year, still ahead at double costs.
- Always: neither stretch below 0.3, 0.35 when a day late, neighbours at least 80% as good, 60% good years.
- **Beats 50% of random mixes** of the same four things with fixed sizes (95% for other rounds). This is a softer line, set in advance: the mix claims no skill, so it only has to be no worse than the usual mix.
- The helper path (gain for the risk at least 0.70, moves with holding at 0.30 or less) stays open, but I don't expect it.

At most two are locked.

## The one check, unchanged
Star: at least 1.1 times holding at the same worst drop, ahead at double costs, 0.35 when late, 60% good years, and it beats 90% of random mixes. It counts to the 5 to 10 teams if it also grows at least 1.1 times as fast as the Bitcoin bot and moves with it at 0.60 or less.

## Traps
- **Bitcoin rose more than a hundredfold in 2013 to 2022.** Even 4% of it flatters any mix, so random mixes that hold more Bitcoin are the honest comparison.
- Bonds and shares fell together in 2022, which is what this mix can't stand.
- [Round 5](../2026-12-25_Search_Round5.md) tried a balanced mix without Bitcoin as one player, and no team with it was locked.
