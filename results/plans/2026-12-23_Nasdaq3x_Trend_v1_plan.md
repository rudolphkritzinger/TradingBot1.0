# 3x Nasdaq only above its average (plan, written before any run)

Written 2026-12-23. Rudolph asked for a deep dive on this idea and to start testing (17:28 UTC). It is rank 3 in the
[non-Bitcoin report](https://claude.ai/artifact/JdP55qHV79Aq2na5N3SXZ3). Backtest only: no demo, no bot code, no money.

**In plain words:** a 3x fund is a car with three times the engine. It is great on a clear road and deadly on ice. The rule is: drive it only
when the road looks clear (the Nasdaq is above its average price of the last 200 days), otherwise park it and hold cash.
**What would prove it wrong:** the average reacts too late, so the big crashes still hit at three times the size, and the extra gain isn't worth it.

## What is already known (so this isn't a blind test)
- Published: 30.5% a year since 2010 with a 48% drop, and 15.0% a year with an 86% drop from 2000
  ([source](https://github.com/susiyuan5/suinvestment/pull/273)). That is **not** the plain rule: it needs the S&P 500 *and* the Nasdaq to be 4% above
  their averages to buy and 3% below to sell, limits its author says were chosen with the history in view.
- The same kind of rule on Bitcoin failed today, and was fussy about the average's length ([result](../2026-12-23_BTC_HoldSwitch_v1.md)).
- So line 2 below is the one I expect to be hardest.

## Data (checked before writing this, no strategy result seen)
- Nasdaq-100 daily closes, October 1985 to December 2025, two sources agree on all 9,712 shared days. Dividends from QQQ. S&P 500 from 1955 as a second market.
- The real 3x fund (TQQQ) exists only since February 2010. Before that its price is **made up** from the index: 3 x the daily move, minus
  borrowing (Fed overnight rate + 0.40%) on the borrowed two thirds, minus a 0.95% yearly fee.
- How good is the made-up fund? February 2010 to December 2025: real fund 41.84% a year, made-up 41.84%; worst drop 81.7% against 81.4%.
- Missing: Nasdaq-100 dividends from April 2024 to October 2025 (about 1% in total). S&P dividends before 1993 are assumed at 3% a year.

## Rules
- Checked once a day at the US close. Above the average: own the fund. Below: sell and hold cash.
- **Trade at the NEXT day's close.** Many published tests trade at the same close that gives the signal, which is hard to do for real. That version is only shown for comparison.
- Cost 0.05% per side. Cash earns the Fed overnight rate minus 0.25%.
- October 1986 to December 2025, so the 1987, 2000 and 2008 crashes are all in.

## 24 versions
| Choice | Options |
|---|---|
| Length of the average | 100 / 150 / **200** / 250 days |
| Size | **3x** / 2x / "calm": up to 3x, but less when the last 20 days were wild (aims at 30% yearly movement) |
| Avoiding false switches | **None** / must be 2% past the average, both ways |

**The headline version is fixed now: 200 days, 3x, none.** The verdict is about that one. The other 23 show whether it is fussy and whether a milder version is better.
Another version that passes every line is reported as a lead, not as a pass, because it was picked from 24.

## Pass bar
The fixed bar needs 150 separate trades and a profit factor, which don't fit a hold-or-cash rule, so this bar is for this test only.
"Return for risk" = growth per year divided by the worst drop. The headline version must meet all eight:
1. **Worth it:** grows at least 3 percentage points a year faster than owning the plain Nasdaq.
2. **Survivable:** worst drop no deeper than the plain Nasdaq's own.
3. **Pays for its risk:** return for risk above owning the plain Nasdaq, and above the same rule *without* leverage. If not, the leverage adds nothing.
4. **Not luck:** return for risk beats 95% of 1,000 runs with the same calendar slid to a random date.
5. **Not one lucky era:** grows faster than the Nasdaq in at least 3 of 4 blocks: 1986-95, 1996-2005, 2006-15, 2016-25.
6. **Not fussy:** the 100, 150 and 250-day versions also beat the Nasdaq's return for risk.
7. **Another market:** unchanged on the S&P 500 since 1955, better growth and return for risk than owning it.
8. **Double costs:** lines 1 and 2 still hold.

**2026:** cut off when the files load. Used once, on the headline version, only if all eight pass. Then logged in `holdout_log.json`.

## Also reported
The real fund alone since 2010; the published timing; how many 5-year stretches lose money or trail the Nasdaq; how often a switch is false; a
no-borrowing-cost case (swap-free Exness index CFD); and how small a separate pot must be to keep the whole account's worst drop under 12%.

## After this
- **Pass:** only a candidate. The 12% kill switch and 0.25% risk rule don't fit it, so Rudolph would decide on a separate pot first.
- **Fail:** closed. No second round of lengths, sizes or filters on these prices.

## Traps
- **Few big decisions.** Forty years hold three or four big Nasdaq crashes. A handful of moves decide the result.
- **Hindsight.** The Nasdaq is picked because it won. Nobody knew that in 1986. The 200-day rule is famous because it worked.
- Before 2010 the fund is made up, and nobody has traded it through a crash like 2000.
- Income tax is left out. Frequent selling is usually taxed more than holding.
- At 10 to 100 times the size, the fund is big enough. Selling everything at one close is what would slip first.

These versions are judged as whole accounts, so they are **counted apart** from the 412 tries, like the 18 hold-Bitcoin versions.
