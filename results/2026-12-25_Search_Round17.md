# Search round 17: buying tickets on Bitcoin's and ETH's big moves. Not good enough, dropped

25 December 2026. [Plan](plans/2026-12-25_Search_Round17_plan.md) · script `backtests/option_round17.py` · [all numbers](2026-12-25_Search_Round17_practice.json) · extra looks: `research/option_round17_details.py`

## In plain words
Tickets on a big rise paid well in 2017 to 2021. But Bitcoin itself rose enormously in those years, so that is mostly just another way of owning Bitcoin. It wasn't reliably better than holding, so nothing was locked. The years 2022 to 2025 stay unopened.

## The six players, September 2017 to 2021
Main setting. At a 20% worst drop, or at the limit of 2.5% per purchase if that comes first.

| Player | Bought | Won | Growth a year | Gain for the risk | Moves with Bitcoin |
|---|---|---|---|---|---|
| **Big rise, monthly** | 80 | 36% | **21.7%** | **1.12** | 0.62 |
| Any big move, monthly | 77 | 44% | 6.3% (12.4% drop) | 0.69 | 0.32 |
| Big rise, weekly | 356 | 22% | 9.2% | 0.68 | 0.54 |
| Any big move, weekly | 308 | 35% | -0.8% | -0.04 | 0.02 |
| Big fall, weekly | 350 | 18% | -3.4% | -0.34 | -0.55 |
| Big fall, monthly | 80 | 15% | -4.3% | -0.68 | -0.61 |

Holding the Nasdaq fund grew 17.2% a year at the same drop, and Bitcoin 12.8%.

**"Big rise, monthly" cleared the first lines for a star.** It was not locked, because it stayed ahead of holding in only 54.8% of reshuffled histories, and 80% was needed. It isn't one lucky jump: without its best three months it still earned 0.83 for the risk. As a partner it moves too closely with Bitcoin (0.62, 0.30 allowed).

**"Any big move, monthly" was the clue from round 16.** It earned something every year but one, though too little: 0.69 with 1.0 needed, and 0.32 with Bitcoin.

## A mistake I found on the way
The luck counts of rounds 14, 15 and 16 were wrong. Fake players were charged the extra cost of the "double costs" line, so they always lost and were never tried. I corrected it and ran them again:

| Round | First reported | Corrected |
|---|---|---|
| 14 | 0 of 40 | **10 of 40** |
| 15 | 0 of 40 | 0 of 40 |
| 16 | 0 of 40 | 0 of 40 |
| 17 | | 0 of 40 |

So luck alone got through round 14's bar 1 time in 4. That fits what we saw: the player that got through there missed its check. No grade changes, because all of these rounds were dropped. Rounds 3 to 13 use other code for this count.

## What it means
**Grade: Drop.** Still four teams. Bitcoin and ETH options have now been tried from both sides.
