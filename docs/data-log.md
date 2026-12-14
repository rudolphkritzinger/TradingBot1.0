# Data log

One line per data file you export. This lets anyone redo a test with the same data.

| Date exported | File name | Symbol | Timeframe | From | To | Source | Notes |
|---|---|---|---|---|---|---|---|
| 2026-12-14 | US500m_M1_202312140000_202612141141.csv | US500m | M1 | 2023-12-14 00:00 | 2026-12-14 11:41 | Exness MT5 (demo), File > Export bars | 1,053,096 rows, tab-separated. Kept on PC in `data/` (not in git). Checked 2026-12-14, see below. |

Load it with `research/data_loader.py` (`load_mt5_m1`, `cash_session`, `trading_days`, `split_is_oos`).
Run `python research/data_loader.py data/<file>.csv` to print the quality report.

---

## Check 1: US500m M1, 2023-12-14 to 2026-12-14

**Plain English:** the price history is clean and complete enough to test a US-open strategy. The broker's clock is plain UTC, so the 9:30 New York open sits at a different broker time in summer and winter, and the code handles that. The one real problem is the spread column: it is a broker setting that changed several times, not the real cost at the open, so the backtest must use our own cost assumption.

### Pass/fail bar (set before checking)
- Pass if: no duplicate or broken bars; ≥ 95% of normal US trading days have a full 9:30–16:00 session; the open can be located exactly across DST changes; at least ~2 years for research plus ~9–12 months held back.
- Result: **PASS**, with the spread caveat below.

### 1. Rows, duplicates, bad bars
| Check | Result |
|---|---|
| Rows | 1,053,096 |
| Duplicate timestamps | 0 |
| Out-of-order rows | 0 |
| High below open/close, low above open/close, zero or negative prices | 0 |
| Flat bars (high = low) | 11,851 in all hours, only 121 in the cash session (quiet overnight minutes, normal) |
| `VOL` column | Always 0. `TICKVOL` is the number of price updates, not traded volume |
| 1-minute moves > 1% | 25, all real events (CPI 2024-04-10 08:30 NY, tariff crash 2025-04-03 to 04-09, Sunday re-opens). Not errors, do not delete |

### 2. Broker time zone and DST
- **Server time = UTC+0, no daylight saving.** Proof from the data: the busiest minute of the day is 9:30 New York on 392 of ~770 days (next are 8:30 data releases and 10:00). In UTC that minute is 13:30 when the US is on summer time and 14:30 in winter, including the odd weeks in March and Oct/Nov when the US and Europe switch on different dates. The CPI drop on 2024-04-10 shows at 12:30 server = 08:30 NY. Matches Exness's own help pages ("server time UTC+0").
- Where the open falls:

| Period | 9:30 New York in server (UTC) | South Africa time |
|---|---|---|
| US summer time (2nd Sunday March → 1st Sunday November) | 13:30 | 15:30 |
| US winter time (rest of year) | 14:30 | 16:30 |

- Daily break (futures maintenance): 17:00–18:00 NY = 21:00–22:00 server in summer, 22:00–23:00 in winter. Sunday re-open 18:00 NY. Friday close 17:00 NY.
- **For the MQL5 bot:** `TimeCurrent()` is UTC. The bot must apply the US DST rule itself (or read GMT offsets) to find 9:30 NY. Never hard-code 15:30/16:30.

### 3. Coverage and gaps (cash session 9:30–16:00 NY, 390 minutes)
- 772 weekdays have some cash-session bars; 676 are complete (390/390); **741 are usable** (≥ 385 bars).
- Full closures, no bars at all (correct): Christmas, New Year, Good Friday, 2025-01-09 (Carter national day of mourning).
- **US holidays still have bars until 13:00 NY** (MLK, Presidents, Memorial, Juneteenth, July 4, Labor, Thanksgiving). That is futures holiday trading, not a real open. **Exclude these days.** `trading_days()` does that.
- Half days (close 13:15 NY): July 3, day after Thanksgiving, Dec 24. Also excluded.
- In early 2024 the 15:59 NY bar is often missing (60 days). Harmless for an open strategy; matters only for "close at the bell" logic.
- Real holes in normal days: 2024-03-01 (10:07–10:36 missing), 2024-11-12 (14:43–14:53), 2025-04-14 (10:01–10:23), 2025-06-10 (5 min around 9:51–10:06). First three are excluded by the 385-bar rule; the last one is kept but noted.
- The first 30 minutes after the open are almost never missing (2 missing minutes in 3 years).

### 4. Spread (the important caveat)
- The `SPREAD` column is in points; 1 point = 0.01 index point (100 points = 1.00).
- It is a **stepped broker setting, not a live market spread.** It sits on a few fixed values for months and does **not** widen at the 9:30 open:

| Period | Typical spread (cash session) |
|---|---|
| Dec 2023 – Sep 2024 | 158–176 pts (≈1.6–1.8 index points) |
| Oct 2024 – Aug 2025 | 53–59 pts (≈0.55) |
| Sep 2025 – Jun 2026 | 21–86 pts, mostly 64–72 |
| Jul 2026 | 129 pts |
| Aug 2026 – now | 40 pts (≈0.40), matches the earlier 3.5-month export |

- MT5 bar spread is usually the *lowest* spread during that minute, so it understates real cost right at the open.
- Cost vs move size: in 2024 the spread was ~16% of the typical 15-minute opening range (1.6 vs 10 pts); in 2025–26 it is ~3% (0.6 vs 15–20 pts). **A 2024 test with recorded spreads will look much worse than today's conditions; a test at today's 0.40 will look better than what we may pay at the open.**
- **Proposal for backtests:** use a fixed cost of **0.60 index points per round trip** (today's 0.40 × 1.5, our agreed 1.5x spread rule) plus **0.10 slippage per side on stop entries/exits**, and re-run at 2× cost as a stress test. Also report the result with the recorded spread for reference. A live tick check of the real spread at 9:30 on the demo account would firm this up.

### 5. In-sample / hidden out-of-sample split (proposal)
| Part | Dates (NY) | Usable trading days | Use |
|---|---|---|---|
| In-sample | 2023-12-14 → 2025-12-31 | 504 | All research, tuning, robustness |
| **Hidden out-of-sample** | 2026-01-01 → 2026-12-14 | 237 | **Looked at once**, after the strategy spec is frozen. One pass, pass/fail recorded, no re-tuning |

- Why this split: clean calendar break, ~11.5 months held back (inside the agreed 9–12), and the holdout covers the most recent cost conditions, which is closest to how the bot will trade.
- Inside in-sample, use walk-forward (e.g. tune on 2024, check on 2025) before ever touching 2026.
- `research/data_loader.py` has `OOS_START = 2026-01-01`. Any notebook that uses rows from 2026 before the spec is frozen breaks the rule.
- Traps: 504 days gives at most ~500 opening-range trades, so each extra setting tried eats into what is trustworthy. Keep variations few and log every one in the results log. 2024 contains the high-spread era and April 2025 the tariff crash; results should be shown per year, not only in total.

### 6. If this scales 10–100×
- More symbols or tick data: CSV loading gets slow; convert once to Parquet per symbol/year.
- More strategies tested on the same holdout: the holdout gets "used up". Keep a log of every look at 2026 data.
- Spread model: one fixed cost number per symbol stops being good enough; we would need real tick spreads around the open.
