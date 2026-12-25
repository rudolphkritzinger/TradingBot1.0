# Plan: search round 19, selling Bitcoin for a later date

Written 25 December 2026, before any result was seen. Script: `backtests/dated_round19.py`, data: `backtests/dated_data.py`. Every number here is Claude's choice unless it links to a source.

## In plain words
Some people bet on Bitcoin with borrowed money. They agree today to pay, say, $102,000 in three months for a Bitcoin that costs $100,000 now. We buy the coin today and sell it to them for that later date. The $2,000 is known from the first day, whatever Bitcoin does. It needs only a few trades a year.

This is a cousin of the funding fees our teams already collect ([round 3](../2026-12-25_Search_Round3.md)). The difference: a fee changes every eight hours and can turn against us, while this premium is fixed at the start.

## The five players

| Player | Sells |
|---|---|
| Bitcoin, about three months | the Bitcoin future with 60 to 200 days left, nearest to 91 |
| ETH, about three months | the same for ETH |
| Bitcoin, about one month | 20 to 59 days left, nearest to 35 |
| ETH, about one month | the same for ETH |
| The best paid of all | either coin, 20 to 200 days, whichever pays most a year |

- **Start only if it pays:** the premium is at least 3% a year above the interest on cash. Neighbours: 1.5% and 6%. That makes 15 versions.
- **Hold to the end,** then look again the same day. If nothing pays enough, stay in cash and look every day.
- **Prices:** real trades on Deribit in the hour before 08:00 UTC, against Deribit's official coin price at 08:00. We decide on one day's price and trade at the next day's.
- **Size:** at most $1 of coin per $1 of account. The coin itself is the deposit for the future.
- **Costs:** 0.15% to buy or sell the coin, 0.10% to sell the future, 0.025% at its end.
- **All results are above the interest on cash.**

## Prices
This kind of income was already seen on 2020 to 2025, through the funding fees. So those years can't be an exam. The older years can:
- **Search:** 2020 to 2025.
- **One check, only for a locked team:** September 2017 to 2019. ETH futures start in March 2019.
- **2026 stays locked.**

## Pass bar, stage 1
Teams of 1 to 4 players. The lines of [round 12](2026-12-25_Search_Round12_plan.md) for a partner, plus one:
- gain for the risk at least 1.0, at double costs 0.7, middle neighbour 0.8, moves with Bitcoin at 0.30 or less;
- **new: at least 2.5% a year is left above cash.** The prices can't show the biggest danger, an exchange that fails. Losing half the money once in 20 years costs about 2.5% a year.
- At most 2 are locked. A star (10% a year or more, 1.1 times holding, gain for the risk at least 0.70) is not expected.

**Check, once:** gain for the risk at least 0.7, at double costs 0.5, at most 0.30 with Bitcoin and with the bot, makes the bot better, and at least 2 of the 3 years positive.

## Stage 2, only if a partner passes the check
Six teams, written down now. The new player joins:
1. the no-coin-bot team of [round 13](../2026-12-25_Search_Round13.md);
2. the same team, in the place of the Bitcoin and ETH fees;
3. first team + helper;
4. team A;
5. team B + helper;
6. team C.

The bar is that of [round 13](2026-12-25_Search_Round13_plan.md): in both stretches of years, 1.1 times the bot, ahead of holding, double costs, half fees, reshuffles, 90% of the first team, and better than the same team without the new player. Teams 1 and 2 must also move at 0.60 or less with both coin bots. If one of them passes, it is a **fifth team**, marked "not proven on new prices". The other four can only replace their old versions.

## Traps
- **A small, steady gain looks safer than it is.** The exchange holds the coin the whole time. FTX failed in November 2022 with its customers' money.
- **The gain for the risk will look very high,** because the day-to-day swings are small. That number says nothing about the exchange.
- **2020 and 2021 paid far more than later years.** I show every year.
- **Platform:** a crypto exchange with dated futures. Whether a South African may use Deribit is not checked yet; that comes first if this passes.
- **At 10 to 100 times the size:** the premium shrinks as we sell more, first on ETH.
