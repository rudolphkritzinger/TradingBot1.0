# Plan: search round 40, let news about the economy decide when to hold shares

Written 26 December 2026, before any result was seen. Script: `backtests/economy_round40.py`. Every number here is Claude's choice unless it links to a source.

## In plain words
Shares dip often, but the long, deep falls mostly come with a recession. Our Nasdaq rule sells whenever the price drops below its long average, so it often sells for nothing, like leaving the house each time the smoke alarm beeps over burnt toast. Here we only leave when there is also smoke: when news about jobs, building or lending has turned bad too.

**This idea isn't ours.** Mixing a trend rule with economic figures has been described publicly for years, by people who knew how 2008 went. So the check below is weaker proof than it looks.

## The four players
All own US shares, and go to cash only if the price is below its 200-day average **and** their own alarm is on.

| Player | Its alarm | Main setting | Neighbours |
|---|---|---|---|
| Jobs | unemployment well above its lowest of the past year | 0.30 points | 0.20; 0.50 |
| Claims | new requests for unemployment money above their lowest of the past year | 15% | 10%; 25% |
| Building | building permits below their highest of the past year | 15% | 10%; 20% |
| Lending | short loans cost more than long ones at some time lately | past 12 months | 6; 18 |

That is 12 versions.

- **Shares:** all US companies together, dividends included, as in [round 8](../2026-12-25_Search_Round8.md). A simple S&P 500 fund comes very close.
- **Nothing known too early:** unemployment is used as it was first published. The others were revised a little later, which flatters them. Each figure counts only after its real delay: a week for claims, 10 to 25 days after the month's end for the others, 3 for interest rates.
- **Decided** at the last close of the week, traded at the next close. In cash we earn the interest of short government loans.
- **Costs, worked out before any result:** 0.05% per switch, less than 0.1% a year.
- **Few decisions:** 9 to 36 periods in cash in 37 years, against 59 for the plain price rule. That is very little evidence.

## Prices
- **Search:** 1968 to 2004, with six recessions.
- **One check, only for a locked team:** 2005 to August 2025, with two recessions (2008 and 2020) and the fall of 2022. Trend rules were scored on some of these years before, economic news never was ([price ledger](../../docs/price-ledger.md)).
- **2026 stays locked.**

## Pass bar
Teams of 1 to 4 players, at most 3 locked. They move with shares, so they can't be helpers for the Bitcoin bot and only the bar of a star counts:
- gain for the risk of at least 0.70, which is hard for shares alone;
- growth above cash at least 1.1 times holding US shares at the same 20% worst drop, ahead at double costs too, and at least half the neighbours ahead;
- **growth at least 1.1 times the plain 200-day price rule,** because we already have that one;
- one day late, at least half the growth is left.

**The check, once:** 1.1 times holding, ahead at double costs, 1.1 times the plain price rule, and half the growth left one day late.

**To count towards the 5 to 10 teams** it must also beat the Bitcoin bot by 1.1 times at the same worst drop. Shares alone almost certainly can't. The real use would be a better player in place of the Nasdaq rule in the teams.

**Luck:** the same search is repeated 40 times with players that earn nothing.

## Traps
- **Everybody knows 2008.** A rule that sits out recessions is bound to look good there.
- **A crash without a recession,** as in 1987 or 2022, is not covered, or only by accident.
- **At 10 to 100 times the size:** no problem. This is the easiest idea so far to run with a lot of money.
- **Platform:** any broker with an S&P 500 fund.
