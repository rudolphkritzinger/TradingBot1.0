# Search round 39: seasons in 48 markets. Good until 2014, gone afterwards, dropped

26 December 2026. Plan: [round 39](plans/2026-12-26_Search_Round39_plan.md) · script `backtests/season_round39.py` · numbers: [1990 to 2014](2026-12-26_Search_Round39_practice.json), [check](2026-12-26_Search_Round39_check.json) · extra looks: `research/season_round39_details.py`

## In plain words
We asked if markets repeat what they did in the same weeks of earlier years. On their own, seasons gave almost nothing. Two versions looked good on the old years: following a season only when the trend agrees, and owning shares, metals and energy in winter and bonds in summer. Together they just met every line of the bar. On the check they failed clearly: 0.24 for their risk, where 0.70 was needed.

## 1990 to 2014, main settings
| Player | Gain for the risk | Double costs | Neighbours | Growth a year at a 20% worst drop |
|---|---|---|---|---|
| Winter | **0.97** | 0.87 | 0.86; 0.99 | 11.8% |
| Agree: season and trend | 0.64 | 0.31 | 0.54; 0.87 | 3.6% |
| Repeat: season alone | 0.12 | -0.31 | -0.33; 0.25 | 0.4% |
| Against: season within the group | -0.12 | -0.72 | -0.41; 0.22 | -0.3% |
| *Owning all 48 markets* | *0.73* | | | |

**Locked:** Agree + Winter, with 1.04 for the risk, 0.76 at double costs and 1.05 one day late. It met the bar of a star and of a helper, so it sat both exams.

## The check, 2015 to March 2024, once
| | Before | Check | Needed |
|---|---|---|---|
| Gain for the risk | 1.04 | **0.24** | 0.70 |
| At double costs | 0.76 | **0.09** | 0.50 |
| One day late | 1.05 | **0.26** | 0.35 |
| Moves with the S&P 500 | 0.05 | 0.22 | 0.30 at most |
| Profitable years | 76% | 60% | 60% |
| Makes the Bitcoin bot better | | **No** (1.30 alone, 1.08 together) | Yes |
| Growth at a 20% worst drop | 10.2% | **1.2%** | 6.4%, which is 1.1 times holding the S&P 500 |

It did beat owning all 48 markets, but those made next to nothing for their risk in these years (0.11).

## Why
- **The winter stopped mattering.** Looked at afterwards: until 2014, the rule scored 0.86 to 0.99 when it started in October to December, and 0.06 to 0.21 when it started in April to August. On 2015 to March 2024 every starting month gave between -0.01 and 0.46, without a pattern.
- **Seasons with trend faded too,** from 0.64 to 0.19. Farm goods and energy, where seasons make most sense, were its best groups before and lost money on the check.
- **The season scores looked like chance from the start:** they were spread exactly as wide as luck alone would spread them (0.99, where pure luck gives about 1).

## What was checked
- Hiding the future changes nothing in the past, for all four players, and one score worked out by hand agrees.
- 0 of 40 searches with players that earn nothing locked a team. So the old result was no fluke of the search, but it didn't last.

## What it means
**Grade: Drop**, 12 versions. Still four teams. 2015 to March 2024 is now used for seasons in these markets.

It's the fourth idea on futures that worked for decades and then faded, after the bond auctions, the pay for waiting and the plain trend. Patterns that anybody can read from a price list or a calendar seem to be used up.
