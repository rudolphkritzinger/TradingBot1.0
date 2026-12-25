# Plan: search round 7, players from new sources

Written 25 December 2026, before any result of the eight new players or their teams was seen. Script: `backtests/team_round7.py`.
Rudolph: keep searching until there are 5 to 10 teams about as good as the first, on any platform, without leaning heavily on the Bitcoin bot. There are 4 so far, and all 4 lean on it.

## In plain words
Most earlier players made money when something went up for a long time. That is why they tend to do well and badly together. This round brings in players that earn from other things, such as the price of fear, twin funds that drift apart, and company takeovers.

## The eight new players
One fixed rule each, nothing tuned. All are US funds.

| Player | Rule | Why it could pay |
|---|---|---|
| Near against far fear | Own futures on far-away fear (VIXM), sell futures on next month's fear (VIXY), sized so a jump in fear cancels out | People overpay most for crash insurance that starts now |
| Near against far oil | Far oil futures (USL) against near ones (USO), on the side that won the past 60 trading days | Big oil funds must roll their futures every month, and shortages last |
| Twin funds | Six pairs of near-identical funds. When a gap is 2 of its usual swings wide, bet on it closing; out when closed or after 60 trading days | The two own nearly the same things |
| S&P 500 around month end | Own it for the last trading day of a month and the first 3 of the next | Salaries and pensions are invested then |
| S&P 500, less when wild | Smaller when the past 20 days were wild | Wild times have not paid extra |
| Strong against weak countries | 5 best of 23 country funds over 12 months against the 5 worst | Slow trends, market moves mostly cancelled out |
| Takeover fund | Hold a fund that buys companies being taken over (MNA) | Paid for the risk that a deal fails |
| Professional trend funds | Equal money in WTMF, FMF and, once it exists, DBMF | They follow trends in many futures markets |

Twins: Australia and Canada, Germany and France, two bank funds (KRE, KBE), two home builder funds (ITB, XHB), two oil company funds (XOP, XLE), two property funds (IYR, VNQ).

**Costs:** 0.02% a trade, 0.10% for the six quiet funds. Selling short costs 5% a year for VIXY, 3% for USO and USL, 1% for the rest. These are my estimates, not broker quotes.

I also wanted to test the day before US interest rate decisions. The official list of dates can't be reached from here, so it is left out.

## Teams
Every team of 3 to 6 with **at least 2 new players and at most one coin bot**. The other members come from rounds 4 and 5. Players that lose money alone at double costs are out. Equal risk and the same limits as before.

## Pass bar on old prices (July 2018 to 2022): the bar of rounds 5 and 6
At the same worst drop (20% at most), a team must:
1. grow at least 90% as fast as the first team, 1.1 times as fast as the bot, and faster than holding Bitcoin or the Nasdaq;
2. still beat the bot at double costs, and at half the fees;
3. have half or more of its neighbours ahead of the bot, and 50 or more entries a year;
4. beat the bot in 80% of 1,000 reshuffled histories;
5. move with either coin bot at **0.60 or less**. If it has a coin bot, it must keep **half its growth** and beat holding without it;
6. differ from the four earlier teams and from each other (0.80 or less, at least 2 players).

At most 5 teams are locked. If any is, the same search is repeated 40 times with players that earn nothing, before the check.

## One check on 2023 to 2025
At the same drop: 1.1 times the bot, ahead of holding, ahead of the bot at double costs and at half fees, 90% of reshuffled histories, a profit every year, 0.60 or less with either bot, and ahead of holding without its bot. Any miss is a miss. There will be no card this time for a near miss on old prices: round 6 showed that it didn't help.

## Platforms
All eight need a broker with US exchange access, such as Interactive Brokers, which [accepts South Africans](https://sashares.co.za/interactive-brokers-review/). Five also need selling short. Not confirmed: whether each fund can be bought or sold short from South Africa. Members that earn fees or hold coins also need a crypto exchange.

## Traps
- **This is the third search on the same old prices for teams that lean less.** The bar stays the same, and the luck count can't see an edge that is fading. Only the check years can.
- The check years are fresh for the eight new players, but not for most of their team mates.
- I know in broad lines how markets did after 2018, so picking the ideas is not blind. The three trend funds are ones that survived.
- VIXM, USL, WTMF, FMF and DBMF trade little: $0.1 to 1.5 million a day at the middle of 2018 to 2022. They are the first to break at 10 to 100 times the size.
- Selling fear or oil futures short can lose a lot in one day, and no player here has a hard stop. A real bot needs one.
- 2026 stays locked.
