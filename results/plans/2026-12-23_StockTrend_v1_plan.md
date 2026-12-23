# Stock trend v1: new highs with a wide trailing stop, small and mid-size US stocks

**Status: approved by Rudolph on 2026-12-23 (17:28 UTC). Rules and pass bar were written before any run.**
Background and sources: [High-return strategies outside Bitcoin](https://claude.ai/artifact/JdP55qHV79Aq2na5N3SXZ3).
Costs and signal counts: [cost check](../2026-12-23_SmallMid_cost_check.md).

**In plain words:** buy a company when its price is the highest it has been in a year, and hold it like a kite for as long as the wind lasts.
A wide safety line sells it when the wind clearly drops. Most kites come down early for a small loss; a few fly for a year and pay for the rest.

**Hypothesis:** a small or mid-size US stock closing at a 252-day high keeps rising long enough that a wide trailing stop earns more than it costs.
**What would prove it wrong:** it does no better than buying other stocks on the same days with the same stops, or than holding a small-company fund.

Separate track. The BTC demo bot, its settings and its account are not touched. No bot code.

## Frozen rules

| Rule | Setting |
|---|---|
| Data | Alpaca daily bars, dead companies included, cleaned by [panel.py](../../research/stock_picker/panel.py). 2016 only warms up the averages |
| Years | 2 January 2017 to 31 December 2025. 2026 is not downloaded |
| Stock list, checked at each day's close | US common stocks and ADRs, price $5 or more, median money traded over 42 days $2M to under $100M |
| Signal | Close (splits removed) is the highest of the last 252 trading days, and no such high in the previous 60 trading days. The stock needs 252 days of history |
| Entry | Next day's open |
| First stop | highest close x (1 - ATR/close)^10, using the 42-day average true range. This is the paper's formula |
| Trailing | Recalculated each close with the highest close since entry. It can rise, never fall. No target, no time limit |
| Exit | A close below the stop sells at the next open. A bar that opens 10% or more below the stop is still sold at that open, never at the stop |
| Hard stop | A broker stop at the first stop level for the whole trade; if a day's low touches it, sell at the lower of that level and the day's open |
| Places | 25, each 4% of the account at entry, no borrowing, no adding. Unused money stays in cash at 0% |
| More signals than places | Chosen by lot. 1,000 draws with seed 20261223 |
| A stock that stops trading | Sold at its last traded price; also shown with a 30% cut on those that did not end in a takeover |
| Still open on 31 December 2025 | Valued at the last close |

**Costs, per round trip:** 1.0% for $2-5M traded a day, 0.7% for $5-20M, 0.5% for $20-100M, 0.3% above that, plus $0.35 an order on a $25,000 account.
Each is the measured mean spread at 10:30 plus about 0.2% for slippage. Double-cost run: all of it times two.
Weak spot: we buy at the open, where spreads are wider than at 10:30. The double-cost line covers that.

### Details filled in before the run (they change no rule or pass line above)

- Order within a day: sales at the open, then buys at the open, then broker stops during the day. A freed place can be refilled at the same open.
- Position size is 4% of the account's value at the previous close. If winners have grown and less cash is left, it buys with what is left,
  and skips the buy when that is under half the normal size.
- A stock already held is not bought twice. A signal that finds no free place is gone; it is not kept for later.
- The stock must trade on the next market day, or the signal is dropped. Costs use the 42-day money traded on the signal day, half on the buy, half on the sale.
- Accounts start at $25,000 and are valued at each close, dividends included. Trades still open at the end count at the last close.
- **Random portfolios:** on each day with signals, as many stocks are drawn from that day's list as there were signals, and the same 25-place rules fill
  the account. For B the days are the same as B's; for C the list also leaves out the jumpiest fifth.
- **"The middle one":** each pass line uses the median across the 1,000 draws (median return, median profit factor, median worst drop, median number of
  profitable years, median share of the best year).
- "Worst drop" is measured on daily closes, for the portfolios and for IWM.
- Shell companies waiting for a merger (SPACs) stay on the list, because the rules above don't exclude them. Their share of signals is reported.

## Versions (3 candidates and 1 comparison, all 4 counted as tries)

| # | Version | Why it is needed |
|---|---|---|
| A | Plain, as above | The base. Without it nobody can tell what a filter adds |
| B | A, but new buys only while IWM closed above its 200-day average | New-high buying does worst in crashes; this is the one market brake tested |
| C | A, but skips stocks in the top fifth of the list by 42-day ATR % on the signal day | Test 1's picks were the jumpiest stocks and lost 90%. This tests that lesson directly |
| L | A on stocks trading over $100M a day | Comparison only, can't be picked. If it does as well, small companies add nothing and a cheaper market will do |

B and C are not combined. If both pass, the one with the higher 25th-percentile result is picked. No other settings get tried.

## Pass bar (fixed now; the middle one of the 1,000 draws must meet every line)

1. Profit factor 1.2 or more after costs, on 150 or more trades.
2. Total return above IWM with dividends, same dates.
3. Total return above 95% of 1,000 random portfolios: same entry days, same number of buys, a random stock from the same list, same stop, exit and costs.
4. Worst drop no deeper than IWM's in the same years.
5. Profitable in at least 6 of 9 calendar years, and no year supplies more than half of the total profit.
6. At double costs, still above IWM.

The project's fixed bar asks for a profit in 2024 and in 2025; line 5 replaces that for a 9-year test. The 15R drop limit is replaced by line 4, because
25 positions are open at once.

Reported, not judged: 25th and 5th percentile draws (how much bad luck costs), share of profit from the best 7% of trades, average holding time,
XMMO's return for the same years, and the return after shrinking the positions until the worst drop is 12%.

**If one passes:** one look at 2026 with that version (profitable, profit factor 1.1 or more, not behind IWM by more than 10 points), logged in `holdout_log.json`.
**If none passes:** the track closes. No tuning.

## Traps

- **Reused prices.** Test 1 used the same years with another rule, so the data is not fresh. Its result shaped version C.
- **Friendly years.** 2017 to 2025 was mostly good for stocks. Lines 2 and 3 guard against that.
- **Paper to ours.** The paper used all-time highs since 1950 and hundreds of positions. We have data from 2016, so we use 252-day highs, and only 25 places.
- **Size is a stand-in.** There are no company values in the data, so money traded per day replaces them. A few large, quiet companies will be on the list.
- **Look-ahead.** The list, the signal and the jumpiness cut use data up to that day's close only.

## Risk rules this would break

One full stop-out costs about 1% of the account (4% x a 24% stop), against the confirmed limit of 0.25%, and the rules allow two open trades in total.
The 12% kill switch would also fire in any normal small-company slump. The backtest is allowed because no money is involved.
**Nothing goes to demo until Rudolph has decided separate limits for a stock portfolio.** Live stays locked behind step 9.

## What breaks first at 10 to 100 times the size

The $2-20M a day stocks. At $25,000 a position is $1,000. At $2.5 million it is $100,000, or 5% of a day's trading in the smallest names.
