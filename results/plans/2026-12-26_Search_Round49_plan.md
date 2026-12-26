# Plan: search round 49, shares and bonds that warn each other

Written 26 December 2026, before any result was seen. Script: `backtests/cross_round49.py`.

**In plain words:** when interest falls, bonds rise first and companies feel the relief months later. When shares boom, interest often rises and bonds suffer. So we trade one kind of market by what the other kind did.

**Why it could work:** cheaper borrowing takes months to reach companies' profits, and big savers move their money slowly. A dearer barrel of oil works like a tax.

## The players
| Player | What it does | Settings in trading days (main first) |
|---|---|---|
| Shares | Both kinds rose: own shares. Both fell: bet against shares. They disagree: nothing | 250; 120, 375 |
| Bonds | Bonds rose while shares fell: own bonds. The other way round: bet against bonds. Else nothing | 250; 120, 375 |
| Oil | Oil fell: own shares. Oil rose: bet against shares | 20; 10, 40 |

Seven share markets (S&P 500, Nasdaq, DAX, FTSE 100, Hang Seng, Spain, Singapore) and seven bond markets (US 2, 5, 10 and 20 years, Britain, Canada, Japan), as they become available. Each gets the same risk. Decided on Friday's close, traded at the next close. Spread doubled, plus the cost of moving to the next contract. 9 versions, 7 teams.

## Years
Old: 1990 to June 2002 and July 2002 to 2014. Kept aside: 2015 to March 2024, never used for this kind of signal, though price trends of these same markets were scored there. 2026 stays closed.

## The bar on old prices (unchanged)
Both stretches judged as one (`judge_together`), holding the S&P 500 future as the comparison:
- **Helper:** gain for the risk at least 0.7, at least 0.5 at double costs, moves with the S&P 500 at 0.30 or less.
- **Star:** gain for the risk at least 0.7, and at the same 20% worst drop at least 1.1 times the growth of holding, at least 10% a year, still ahead at double costs.
- Always: each stretch at least 0.3, 0.35 when a day late, neighbours at least 80% as good, 60% good years, beats 95% of the same bets moved to random dates.

At most two are locked.

## The one check, unchanged
Helper 0.7, 0.5 at double costs, 0.30 or less with the market and the bot, and it improves the bot. Star at least 1.1 times holding. Always 0.35 when late, 60% good years, beats 90% of random dates. It counts to the 5 to 10 teams if it grows at least 1.1 times as fast as the Bitcoin bot at the same drop and moves with it at 0.60 or less.

## Traps
- **The idea was published** by researchers who had seen most of these old years, so a good score there proves little.
- Bonds rose for most of 1990 to 2014. A bet that mostly owns bonds looks clever then.
- The old years hold only a few big turns, so a few lucky moments can carry the score.
