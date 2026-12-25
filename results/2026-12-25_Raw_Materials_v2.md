# Raw materials currency idea, refined once: dropped

Plan, written before the run: [plan](plans/2026-12-25_Raw_Materials_v2_plan.md). Script: [raw_materials_v2.py](../backtests/raw_materials_v2.py). Numbers: [old prices](2026-12-25_Raw_Materials_v2_practice.json).

**In plain words:** we let the same rule trade more currencies, so that it would trade more often. It did trade more often, but on the new currencies it mostly lost money. If the story behind the idea
were true, it should have worked there too. So the idea is dropped, and 2023 to 2025 was never opened.

R = the amount risked on one trade. Profit factor (PF) = money won divided by money lost; above 1 is a profit.

## Result, 2005 to 2022, after costs
**0 of 12 versions met the bar.** The four strongest:

| Pairs | Raw materials move | Hold | Trades | A year | PF | PF at double costs | Beats random | Total | What it missed |
|---|---|---|---|---|---|---|---|---|---|
| Nine pairs, three old currencies | 1.5 times normal | 2 days | 761 | 42 | 1.16 | 1.08 | 96% | +20.6R | 50 trades a year |
| Nine pairs, three old currencies | 1.5 times normal | 5 days | 497 | 28 | 1.05 | 1.00 | 73% | +6.6R | Random, trades a year |
| Nine pairs, three old currencies | 1 times normal | 5 days | 1,005 | 56 | 1.04 | just under 1.00 | 84% | +12.7R | Double costs, neighbours |
| All twelve pairs | 1.5 times normal | 2 days | 785 | 44 | 1.01 | 0.92 | 87% | +2.2R | Double costs, neighbours, trades a year |

All four versions with the six dollar pairs lost money.

## Why it failed
Splitting the trades into the three old pairs and the new ones shows it. The new pairs are the fair test, because nobody had looked at them for this idea:

| Version (1.5 times normal, hold 2 days) | PF on the old pairs | PF on the new pairs |
|---|---|---|
| Six dollar pairs | 1.24 (289 trades) | **0.85** (411) |
| Nine pairs, three old currencies | 1.56 (185) | **1.06** (576) |
| All twelve | 1.40 (102) | **0.97** (683) |

Over all 12 versions the new pairs made between 0.72 and 1.06. The old pairs did well because we had picked them for doing well.

**One version missed only the line "50 trades a year". Why not let it through?** The bar was set before the run, and trading more often was the whole point of this round. It also leans on the old
pairs: on the new ones it made 1.06.

## Verdict
**Drop,** by the plan's rule. No second round. 2023 to 2025 and 2026 were not opened for this idea.

## Limits
- Costs are assumptions, not Exness quotes. The rand, krone and peso were charged two to five times more than the old pairs, which explains part of their losses, not all: see the yen and euro pairs.
- The split into old and new pairs was made after the run. It explains the verdict and did not decide it.
- At 10 to 100 times the size, the rand and peso would break first.

Tries: 12 new, 576 in total. Nothing changes for the demo bot, bot code or risk limits.
