# Search round 37: funds with built-in leverage. They do bleed, but the lender gets most of it, dropped

26 December 2026. Plan: [round 37](plans/2026-12-26_Search_Round37_plan.md) · scripts `backtests/leverage_round37.py`, `backtests/leverage_data.py` · numbers: [search](2026-12-26_Search_Round37_practice.json) · extra looks: `research/leverage_round37_details.py`

## In plain words
Funds that promise two or three times the daily move lose value just from adjusting every day. We bet against the up fund and the down fund together, so that their moves cancel. The bleeding is real: without a borrowing fee it would have paid 7.8% a year for the wildest pairs. But you must borrow these funds first, and at 5% a year most of the profit goes to the lender. The best player scored 0.62 for its risk, where 1.0 was needed. Nothing was locked, and 2017 to 2025 stays unopened.

## The search, July 2009 to 2016
Gain for the risk taken, after costs with a 5% borrowing fee.

| Player | Main setting | Double costs | Neighbours | One more day late |
|---|---|---|---|---|
| Wild: the third that swings most | **0.62** | -0.39 | 0.51; 0.67 | 0.65 |
| Leaky: the third that bled most last year | 0.60 | -0.50 | 0.61; 0.55 | 0.57 |
| Both: every pair | -0.51 | -2.54 | -6.31; -0.19 | -0.50 |
| Aimless: went nowhere lately | -1.21 | -3.61 | -1.34; -0.87 | -1.10 |

Growth was at most 3.2% a year above cash, against 14.5% for holding the S&P 500.

## The fee decides everything
Gain for the risk of the main settings, by yearly borrowing fee:

| | No fee | 2% | 3% | 5% | 10% |
|---|---|---|---|---|---|
| Wild | 1.53 | 1.16 | 0.98 | 0.62 | -0.30 |
| Leaky | 1.58 | 1.19 | 0.99 | 0.60 | -0.39 |
| Both | 1.44 | 0.66 | 0.27 | -0.51 | -2.46 |

So it would need a fee of 2% a year or less. An [older study](https://math.nyu.edu/inmemoriam/avellaneda/LETF_Dobi_Avellaneda_Sept2012.pdf) found 1.5% to 8.8%, and the wild pairs, where the profit is, cost most: 7.7% for silver and 8.8% for property.

## What was checked
- Hiding the future changes nothing in the past, for all four players.
- 0 of 40 searches with players that earn nothing locked a team.
- **Most of the profit came from three years:** 2011, 2014 and 2015. The worst day was 8 August 2011, -4.0% for Wild.

## What it means
**Grade: Drop**, 12 versions. Still four teams.

This isn't a hidden edge. The people who lend these funds know what they are worth and charge for it. I'd only look again if a broker showed real fees near 2% for the wild pairs.
