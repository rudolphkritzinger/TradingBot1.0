# Search round 28: get paid for waiting in 48 markets. Strong until 2009, three teams locked, all three missed

25 December 2026. [Plan](plans/2026-12-25_Search_Round28_plan.md) · script `backtests/paid_round28.py` · numbers: [1990 to 2009](2026-12-25_Search_Round28_practice.json), [check](2026-12-25_Search_Round28_check.json) · extra looks: `research/paid_round28_details.py`

## In plain words
Owning whatever pays you for waiting, in six kinds of market at once, looked strong on the old prices, and in every group. On the check it kept working for about five years, and then stopped: from 2015 to March 2024 it earned almost nothing. All three locked teams missed, both as a star and as a partner.

## 1990 to 2009, main settings
Gain for the risk taken, and growth at a 20% worst drop.

| Player | With costs | Double costs | Growth a year | Neighbours, with costs |
|---|---|---|---|---|
| Paid, or stay out | **1.19** | 1.09 | 10.0% | 1.20; 1.14 |
| Own everything | 0.82 | 0.70 | 4.0% | 0.87; 0.75 |
| Paid for waiting | 0.79 | 0.59 | 6.0% | 0.79; 0.62 |
| Danger pays | 0.26 | 0.07 | 1.8% | 0.57; 0.38 |
| Cheap for years | -0.40 | -0.54 | -0.7% | -0.33; -0.54 |

Holding the S&P 500 future had 0.27 and grew 1.3%. Of 15 teams, 13 met the bar of a star and 8 that of a partner.

## The check, 2010 to March 2024, once
| Locked team | Gain for the risk, before | On the check | Growth at a 20% drop | Moves with the S&P 500 | Better with the bot? |
|---|---|---|---|---|---|
| Paid + paid or stay out + own everything | 1.23 | **0.35** | 2.0% | 0.33 | No |
| Paid, or stay out | 1.19 | **0.41** | 2.3% | 0.31 | No |
| Paid + own everything + danger pays | 1.05 | **0.40** | 2.7% | 0.38 | No |
| *Needed* | | *0.70 as a partner* | *7.3% as a star* | *0.30 at most* | *Yes* |

Holding the S&P 500 grew 6.6% at the same drop. Each team met only the line on profitable years (60% to 73%).

## Why
Gain for the risk of "paid, or stay out", per group:

| | Bonds | Shares | Currencies | Metals | Energy | Farm |
|---|---|---|---|---|---|---|
| 1990 to 2009 | 0.68 | 0.65 | 0.51 | 0.63 | 0.68 | 0.35 |
| 2010 to March 2024 | 0.47 | 0.24 | -0.32 | 0.23 | 0.00 | 0.51 |

- **It faded, it didn't just have bad luck in one place.** Five of the six groups got worse. By five years: 0.92 (2010 to 2014), 0.10 (2015 to 2019) and 0.09 (2020 to March 2024).
- **Bonds carried what was left.** Without them the check would have been 0.14.
- That matches round 14, where high against low interest currencies missed its check too.

## What was checked
- Hiding the future changes nothing in the past, for all five players.
- A second, plain calculation gives the same daily results.
- **0 of 40** searches with players that earn nothing locked a team. So the old result was no fluke of the search. The income was probably real, and then went away.
- The plan didn't say whether a team that meets both bars sits both exams. I wrote down that it does before the check. It made no difference.
- **Costs are a guess:** half the spread of 2024, doubled.

## What it means
**Grade: Drop**, 15 versions. Still four teams. The years 2010 to March 2024 are now used for this kind of idea.

This is the same story as the bond auctions of [round 24](2026-12-25_Search_Round24.md): 20 strong years up to 2009, then a fade. From now on I pick ideas on years that include at least part of 2010 to 2019, so that ideas that have already faded don't reach a check.
