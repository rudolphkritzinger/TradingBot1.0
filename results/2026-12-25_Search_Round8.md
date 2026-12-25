# Search round 8: strong companies, no coins, 35 years. One team locked, and it missed

25 December 2026. [Plan](plans/2026-12-25_Search_Round8_plan.md) · script `backtests/team_round8.py` · numbers: [1990 to 2012](2026-12-25_Search_Round8_practice.json), [check](2026-12-25_Search_Round8_check.json) · extra look: `research/team_round8_details.py`

## In plain words
We asked which kind of company did best, and whether a simple rule beats just holding them. The winners swapped places after 2012, so "buy last period's best kind" is not an edge. One team beat holding easily on 1990 to 2012, and then fell well behind holding from 2013 on.

## Which kind of company did best?
Just holding, dead companies included. Growth a year above the cash rate, with the worst drop:

| | 1990 to 2012 | 2013 to August 2025 |
|---|---|---|
| Strongest small stocks | **10.9%** (drop 60%) | 10.8% (drop 49%) |
| Strongest big stocks | 7.1% (52%) | 11.6% (34%) |
| Most profitable companies | 6.5% (48%) | 13.7% (31%) |
| All US stocks | 5.3% (59%) | 12.8% (34%) |
| Popular growth stocks | 5.1% (64%) | 15.5% (32%) |
| **Fastest-growing companies** | **3.4%** (77%) | 14.5% (40%) |
| Nasdaq 100 fund (from March 1999) | about 0% (85%) | **18.0%** (36%) |

- **The first became last, and the last became first.** The strongest small stocks went from best to worst, the Nasdaq the other way. The fastest-growing companies lagged for 23 years, then beat the market.
- The Nasdaq number for 1990 to 2012 starts at the top of a bubble and counts the years before 1999 as zero.

## The team
1,008 teams on 1990 to 2012; 992 grew faster than holding at the same drop. One was locked: **fastest-growing companies in uptrends, strongest small stocks in uptrends, 5 strongest of 49 industries, Fed decision days, US stocks around month end.**

| At the same 20% worst drop, above cash | 1990 to 2012 | 2013 to August 2025 |
|---|---|---|
| Team | **10.6%** | **5.4%** |
| Best of holding US stocks or the Nasdaq | 1.9% | 9.8% |
| At double costs | 7.1% | 2.2% |
| Ahead of holding in reshuffled histories | 99% | 9% (needed 90%) |
| Years with a profit | | 10 of 13 |

It missed three of four lines. From July 2018 to August 2025 it grew 4.8% a year, and the Bitcoin bot 36.5% at the same drop. It does not move with the bot at all (-0.01).

## Why
Gain a year above cash at full size:

| Member | 1990 to 2012 | From 2013 |
|---|---|---|
| Fastest-growing companies in uptrends | 4.5% | 12.3% |
| Strongest small stocks in uptrends | 8.6% | 6.4% |
| 5 strongest of 49 industries | 11.6% | 13.4% |
| Fed decision days | 1.7% | **0.1%** |
| US stocks around month end | 3.0% | **0.3%** |

1. **Both calendar ideas stopped working.** Equal risk gives them a lot of the money, so they held the team back.
2. **Trend rules help in long crashes** (2000 to 2002, 2008). Since 2013 most falls were short, and the rule often sold low and bought back higher.
3. Holding was simply very good after 2012.

## What was checked
- Hiding the future changes nothing in any player's past.
- Luck: 0 of 40 searches with players that earn nothing locked a team. It did not warn us, for the third time.
- Separate sums for two players give the same numbers (8.57% and 11.65% a year).
- 2026 was not used, and the files end in August 2025.
- The company groups that no locked team used (popular, profitable, strongest big stocks) were looked at for 2013 to 2025 only as plain holding.

## What this means for "build a bot around a strong fund"
Holding such a fund is fine as an investment, but the rule on top added nothing after 2012. And at the same worst drop, no fund here came near the Bitcoin bot.
