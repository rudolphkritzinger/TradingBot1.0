# Plan: search round 16, selling insurance on Bitcoin's and ETH's swings

Written 25 December 2026, before any version was run. Scripts: `backtests/deribit_data.py`, `backtests/option_round16.py`.

## In plain words
Many people pay to be protected against a crash in Bitcoin, or for a cheap ticket on a big rise. An option is that kind of ticket. We sell the tickets and collect the money. At the same moment we buy a cheaper ticket further away, so our loss is limited from the first minute. We earn if Bitcoin moves less than people feared.

## Data
Real traded prices from [Deribit](https://docs.deribit.com/), the biggest exchange for Bitcoin options, per hour on the day we sell and per day afterwards. Bitcoin from September 2017, ETH from July 2019. Official end prices. Nothing after 2025.

## Six players, three settings each (18 versions)
| Player | What it sells | Settings: distance of the sold / bought option |
|---|---|---|
| Crash insurance, monthly | A put below the price, buys one further down | 1.0 / 2.0, 0.7 / 1.7, 1.3 / 2.6 |
| Rise tickets, monthly | A call above the price, buys one further up | same |
| Standing still, monthly | A put and a call at the price, buys one on each side | 0 / 1.5, 0 / 1.2, 0 / 2.0 |
| The same three, weekly | | same |

Distance 1.0 means as far as the market expects the price to move before the end date. It is measured at the moment of selling.

- **When:** monthly ones are sold on the last Friday of a month and run to the next. Weekly ones run from Friday to Friday. Always held to the end.
- **At what price:** only options that traded between 08:00 and 20:00 UTC that day can be chosen. Their middle price of those hours, brought to the Bitcoin price at 21:00, is the fill. If no fitting option traded, or nothing is left of the money after costs, that sale is skipped.
- **Costs:** exchange fee of 0.03% of the coin's value per option (12.5% of the option's price at most), plus 5% of the option's price, or 0.03% of the coin's value if that is more, for the gap between buying and selling. "Double costs" doubles both.
- **Risk:** each player can lose at most 2.5% of the account per sale, shared equally between Bitcoin and ETH when both are there. 2.5% is Rudolph's highest normal risk.

## Years
- **Search: September 2017 to 2021.** It holds the 2018 crash, March 2020 and the 2021 rise.
- **One check: 2022 to 2025.** It holds the Luna and FTX collapses. Never used for options.
- This is a different split from the other coin rounds, on purpose. Picking on 2020 to 2022 kept failing.

## Pass bar
As in [round 15](2026-12-25_Search_Round15_plan.md):
- **A star:** 1.1 times holding Bitcoin and the Nasdaq fund at the same worst drop, 10% a year or more, a gain for the risk of at least 0.70, ahead at double costs, half the neighbours ahead, 80% of reshuffled histories. In the check: 1.1 times holding, double costs, 90% of reshuffles, a profit in all four years. It counts towards the 5 to 10 only if it also grows 1.1 times the bot at the same drop and moves with it at 0.60 or less.
- **A partner:** gain for the risk 1.0 (0.7 at double costs, 0.8 for the middle neighbour), 0.30 or less with Bitcoin. In the check: 0.7 (0.5), 0.30 or less with Bitcoin and the bot, helps the bot, a profit in at least 3 of 4 years.

Teams of 1 to 4 players, at most 3 stars and 2 partners. Then 40 searches with players that earn nothing.

## Traps
- **Many small wins, few big losses.** Selling insurance looks good until the crash. That is why the loss is limited and the check holds two collapses.
- Quotes are not in the data, only trades. The real gap between buying and selling is a guess. In 2017 to 2019 the market was thin.
- The account is counted in dollars. On Deribit the money may have to be held in Bitcoin or ETH, which adds their ups and downs unless hedged.
- **Can a South African resident trade options at Deribit?** Not checked yet. If something passes, that comes first.
- While testing whether the address worked, one answer contained two option trades from today, with today's Bitcoin price. I asked for no other 2026 price, and it isn't used anywhere. But I have seen that one number.
- 2026 stays locked.
