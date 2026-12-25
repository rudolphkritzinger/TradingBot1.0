# Search round 30: trading around big funds that must rebalance. One near miss, refined, dropped

26 December 2026. Plans: [first pass](plans/2026-12-26_Search_Round30_plan.md), [refining round](plans/2026-12-26_Search_Round30b_plan.md) · script `backtests/rebalance_round30.py` · numbers: [first pass](2026-12-26_Search_Round30_practice.json), [refining round](2026-12-26_Search_Round30b_practice.json)

## In plain words
Pension funds with a fixed mix must sell whichever rose, shares or bonds. We traded around that. Month end earned a little in most years, but too little for its risk. And when every trade came one day later, more than half of it was gone. Nothing was locked, so 2015 to March 2024 stays unopened for this kind of bet.

## First pass, 1997 to 2014
Gain for the risk taken, after costs. A helper needed 1.0, a star 0.70.

| Player | Main setting | Double costs | Neighbours |
|---|---|---|---|
| Month end | **0.46** | 0.30 | 0.17; 0.28 |
| Currency hedge | 0.42 | 0.34 | 0.73; 0.32 |
| Pressure gone | 0.31 | 0.21 | 0.26; 0.32 |
| Mix is off abroad | 0.13 | -0.03 | -0.05; 0.02 |
| Mix is off | 0.09 | -0.12 | -0.07; -0.03 |
| Wild markets | -0.33 | -0.49 | -0.12; -0.34 |

The best team, the first three together, had 0.69.

## The refining round, same years
Month end and the days after it now ran in three countries, the currency player looked at both sides, and the bet was spread over several windows of days.

| Team | Gain for the risk | Double costs | One day late (0.50 needed) | Growth at the size allowed |
|---|---|---|---|---|
| All three | **0.76** | 0.56 | 0.35 | 4.2% a year, worst drop 17% |
| Month end + pressure gone | 0.74 | 0.57 | 0.33 | 6.2%, worst drop 20% |
| Month end + currency hedge | 0.70 | 0.52 | 0.34 | 3.9%, worst drop 16% |
| Holding the S&P 500 future | 0.32 | | | 1.6%, worst drop 20% |

- **None reached 1.0,** so none is a helper.
- **All three met the star line,** but only because holding did so badly in these years. All three then missed the line for trading one day late.

## Why the "one day late" line matters here
The prices of shares and bonds in these files aren't from the same minute. In some years the bond price may be from earlier in the day than the share price that tells us what to do. That flatters a rule that decides and trades at the same close. I can't tell from these files how much of the profit is real and how much comes from this.

## What was checked
- Hiding the future changes nothing in the past, for all nine players.
- 0 of 40 searches with players that earn nothing locked a team, in either pass. That count leaves out the one-day-late line, so it is on the strict side.
- A separate, much simpler calculation of the US month-end bet, without costs, gives 0.59 over 215 months, with 62% of them won. So the small effect is there.
- Costs were worked out before any result. They are a guess: half the spread of 2024, doubled.

## What it means
**Grade: Drop**, 27 versions (18 and 9). Still four teams.

The month-end part we already use, US bonds in the last 3 days, stays in the first team. This round gives no reason to add more of it.
