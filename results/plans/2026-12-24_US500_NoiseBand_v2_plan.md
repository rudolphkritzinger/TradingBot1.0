# US500 noise band, refining round (v2): plan

Written 2026-12-24, committed before any version was run on the older prices. Rudolph asked for Plans A and B together (09:55 UTC);
this is Plan B's "test another idea", chosen by Claude. It is the idea's **one** refining round. Grade rules: [three grades](2026-12-23_Three_Grades_plan.md).
Every choice below is Claude's.

**In plain words:** every day the US500 wobbles a bit, like a dog on a leash. We only trade when it pulls much harder than usual for that time of day,
and follow it until the close. It worked in 2024 and not in 2025. Here we try a few repairs on 2005 to 2015, pick one, lock it, and run it once on 2016 to 2023.
**What would prove it wrong:** following big moves on older prices does no better than the same trades on random days.

## The lead and its weaknesses
Every hour from 10:00 to 15:00 New York: buy if the price is above the band, sell if below. Band = the higher (or lower) of today's open and yesterday's
close, plus (or minus) 1.5 times the average move from the open at that time of day over the last 14 sessions. Hard stop one band width away.
Out when an hourly check finds the price back inside the band, or at 15:58.
([v1 results file](../runs/2026-12-15_US500_NOISE_v1.json), version `L14_s60_w1.5`): PF 1.30 on 213 trades, +23.7R, beats 96% of random directions.
(PF, profit factor = money won divided by money lost. R = the amount risked on one trade.)

Counted from that file's trade list:
1. **One good half-year.** July to December 2024 made +30.2R; the other three half-years lost 0.4R, 2.5R and 3.6R.
2. **A handful of trades carry it.** Without the best 5 trades the total is -10.2R.
3. **All profit comes from trades still open at the close** (+81.6R). Trades closed early by the hourly check lost 4.9R, and stops lost 52.9R.
4. **Costs bite.** At double costs PF falls to 1.17.

Second entries on the same day did about as well as first ones, so "one trade a day" is not tried.

## Changes, each with its reason (12 versions, 3 x 2 x 2)
| Rule | Options | Reason |
|---|---|---|
| Early exit | back inside the band (as now) / hard stop only, else hold to the close / back inside the band **or** through the day's average price | Weakness 3: early exits lost money, so either drop them, or use the tighter one from the published study |
| Which days | all (as now) / only when the last 14 sessions' average daily range is above its own middle value of the last 200 sessions | Weaknesses 1 and 4: in quiet markets moves are small next to the costs |
| Band width | 1.5 (as now) / 2.0 | Weakness 4, and the idea itself: with a 14-day average, wider bands had the higher PF on the hourly checks (1.18, 1.20, 1.30) |

Unchanged: 14 sessions, hourly checks, hard stop of one band width, last entry at the 15:00 check, always flat at the close, no overnight fee.
The day's average price is the plain average of the one-minute prices since 9:30, because the Oanda file has no volume.
All versions start after 200 sessions, so they cover the same dates.

## Prices
| Part | Dates | Source | Used for |
|---|---|---|---|
| Seen | Dec 2023 to 2025 | Exness US500m | Where the lead came from. Not used to pick |
| Refining | Oct 2005 to 2015 | Oanda SPX500 1-minute | Pick one version |
| **Unseen check** | Oct 2016 to 13 Dec 2023 | SPY fund 1-minute, Alpaca | One run of the picked version |
| 2026 | 2026 | Exness US500m | Only if the check passes, once, and only after Rudolph says yes |

Data check first: SPY has to reproduce the lead's own trades on the seen dates, otherwise stop.

**"Unseen" is weaker here than for the gap fade.** We have never run this idea on 2005 to 2023, but the
[published study](https://alexandria.unisg.ch/server/api/core/bitstreams/a99aba00-f967-49b3-aceb-f544dc386e0b/content) it comes from was built on SPY from 2007 to 2024,
and I have read its yearly results (2016 and 2017 lost, most other years gained). So a **fail** counts fully, while a **pass** still needs 2026, the first prices
neither the authors nor we have used for this idea.
The study also assumes slippage of $0.001 a share, a tiny fraction of Exness's spread. That gap is what this test measures.

## Costs
As in the [gap fade round](2026-12-23_US500_GapFade_v2_plan.md): spread 0.011% of price per trade, slippage 0.0018% per side. Shown second: double costs and no costs.

## Random comparisons (2,000 runs each)
- **Random direction:** same trades, coin-flip side, each side with its own hard stop.
- **Random days:** every trade is copied to a random day: same clock time, side, holding time and stop in band widths. This shows whether the big move matters.

## Step 1: pick on 2005 to 2015
A version qualifies if PF is above 1.0, it beats 80% of **both** random comparisons, half or more of its neighbours (one rule
different) have PF above 1.0, and it trades 21 or more times a year (or the check can't reach 150 trades).
Pick the qualifier with the best median PF of itself and its neighbours. **None qualifies: Drop, and the unseen prices stay unused.**

## Step 2: the check on 2016 to 2023, once. All must be true
1. PF 1.2 or more
2. 150 or more trades
3. Worst drop 15R or less
4. Beats 95% of random directions
5. Beats 95% of random days
6. Total R above the same trades always long
7. Three quarters of the years profitable, rounded up (years with 6 months or more)

All met: ask Rudolph for the one 2026 check (profitable, PF 1.1 or more); passing that too makes it a Candidate. A miss is a **Drop**, with no second round.

## Traps
- **Tries:** 12 more, on top of the count in STATUS.md (424 when this was written). Picking the best of 12 flatters step 1; only step 2 counts.
- **Look-ahead:** the band and the day filter use only earlier sessions; a trade enters at the price of its own check.
- **Few big winners:** a result that hangs on 5 trades is fragile, so the total without the best 5 is reported.
- **What would hurt first at 10 to 100 times the size:** slippage. Everyone who follows big moves buys at the same half-hours, in fast markets.
