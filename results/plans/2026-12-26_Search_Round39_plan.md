# Plan: search round 39, do markets repeat the same weeks of earlier years?

Written 26 December 2026, before any result was seen. Script: `backtests/season_round39.py`, with prices and sizes of [round 28](2026-12-25_Search_Round28_plan.md). Every number here is Claude's choice unless it links to a source.

## In plain words
An ice cream seller knows that July is better than January. Maybe markets have such seasons too: harvests, winter heating, holidays and tax dates come back every year. If a market usually rose in the coming four weeks of the past ten years, we own it now. If it usually fell, we sell it.

**Reason to work:** [a study](https://www.nber.org/papers/w20815) reports that prices tend to repeat the same calendar month, also outside shares. The known weakness is that everybody can read a calendar.

## The four players

| Player | What it does | Main setting | Neighbours |
|---|---|---|---|
| Repeat | owns what usually rises in the coming four weeks, sells what usually falls | past 10 years | 5; 20 |
| Against | the same, but only compared with the other markets of its group | past 10 years | 5; 20 |
| Agree | the same with 10 years, and only if the recent trend agrees | trend of 120 days | 60; 250 |
| Winter | shares, metals and energy for six months, bonds for the other six | from November | October; December |

That is 12 versions.

- **48 markets in six groups,** as in round 28: bonds, shares, currencies, metals, energy and farm goods. Each group gets the same risk.
- **Fair comparison:** a season only counts against that market's own average for all months, so that a market that always rises gets no credit for it.
- **Only earlier years count.** At least five years are needed (ten for the 20-year setting). In 1990 that leaves 25 markets, from 2010 all 48.
- **Decided** at Friday's close, traded at the next close, and only when the wish is a quarter of a full bet away.
- **Costs, worked out before any result:** 1.2% to 3.2% a year, against a usual swing of 3% to 12%. They are half the spread of 2024, doubled.

## Prices
- **Search:** 1990 to 2014, so that ideas that had already faded show up here and not in the check.
- **One check, only for a locked team:** 2015 to March 2024. Trends and pay for waiting were scored there before, seasons were not ([price ledger](../../docs/price-ledger.md)).
- **2026 stays locked.** These prices end in March 2024.

## Pass bar
Teams of 1 to 4 players that earn alone at double costs, at most 3 locked. Days without a bet count as zero and stay in the score.

**As a helper for the Bitcoin bot:** gain for the risk 1.0 or more, 0.7 at double costs, 0.8 for the middle neighbour, at most 0.30 alike with the S&P 500, a profit in 60% of the years.
**As a star:** gain for the risk 0.70, growth at least 1.1 times holding the S&P 500 at the same 20% worst drop, ahead at double costs too, and at least half the neighbours ahead.
**Both:** 0.5 or more when traded one day later, and 0.2 more than simply owning all 48 markets the same way.

**The check, once.** A helper needs 0.7, and 0.5 at double costs, at most 0.30 alike with the S&P 500 and the Bitcoin bot, a better result for the bot beside it, a profit in 60% of the years, 0.35 one day late, and more than owning everything. A star must grow 1.1 times holding, and beat it at double costs. A team that meets both bars sits both exams.

**Luck:** the same search is repeated 40 times with players that earn nothing.

## Traps
- **Ten years means ten examples.** A season seen ten times can easily be chance.
- **"Winter" is famous,** and was picked by others who had already seen the years up to about 1998.
- **Farm goods:** the seasons everybody knows, such as harvests, are already in the prices of the later delivery months.
- **Platform:** a futures broker such as Interactive Brokers, and a large account.
- **At 10 to 100 times the size:** palladium, young cattle and canola break first.
