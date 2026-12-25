# Plan: search round 30, trade around the big funds that must rebalance

Written 26 December 2026, before any result was seen. Script: `backtests/rebalance_round30.py`. Every number here is Claude's choice unless it links to a source.

## In plain words
Many pension funds promise a fixed mix, such as 60% shares and 40% bonds. When shares run ahead, they must sell shares and buy bonds, whether that's smart or not. It's like knowing that a neighbour sells their car every month end, whatever the price. We trade just before them, and once they are done, we bet that prices recover.

A 2025 study, [The Unintended Consequences of Rebalancing](https://www.nber.org/papers/w33554) by Harvey, Mazzoleni and Melone, describes this effect. As far as I remember, it uses US prices of 1997 to 2023; I found the paper today but did not check its years.

## The six players

| Player | What it does | Main setting | Two neighbours |
|---|---|---|---|
| Mix is off | sells US shares and buys US bonds when a 60/40 mix has drifted above 60, and the other way round | funds act at 0.5% to 2.5% drift | up to 1.5%; up to 4% |
| Mix is off abroad | the same in the UK and Germany | same | same |
| Month end | bets against whichever did better this month, shares or bonds | last 5 trading days | 3; 7 |
| Pressure gone | the opposite bet at the start of the next month | first 5 days | 3; 8 |
| Currency hedge | after a good month for US shares, foreign owners must sell more dollars: buys six currencies against the dollar | last 4 days | 2; 6 |
| Wild markets | sells US shares when rising swings force funds to cut, buys when they may add | 20 days | 10; 40 |

That is 18 versions. A bigger signal gives a bigger bet, up to a limit.

- **Decided and traded at the same close.** That means deciding a few minutes earlier in real life. So every team must also survive with all trades **one day late**.
- **Costs, worked out before any result:** 0.2% to 1.7% a year, at a usual swing of 3% to 8% a year. Each trade pays the full spread.
- **No hard stop yet.** A bot built on this would need one, and a daily loss cap and a kill switch.

## Prices
- **Search:** 1997 to 2014, so part of 2010 to 2019 is in it, as I promised after [round 28](../2026-12-25_Search_Round28.md).
- **One check, only for a locked team:** 2015 to March 2024.
- **2026 isn't in these files.** They are the [pysystemtrade](https://github.com/robcarver17/pysystemtrade) futures prices of rounds 14 to 28. German bonds start in December 2006.

## Pass bar
Teams of 1 to 4 players, at most 3 locked.

**As a helper for the Bitcoin bot:** gain for the risk 1.0 or more, 0.7 at double costs, 0.8 for the middle neighbour, at most 0.30 alike with the S&P 500, a profit in 60% of the years.
**As a star:** gain for the risk 0.70, growth at least 1.1 times holding the S&P 500 at the same 20% worst drop, ahead at double costs too, and at least half the neighbours ahead.
**Both:** gain for the risk 0.5 or more with every trade one day late.

**The check, once.** A helper needs 0.7, and 0.5 at double costs, at most 0.30 alike with the S&P 500 and the Bitcoin bot, a better result for the bot beside it, a profit in 60% of the years, 0.35 one day late, and 0.35 without its month-end player. A star must grow 1.1 times holding, and beat it at double costs. A team that meets both bars sits both exams.

A helper doesn't count towards the 5 to 10 teams. It can make existing teams steadier.

**Luck:** the same search is repeated 40 times with players that earn nothing.

## Traps
- **The month-end player isn't new.** A close cousin did well on 2016 to 2025 in [our own test of 24 December](../2026-12-24_Pattern_round1.md). So it can't be locked alone, and the check has a line without it.
- **The study covers the check years too.** I picked the idea knowing it worked up to 2023, so even a pass is weaker proof than usual. Prices from April 2024 on would be the real test.
- **Known effects fade.** Once everyone trades ahead of the funds, the profit moves earlier or disappears.
- **Shares and bonds fell together in 2022.** The bet assumes that money moves from one to the other.
- **At 10 to 100 times the size:** no problem, these are among the busiest futures in the world.
