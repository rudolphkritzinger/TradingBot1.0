# Plan: search round 42, own Bitcoin going by money and mood in the wider world

Written 26 December 2026, before any result was seen. Script: `backtests/money_round42.py`, with the book-keeping and judging of [round 29](2026-12-25_Search_Round29_plan.md). Every number here is Claude's choice unless it links to a source.

## In plain words
When it rains, the river rises, and the boats on it rise too. Money works a bit like rain: when the American central bank creates more of it, the dollar gets cheaper, interest falls and people are calm, more of it may flow into Bitcoin. We own Bitcoin while the signals are good and stay in cash otherwise. None of the signals looks at Bitcoin's own price, so they shouldn't simply copy the Bitcoin bot.

## The four players

| Player | Owns Bitcoin while | Main setting | Neighbours |
|---|---|---|---|
| Printing | the central bank's possessions are larger than some days ago | 90 days | 45; 180 |
| Dollar | the dollar is below its average | 90 days | 45; 180 |
| Rates | ten-year interest is lower than some days ago | 90 days | 45; 180 |
| Calm | the fear index is below its average | 365 days | 180; 730 |

That is 12 versions. A team of players owns part of the full amount: with two of four in favour, half.

- **Only Bitcoin.** I had also mentioned the Nasdaq and gold. I left them out, because shares guided by the economy were just tested in [round 40](../2026-12-26_Search_Round40.md), and one clean question is easier to judge.
- **Nothing known too early:** each figure counts from the day after it is out, and the dollar index a week later, because it is published once a week.
- **Decided** on Sunday, traded at Monday's close.
- **Costs:** 0.10% for every purchase or sale, with 0 to 12 full changes a year. Bitcoin itself, no overnight fee. Days in cash earn nothing and stay in the score.

## Prices
- **Two separate stretches for the search,** and a team must pass on both: 2013 to March 2018, and April 2018 to 2022.
- **One check, only for a locked team:** 2023 to 2025. Those years are unseen for this kind of idea, but other Bitcoin ideas, the bot included, were judged on them ([price ledger](../../docs/price-ledger.md)). So a pass is weaker proof than it looks.
- **2026 stays locked.**

## Pass bar, on both stretches
Teams of 1 to 4 players, at most 3 locked. At a 20% worst drop:
- growth at least 1.1 times holding Bitcoin, and at least 10% a year,
- gain for the risk 0.70 or more,
- ahead of holding at double costs,
- at least half the neighbours ahead of holding,
- **better timing than luck:** beats 80% of 1,000 copies of itself with the buying and selling moved to other dates,
- ahead of holding in 80% of reshuffled histories.

**The check, once:** the first three lines, better timing than 90% of the copies, and a profit in every year.
**To count towards the 5 to 10 teams,** it must also grow 1.1 times as fast as the Bitcoin bot at the same worst drop, and move with it at 0.60 or less.

**Luck:** the same search is repeated 40 times with players whose dates are moved by chance.

## Traps
- **The story was made up afterwards.** "Bitcoin follows the money" became popular after 2020, when both had risen together. That is why the first stretch matters.
- **Few decisions.** The central bank changed direction only a few times in ten years.
- **At 10 to 100 times the size:** no problem, it trades a few times a year.
- **Platform:** any crypto exchange, or Exness.
