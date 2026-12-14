# Why five US500 intraday ideas failed (review, 2026-12-14)

Diagnostics only: no new rules tested, 2026 not loaded. Script: research/why_ideas_fail.py (build period Dec 2023 to Dec 2025).

## Finding
The ideas did not fail because of bad settings. Before any costs, the 120 settings tried were break-even on average
(median profit factor 1.02, median +0.01R per trade). Costs then take about 0.08R per trade, which turns break-even into
a median profit factor of 0.88. On 1-minute to 1-hour horizons, US500 price moves in 2024-25 behaved like a coin flip.

## Evidence
| Test | Settings | PF > 1 before costs | PF >= 1.2 before costs | PF > 1 after costs | Median PF before costs | Median PF after costs | Median cost per trade (R) |
|---|---|---|---|---|---|---|---|
| Opening range breakout | 24 | 17 | 3 | 5 | 1.07 | 0.93 | 0.090 |
| Gap fade | 24 | 15 | 3 | 7 | 1.04 | 0.90 | 0.070 |
| First 30 min predicts last 30 min | 24 | 19 | 5 | 4 | 1.11 | 0.89 | 0.073 |
| Opening drive pullback | 24 | 5 | 0 | 1 | 0.93 | 0.81 | 0.083 |
| Overnight range test | 24 | 12 | 4 | 3 | 1.00 | 0.88 | 0.104 |
| All | 120 | 68 | 15 | 20 | 1.02 | 0.88 | 0.080 |

- Variance ratio (1.0 = random walk; above = moves continue; below = moves reverse), 9:30-16:00, 2024-25:
  5 min 1.01, 15 min 1.04, 30 min 0.98, 60 min 0.97. No usable trend or reversal at these horizons.
- A 30-minute move was followed by a move in the same direction 50.5% of the time (correlation 0.02).
- Median 30-minute move: 5.1 points. Round-trip cost: 0.80 points, about 16% of a typical move.
- Year flips: several settings made money in one year and lost it in the other (e.g. overnight-range fade: 2024 +60.6R, 2025 -60.0R).

## Why
1. Price-only intraday patterns on the S&P 500 are among the most studied and most traded in the world; whatever simple edge
   they had has been competed away by faster players.
2. With almost no edge before costs, the fixed costs per trade decide the result. To pass PF 1.2 an idea needs roughly
   +0.15 to +0.20R per trade before costs; the median was +0.01R.
3. The random-entry check did its job: it caught every idea whose small profit was just luck.

## Options
| Option | What it means | Main risk |
|---|---|---|
| A. Build the walking-skeleton bot on demo now | MQL5 bot with full risk guard (stops, daily cap, kill switch), using ORB as a clearly labelled no-edge placeholder, tiny size, demo only | None for money; proves the plumbing (step 8) while research continues |
| B. Longer holding periods on US500 | Hold days to weeks (daily-bar ideas, e.g. trend or pullback in an uptrend, turn-of-month); costs become small vs moves | Needs D1 data (10+ years from MT5), overnight swap costs and gap risk must be modelled |
| C. Another market | BTC or USOIL intraday (e.g. oil around the Wednesday inventory report) | Same trap may repeat; costs on BTC/USOIL CFDs are higher |
| D. Keep testing US500 intraday price patterns | More 24-setting grids | Tries pile up (120 now); a pass is increasingly likely to be luck |

Recommendation: A and B together. Stop D.
