# Plan: search round 51, a bot that improves on a strong fund

Written 26 December 2026, before any result was seen. Rudolph's idea: "if a top performing etf has gains of 40%, can we improve it and make it 50%?" Script: `backtests/better_fund_round51.py`.

**In plain words:** we don't look for a better fund. We take a strong one and try to get more out of it. Part A holds the same fund more cleverly. Part B leaves the fund alone and lets the Bitcoin bot trade beside it with the same money.

**The target:** 50% instead of 40% is 1.25 times as much. We ask for that at the same worst drop, because more gain by simply borrowing more is no improvement.

## Which strong fund?
Today's best AI funds are known winners, so testing on them always looks good. Fairer: each New Year, take the five that did best over the past three years, which is what "top performing" meant at that moment.
- **Old years, 1966 to 2012:** 49 kinds of US companies (chips, software, oil and so on), dead companies included. There were no such funds then.
- **Kept-aside years, 2013 to 2025:** real US funds, from the 100 most traded of each New Year.

## Part A: hold it more cleverly
| Way | What it does | Settings in trading days (main first) |
|---|---|---|
| Brake | Own each fund only while it is above its average price of the past n days, else cash | 200; 100, 300 |
| Calm | Own more in calm times and less in wild ones, between 0 and 1.5 times | swing of the past 20 days; 10, 60 |
| Both | Brake and calm together | 200; 100, 300 |

Judged at a close, traded at the next close. Costs 0.10% of what is traded, borrowed money costs 1% a year above cash. 9 versions, 3 choices.

**Bar on 1966 to 1988 and 1989 to 2012 together:** at the same 20% worst drop at least 1.25 times the growth of just holding, not behind in either half, still ahead at double costs, a day late and with both neighbours, and better than 95% of the same moves at random times. The best one is locked.
**The one check on 2013 to 2025, unchanged:** at least 1.1 times holding, ahead at double costs, 0.35 for its risk when late, 60% good years, beats 90% of random times.
**This bar answers Rudolph's question. It is not the normal bar for a team:** that also needs 0.7 for the risk and 10% a year. Something that passes here counts to the 5 to 10 teams only if it also meets the normal lines.

## Part B: the fund plus the Bitcoin bot
The plain Nasdaq fund (QQQ) all the time, and the demo bot's unchanged rules beside it. The bot's usual swing is half of the fund's (neighbours: a third, and equal), fixed on 2013 to March 2018 and never changed. The risk per trade that follows from this is shown and may not pass 2.5%.

**Bar:** in each of three stretches (2013 to March 2018, March 2018 to 2022, 2023 to 2025) at least 1.25 times the fund's growth at the same worst drop; ahead of the fund at double costs and with both neighbours; ahead in 80% of reshuffled histories; and better than putting plain Bitcoin beside the fund instead of the bot.

**There are no unseen years left for part B.** Bitcoin and the Nasdaq were both looked at up to 2026. The bot's rules were never picked on 2013 to March 2018, but we know that it did well there. So a pass means: enter the paper race on 1 January, not proven.

The chip fund (SMH) and two AI funds (AIQ, BOTZ) are shown as examples only. They were picked with hindsight and decide nothing.

## Years
2013 to 2025 is only partly unseen: the Nasdaq with a 200-day brake was scored there, and so were groups of companies ([price ledger](../../docs/price-ledger.md)). Choosing the strongest once a year and holding it more cleverly was not. 2026 stays closed.

## Traps
- **A brake looks great in long crashes** (1973, 2000, 2008) and costs money in short ones. Since 2009 most were short.
- Calm times come before some of the worst falls.
- Growth "at the same 20% drop" uses a size known only afterwards. It compares fairly, but nobody earns exactly that.
- In part B both can fall on the same day, and the bot needs a margin account next to the fund.
