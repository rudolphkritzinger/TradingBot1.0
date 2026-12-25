# Commodity currencies follow raw materials late: the one refining round

Written before the run. Rudolph chose "Refine it once" on 25 December 2026, after [search round 2](../2026-12-25_Search_Round2.md).

**In plain words:** some countries earn their money by selling raw materials. When raw materials jump and such a currency hasn't moved yet, we bet that it catches up. In round 2 that looked decent, but it
traded too rarely. So we keep the rule exactly as it was and let it trade in more currencies. Then it gets one check on years it has never seen, and that decides: Candidate or Drop.

## What changes, and why
| Change | Reason |
|---|---|
| More dollar pairs: South African rand, Norwegian krone, Mexican peso | They are also raw-material exporters. More currencies means more chances that one lags |
| The Australian, New Zealand and Canadian dollars against the yen and the euro | Japan and Europe buy raw materials, so the same story should show there, without depending on the dollar |

Nothing else changes: same eight raw materials, same signal, same 2 ATR hard stop, same entry at 17:00 London, at most 2 trades open, one per pair, strongest first.

**12 versions:** three lists of pairs (six dollar pairs; nine pairs of the three old currencies; all twelve) x raw materials move 1 or 1.5 times normal x hold 2 or 5 days.

**The rule in short:** the average 5-day move of the raw materials is more than 1 (1.5) times normal, and the currency made less than half of that move. Trade the currency in the same direction.

## Prices and costs
- **Practice:** 2005 to 2022. **The one check:** 2023 to 2025, opened once, for the locked version only. **2026:** not used.
- Costs, round trip, % of price (assumptions, not Exness quotes): 0.015 for the three old dollar pairs, 0.025 for yen and euro pairs, 0.05 krone, 0.06 peso, 0.08 rand. No overnight fee.
- Hourly prices from Oanda ([free set](https://huggingface.co/bunqi)). Scripts: `backtests/raw_materials_v2.py`, `backtests/search_data3.py`.

## Pass bars, not changed
**To be locked, on 2005 to 2022, all of these:** profit factor (money won divided by money lost) above 1.0, and at least 1.0 at double costs · beats 80% of random on the harder comparison · at least half
of its neighbours make money · the later half of the years makes money · at least 50 trades a year. Of the versions that pass, the one with the best middle profit factor of itself and its neighbours
is locked; on a tie, the first in the list above.

**If none passes, the idea is a Drop** and 2023 to 2025 stays closed.

**The check, 2023 to 2025, all of these:** profit factor 1.2 or more · 150 trades or more · worst drop 15R or less · beats 95% of random · all 3 years profitable. (R = the amount risked on one trade.)
- **All five: Candidate, waiting for 2026.** I ask Rudolph before using 2026.
- **Any miss: Drop.** No second round.

**Random comparisons:** 300 runs with the same signals moved to other dates, and 300 coin flips per month for the direction. The harder one counts.

## Traps
- **The old three pairs already looked good on 2005 to 2022, and that is why we are here.** Practice results will flatter the idea. Only the check counts.
- The evidence outside our own tests is weak: the lagged effect [comes and goes](https://www.nber.org/papers/w17998.pdf).
- More pairs are not more proof. The same two or three currencies sit in most of them, so two open trades are often one bet.
- Breakout ideas were already scored on some of these pairs' 2023 to 2025 prices. This idea bets for another reason, but the seal is a little weaker.
- Not every pair may be on Exness, and swap-free is not confirmed for them.
- At 10 to 100 times the size, the rand and peso break first: wider spreads, and gaps at night.

Tries: 12. Total would go from 564 to 576. Nothing here touches the demo bot, bot code or risk limits.
