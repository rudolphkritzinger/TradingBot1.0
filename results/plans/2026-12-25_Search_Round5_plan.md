# Plan: search round 5, teams that don't lean on the Bitcoin bot

Written 25 December 2026, before any result of the new players or these teams was seen. Script: `backtests/team_round5.py`.
Rudolph, the same evening: a different platform is fine, and "focus on options that dont lean too heavily on my bot".

## In plain words
All four teams so far have the same star player. This time the star stays home: no Bitcoin bot and no ETH bot. We bring in seven new players, mostly US funds, and see how good a team can be without them.

## The players
**Seven new ones**, one fixed rule each, nothing tuned:

| Player | Rule | Why it could pay |
|---|---|---|
| Fear premium | Hold the fund that sells VIX futures (SVXY) while the VIX is above the S&P 500's own ups and downs of the past 20 days | People overpay for crash insurance ([study](https://www.nber.org/system/files/working_papers/w24575/revisions/w24575.rev0.pdf)) |
| Strongest sectors | Each month the 3 best of 9 US sectors over 12 months, only those that beat cash | Slow trends |
| Five funds in uptrends | US stocks, foreign stocks, bonds, property, raw materials: a fifth each, only above the 200-day average, monthly | Slow trends, fewer deep falls |
| Company bonds in uptrends | Risky company bonds (HYG) above the 200-day average | Credit trouble builds slowly |
| Calm against wild stocks | Buy the calmest S&P 500 stocks, sell the wildest, market moves cancelled out | Many investors overpay for wild stocks |
| S&P 500 overnight | Own it from the close to the next open only | Most of the gain has come at night |
| Balanced holding | S&P 500, long bonds and gold, quiet ones get more | Paid for holding three different risks |

**Nine from before:** Nasdaq trend, month-end bonds, gold trend, bond trend, strongest of three, index dips, Bitcoin and ETH fees, other coins' fees, coins in uptrends.
A player that loses money alone at double costs is left out.

## Teams
Every team of 3 to 6 players with **at least 2 new ones**, equal risk, sized monthly. Limits: 60% of the account in fees, 2 times the account in everything else.
Changed from round 4: money counts towards the limit only on days with an open position.

## How closely may a team move with the Bitcoin bot?
Daily results move together at **0.30 or less** with the bot (1 = identical; the first team was 0.97), and 0.60 or less with holding Bitcoin.
The bots are not in any team, so leaving the bot out is already the test.

## Pass bar on old prices (July 2018 to 2022)
Without the bot some teams can't reach a 20% drop within the limits. So the team, the bot and holding are compared **at the team's own worst drop**, 20% at most.

| | Group 1: as strong as the first team | Group 2: calmer team |
|---|---|---|
| Growth | At least 90% of the first team's | At least 20% a year |

Both groups must also: grow at least 1.1 times as fast as the bot and faster than holding Bitcoin or the Nasdaq, at the same drop; still beat the bot with double costs and with half the fees; have half or more of their neighbours ahead of the bot; make 50 or more entries a year; beat the bot in 80% of 1,000 reshuffled histories; and differ from the four earlier teams and from each other (0.80 or less, at least 2 players).
At most 5 per group are locked, in order of the middle growth of their neighbourhood.

**Only group 1 counts towards the 5 to 10 teams.** Group 2 is there because a calm team can still be a good partner.

## One check on 2023 to 2025
As before, at the same drop: 1.1 times the bot, ahead of holding, ahead of the bot with double costs and half fees, 90% of reshuffled histories, a profit every year, and still 0.30 or less with the bot. Any miss is a miss.

## Luck
The search is repeated 40 times with players that earn nothing.

## Platforms (checked today, not advice)
| Players | Platform | For a South African resident |
|---|---|---|
| US funds and bonds, selling short | A broker with US stock exchange access and borrowing, such as Interactive Brokers | [Accepts South Africans](https://sashares.co.za/interactive-brokers-review/), with borrowing. Not confirmed: selling short, and each fund |
| Fees and coins | A crypto exchange with never-ending futures | [VALR](https://www.financemagnates.com/forex/valr-secures-fsca-approval-for-crypto-cfds-derivatives-in-south-africa/) got a South African licence that covers them in October 2025. [Binance](https://www.itweb.co.za/article/binance-adds-tradfi-perpetuals-amid-sa-expansion/O2rQGqAEjQ6qd1ea) offers futures there through a licensed partner. Not confirmed: which coins |

## Traps
- **The seal on 2023 to 2025 is fairly good for the new players** (never scored here), weaker for the nine older ones, and how US funds did in those years is public knowledge.
- **The fear premium can lose most of its money in a day.** The fund lost about 90% on 5 February 2018, just before our test starts, and was then made half as strong. Equal risk only partly guards against that.
- Fees hide the risk of an exchange failing. Most players have no hard stop here; a real bot needs one.
- One account can't hold everything: two platforms mean the money is split.
- Taxes, and the 0.5% a year assumed for borrowing the wild stocks, are rough or missing.
- Luck: more teams than ever, but they share 16 players.
- 2026 stays locked.
- At 10 to 100 times the size, the smaller coins' fees and the S&P 500 opening and closing trades suffer first.
