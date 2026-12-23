# Test 1 plan: Qullamaggie-style stock picker vs random stocks

Approved by Rudolph 2026-12-23 ("Approve, start with step 0"). Full write-up and reasoning:
[How Qullamaggie picks stocks, and how the bot can copy it](https://claude.ai/artifact/2kxf2X9ekTfTchY2rDWjix), section "Test 1 plan".

**Question:** do the stocks the picker chooses beat stocks chosen at random from the same list? Entries, stops and exits are ignored on purpose.

## Pass bar (fixed before the test; all must hold, 2005-2025, after costs)

1. Picker's total return beats at least 95% of 1,000 random portfolios built the same way.
2. Average monthly lead over the whole tradable list has a t-statistic of 2 or more.
3. Beats the tradable list in at least 14 of 21 years; no single year supplies more than half of the total lead.
4. Worst drop no more than 1.5 x the tradable list's worst drop.

2026 stays locked as the hold-out (used once, only if this passes).

## Method

- Data: QuantConnect US equities (about 27,500 stocks since 1998, delisted included), daily bars, free plan.
- Month-end: tradable list = price $3+, 20-day average dollar volume $5M+, 20-day ADR 3.5%+. Picker uses closes up to that day; buy next day's open, equal weight, hold one month. Fewer than 20 picks = rest in cash.
- Random baseline: each month, 1,000 random portfolios of the same size from the same list, same timing and costs.
- Benchmarks (context only): tradable list equal-weighted, IWM, QQQ.
- Costs: 0.3% round trip for $50M+/day stocks rising to 0.5% near the $5M floor, plus commission. Delisted stock counts at its last traded price.

## Variations (4 tries)

| Version | Picker |
|---|---|
| A | Top 2% by 21/63/126-day gain, ranked by momentum score |
| B | A + setup state ("resting quietly") |
| C | B + clean-chart score 70+ |
| D | C + group score (3+ strong stocks in one industry) |

A must pass for the idea to live; B-D kept only if each beats the version before.

## Step 0 (feasibility, before the real test)

`research/quantconnect/picker_step0.py`: 2008 only, whole market, monthly scan, no trades. Logs counts, run time,
and whether LEH (Lehman Brothers) appears before Sept 2008. Pass: finishes on the free plan, LEH seen Jan-Aug 2008,
tradable list in the hundreds or more each month. If it cannot finish, fall back to Norgate.
