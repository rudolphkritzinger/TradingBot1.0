# Plan: search round 38, US companies that are suddenly busy, in and out the same day

Written 26 December 2026, before any result was seen. Scripts: `backtests/busy_round38.py`, `backtests/busy_data.py`. Every number here is Claude's choice unless it links to a source.

## In plain words
Imagine a shop with a queue around the block at nine in the morning. Something is going on. Some days a company trades many times more than usual in its first five minutes, mostly because of news. Big investors can't buy all they want in five minutes, so the first move may go on. We join it, with a stop, and are out before the closing bell.

[A study published in February 2024](https://www.alexandria.unisg.ch/server/api/core/bitstreams/3c2989c4-688d-4d78-8a71-f02690990d51/content) found a gain for the risk of [2.81 a year on 2016 to 2023](https://ideas.repec.org/p/chf/rpseri/rp2498.html). As far as I can see it counted the broker's fee, but not the gap between buying and selling prices. [A repeat of a sister study on five indices](https://www.mql5.com/en/blogs/post/776235) found that costs ate the whole profit.

**First idea, dropped without a test:** profit from the swap-free Exness account. Exness [can withdraw that status](https://get.exness.help/hc/en-us/articles/4402341895570-Swap-free-status) from people who regularly hold large positions overnight, so the idea would live on breaking the spirit of its own condition.

## The four players
All trade at most 20 companies a day, long or short, and never hold overnight.

| Player | What it does | Main setting | Neighbours |
|---|---|---|---|
| Busy | the 20 busiest: follow the break of the first five minutes, with the study's tight stop | stop at 10% of a usual day's range | 5%; 20% |
| Roomy | the same, with a wide stop | 50% | 30%; 100% |
| Quiet | bets against a jump at the open that hardly anybody traded on, stop at 50% of a usual range | jump of 50% of a usual day's range | 30%; 80% |
| Late | the 20 busiest: follow the day's move into the close, stop at 20% | last 30 minutes | 15; 60 |

That is 12 versions. "Busy" means the money traded in the first five minutes against the same five minutes of the past 14 days.

- **Which companies:** over $5, over 1 million shares a day, a usual day's range over $0.50, as in the study. That leaves 711 to 1,030 companies a day. Companies that later disappeared are in.
- **Size:** if all 20 stops are hit, we lose about 1% of our money, plus costs. At most $4 in stocks for each $1 of ours, during the day only.
- **Short selling** is skipped when a company fell 10% yesterday or already this morning, because then the exchange restricts it.
- **Fills:** a stop order is filled at its level, or worse if the minute starts beyond it. If the minute of entry also touched our stop, I count a loss. The kinder reading is shown beside it. If the verdict hangs on that, I look up the single trades of those minutes for every such case.
- **Costs:** I measured the gap between prices for 600 random busy moments: usually 0.09% of the price, 3.5% of a usual day's range on average and about 5% in the first minutes. I use 4.5%, half of it at each order, plus half a cent a share. Double costs means twice that.

## Prices
- **Search:** February 2016 to 2020.
- **One check, only for a locked team:** 2021 to 2025, not downloaded yet. The study has seen 2021 to 2023, so I also ask for a gain for the risk of 0.5 after 17 February 2024.
- 2026 is never downloaded.

## Pass bar
Teams of 1 to 4 players, at most 3 locked. Days without a trade count as zero and stay in the score.

**As a helper for the Bitcoin bot:** gain for the risk 1.0 or more, 0.7 at double costs, 0.8 for the middle neighbour, at most 0.30 alike with the S&P 500, a profit in 60% of the years.
**As a star:** gain for the risk 0.70, growth at least 1.1 times holding the S&P 500 at the same 20% worst drop, ahead at double costs too, and at least half the neighbours ahead. No sizing up beyond the size above.
**Both:** 0.5 or more with every order one minute late.

**The check, once.** A helper needs 0.7, and 0.5 at double costs, at most 0.30 alike with the S&P 500 and the Bitcoin bot, a better result for the bot beside it, a profit in 60% of the years, 0.35 one minute late, and 0.5 after the study came out. A star must grow 1.1 times holding, and beat it at double costs. A team that meets both bars sits both exams.

**Luck:** the same search is repeated 40 times with players that earn nothing.

## Traps
- **Costs are the whole question.** With a tight stop, one trade's costs are about half of the money at risk.
- **The study chose its rules on these same years,** so a good score here is no proof. Only the check is.
- **Halts:** a busy company can be paused and reopen far beyond our stop.
- **Platform:** a US stock broker with fast orders, such as Interactive Brokers. Not Exness.
- **At 10 to 100 times the size,** our own orders would move the price in the first minutes.
