# Search round 4: seven teams locked, three passed

25 December 2026. [Plan](plans/2026-12-25_Search_Round4_plan.md) · script `backtests/team_round4.py` · numbers: [old prices](2026-12-25_Search_Round4_practice.json), [check](2026-12-25_Search_Round4_check.json) · extra looks: `research/team_round4_details.py`

## In plain words
We held a bigger audition: 14 players, 957 possible teams. Seven were good and different enough to get the exam on 2023 to 2025, and three passed. With the first team that makes four. But all four lean on the same star player, the Bitcoin bot, so they are cousins, not four separate proofs.

## Result
Everything is sized to the same 20% worst drop. Growth per year:

| Team | July 2018 to 2022 | 2023 to 2025 | Size fixed beforehand, 2023 to 2025 | Check |
|---|---|---|---|---|
| **A.** Bitcoin bot + ETH bot + Nasdaq trend + Bitcoin and ETH fees + coins in uptrends | 56.5% | 118.2% | **60.0%**, drop 15.5% | **Pass** |
| **B.** Bitcoin bot + ETH bot + other coins' fees + coins in uptrends + gold trend | 77.9% | 73.8% | **97.4%**, drop 25.5% | **Pass** |
| **C.** Bitcoin bot + ETH bot + Bitcoin and ETH fees + other coins' fees + index dips | 59.8% | 68.0% | **43.8%**, drop 11.8% | **Pass** |
| First team ([round 3](2026-12-25_Search_Round3.md)) | 44.6% | 83.9%* | **61.6%**, drop 13.3% | Passed in round 3 |
| ETH bot + month-end bonds + both fees + coins in uptrends | 91.9% | 54.6% | 55.5%, drop 20.5% | Miss: beats the bot in 76% of reshuffles (needed 90%) |
| Bitcoin bot + ETH bot + Nasdaq trend + other coins' fees + bond trend | 51.4% | 48.1% | 25.3%, drop 15.9% | Miss |
| ETH bot + other coins' fees + coins in uptrends + bond trend + index dips | 55.8% | 27.5% | 21.8%, drop 16.6% | Miss |
| Bitcoin bot + both fees + coins in uptrends + bond trend | 49.8% | 13.9% | 15.5%, drop 23.5% | Miss |
| Bitcoin bot alone | 32.5% | 42.1% | 37.9%, drop 18.1% | |
| Holding Bitcoin / the Nasdaq | 7.9% / 6.8% | 42.2% / 28.3% | | |

*94.5% in round 3. This round limits the coin bots to 2.5% risk a trade together, Rudolph's highest normal risk, and that holds it back.

- **Only A was at least 90% as good as the first team in both periods.** In the check B reached 88% of its growth and C 81%.
- B grew most at the size fixed beforehand, but it also broke the 20% drop that size was meant for.
- The fixed-size column is the fairest one. The other columns pick the size with hindsight.

## How different are they?
Daily results in 2023 to 2025 (1 = identical):

| | C | B | A | First team | Bitcoin bot |
|---|---|---|---|---|---|
| **C** | 1 | 0.72 | 0.79 | 0.81 | 0.81 |
| **B** | 0.72 | 1 | 0.86 | 0.72 | 0.68 |
| **A** | 0.79 | 0.86 | 1 | 0.75 | 0.68 |
| **First team** | 0.81 | 0.72 | 0.75 | 1 | **0.97** |

- **The first team moves almost exactly like the Bitcoin bot (0.97).** The other four members soften the falls and add some income; they don't make it a different bet.
- On old prices, 0 of the 336 teams without either coin bot reached the bar.
- If the coin bots had earned only half as much in 2023 to 2025, the four teams would have grown 27.8% to 67.2% a year (A 67.2%, first team 48.7%, B 45.4%, C 27.8%; the bot alone 14.0%). If they had earned nothing: 7.9% to 36.7%, A again the highest.

## Is it luck?
- The same search with players that earn nothing locked a team in 2 of 40 runs, and never more than one. We locked seven. So order-of-days luck is not the explanation.
- **That count doesn't cover everything.** The rules of the coin bots and of holding coins in uptrends were chosen in 2026 by people who know that coins rose a lot from 2018 to 2025.
- 957 teams here, after 64 versions in rounds 1 to 3. They share players, so they are far fewer than 957 separate tries.

## The players on their own (July 2018 to 2022)
| Player | Whole period, double costs | Kept? |
|---|---|---|
| Coins in uptrends | +573.0% | Yes |
| Bitcoin and ETH fees | +77.9% | Yes |
| Other coins' fees | +61.3% | Yes |
| Nasdaq trend | +57.1% | Yes |
| ETH bot (at 0.25% risk) | +29.4% | Yes |
| Bitcoin bot (at 0.25% risk) | +20.1% | Yes |
| Bond trend | +16.6% | Yes |
| Strongest of three | +11.5% | Yes |
| Index dips | +11.2% | Yes |
| Month-end bonds | +10.2% | Yes |
| Gold trend | +8.4% | Yes |
| Weekend gold | -1.2% | No |
| World trend | -10.2% | No |
| Strong against weak coins | -28.9% | No |

These totals have different risks and can't be compared with each other. They only decide who may join.

## What to doubt
- **2023 to 2025 is now used up for teams of these players.** Eight teams have seen it. More teams from the same pool can't be proven there.
- Several players were scored on those years in earlier tests, so the seal was weak from the start.
- **All four passing teams need funding fees,** which Exness doesn't offer. On old prices 97 teams without fees also reached the bar; none was locked, because the lock took the highest-ranked ones first.
- Holding coins, the Nasdaq or gold in uptrends has no hard stop in this test. A bot needs one, and that will change the result.
- Our brakes (daily and weekly caps, losing-streak pause, kill switch) and the risk of an exchange failing are not in it. The worst single days were -5.4% to -10.0%.
- At 10 to 100 times the size the small coins' fees break first.

## How it was checked
A separate calculation gave the same growth for all seven teams in both periods. Hiding the future changed no earlier day. The first team gave the same result as in round 3. One small bug (entries of "coins in uptrends" counted as 0) was fixed after the old-price run and before the check; the seven locked teams stayed the same. 2026 was not used.

## Next
- **A and the first team are the shortlist for 2026**, B and C behind them. Nothing opens without Rudolph's yes.
- Round 5: teams that can be traded at Exness alone, without fees or bonds. They can only be picked on old prices; their proof has to come from new prices.
