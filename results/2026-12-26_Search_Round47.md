# Search round 47: a mix that predicts nothing. One mix locked, and it missed its check, dropped

26 December 2026. Plan: [round 47](plans/2026-12-26_Search_Round47_plan.md) · script `backtests/mix_round47.py` · numbers: [2013 to 2022](2026-12-26_Search_Round47_practice.json), [the check](2026-12-26_Search_Round47_check.json)

## In plain words
Shares, long US bonds, gold and a little Bitcoin, with less money in the wilder ones and only while they rise, beat holding Bitcoin on the old years. On 2023 to 2025 it made money every year, but less than simply holding at the same worst drop. So it's a decent savings mix and not an edge.

## The locked mix: equal worry with a brake (200 days)
| At the same 20% worst drop | 2013 to March 2018 | April 2018 to 2022 | **Check: 2023 to 2025** |
|---|---|---|---|
| Growth a year | 39.2% | 12.6% | **32.4%** |
| Best of holding Bitcoin or the Nasdaq | 25.9% | 6.6% | **37.3%** |
| Gain for the risk | 2.18 | 0.88 | 1.24 |

- **Missed:** growth (at least 1.1 times holding), still ahead at double costs, and beating 90% of random mixes. It beat only 17%: my way of choosing sizes was worse than most random sizes of the same four things.
- It moved with the Bitcoin bot at only 0.06, and with holding (Bitcoin or the Nasdaq) at 0.65.
- Growing 32% at a 20% drop needs borrowed money. Without any, such a mix grows far more slowly.
- Holding is counted here on fund trading days, above cash, so it differs a little from other rounds.

## What was checked
- A second, plain calculation gives the same gain for the risk on all three stretches (2.18, 0.88, 1.24).
- Hiding the future changes nothing, for all 9 versions.
- **Luck: 17 of 40** searches with random mixes locked something too. The line was softer on purpose (beat 50% of random mixes instead of 95%), and this count shows that passing the old years meant little here.

## What it means
**Grade: Drop**, 9 versions, 1 locked, 0 passed. Still four teams. 2023 to 2025 is now used for mixes of these four things. A softer line on old prices only spends unseen years, so I won't soften it for a single round again.
