# Trend following across many markets v1 (plan, written before any run)

**Status: frozen and committed before any strategy result was computed.** Rudolph asked for the test on 2026-12-23 ("do a deep dive on the first 3
potential tests, and start testing them where possible"). Background: [report, rank 2](https://claude.ai/artifact/JdP55qHV79Aq2na5N3SXZ3).
Only coverage was looked at so far: first and last date, gaps, and missing days per market.

**In plain words:** a fisherman with 28 rods. Most rods catch nothing or lose the bait. When one market (gold, oil, wheat, the yen) makes a long run,
that rod pays for the others. We don't guess which one it will be.

**Hypothesis:** markets that have been moving one way keep going long enough that following them, in many unrelated markets at once, pays after costs.
**What would prove it wrong:** no better than the same positions held at random times, or a profit that ended once everybody knew about it (after about 2011).

Separate track. The BTC demo bot, its settings and its account are not touched. No bot code.

## Data
- Daily futures prices from the public [pysystemtrade](https://github.com/robcarver17/pysystemtrade) set (Rob Carver), commit `bbf5cf82`, read from
  `data/futures`. Contracts are already joined so that a contract change makes no fake jump.
- Every series **ends on 28 March 2024**. Test years: **2000 to 2023**. Earlier prices only warm up the averages. January to March 2024 is not used.
- Prices after March 2024 stay unseen for this idea and are kept for one check at the end.
- A market joins after 260 days of its own prices (Nasdaq, DAX and the euro around 2001, coffee 2008, Nikkei 2012).

| List | Markets |
|---|---|
| **X, 18 markets** of the kind a CFD broker offers | gold, silver, copper, platinum; US oil, US gas; S&P 500, Nasdaq, DAX, FTSE 100, Hang Seng, Nikkei; euro, pound, yen, Australian dollar, Canadian dollar, Swiss franc |
| **W, 28 markets**, needs a futures broker | X plus US 10-year, German and UK government bonds; corn, wheat, soybeans, sugar, coffee, cotton, live cattle |

## Three signals, taken from published rules, not fitted here
"Daily move" = standard deviation of daily price changes, 40-day exponentially weighted. The set has only closing prices, so it replaces ATR (4 daily moves are roughly 3 ATR).

| | Enter | Leave |
|---|---|---|
| **F, fast breakout** (Clenow's rule) | Close is the highest (lowest) of 50 days, and the 50-day average is above (below) the 100-day average | Close is 4 daily moves back from the best close of the trade |
| **S, slow breakout** | Close is the highest (lowest) of 100 days, and the close is above (below) the 200-day average | Same, 8 daily moves |
| **M, momentum blend** (AQR's "Century of Evidence" rule) | Every Friday: one third of a position each for the sign of the last 21, 63 and 252 days | At the weekly check. Extra stop: 8 daily moves back from the best close; then flat for 20 trading days |

2 lists x 3 signals = **6 versions**. Longs and shorts in all. No other settings get tried.

- **Timing:** decided on one day's close, traded at the **next** day's close.
- **Size:** each market gets the same risk. F and S risk 0.25% of the account down to the stop, set at entry. For M a full position is the size at which 4 daily moves equal 0.25%.
- No cap on the number of open trades. Results are excess returns: no interest on cash is added.

## Costs
- **Per side:** the larger of 2% of a daily move and three times the set's own measured spread cost (in daily moves over the last year of the data). Charging it in daily moves keeps
  older years realistic. Every contract change while holding costs two sides. When M changes size, only the changed part pays.
- **Financing:** futures prices already contain it, so no overnight fee is added in the main case. This also matches Rudolph's swap-free account, roughly. A real swap-free account
  would do better on long gold and indices and worse on shorts.
- **Double costs**, and a **CFD case**: an extra 2.5% a year of the position's value on every open trade, for a broker that isn't swap-free.

## Pass bar (all lines, for one version, main case unless stated)
The project's fixed bar judges single trades in R. This is a portfolio with many trades open at once, so it is replaced for this test only.

1. **Profit factor 1.2 or more** on 150 or more trades. For M, a trade runs from flat or reversal to the next one.
2. **Worth the risk:** sized so the worst drop is 12% (the kill switch), it makes at least 4% a year above cash.
3. **Still alive:** Sharpe ratio (yearly return divided by yearly swings) of 0.5 or more over 2000-2023, and 0.3 or more in 2012-2023 alone.
4. **Not luck:** better Sharpe ratio than 95% of 1,000 runs with the same positions slid to a random date.
5. **Spread out:** at least 15 of 24 years profitable; no single year and no single market supplies more than a third of the total profit.
6. **Survives double costs:** Sharpe ratio 0.4 or more, and 2012-2023 still profitable.
7. **Doesn't hang on one group:** leave out any one group (metals, energy, indices, currencies, bonds, crops) and the Sharpe ratio stays 0.3 or more.

**If several pass,** the one with the best Sharpe ratio at double costs is picked. **If none passes,** the track closes, with no tuning.

**If one passes: one fresh check** of that version, unchanged, on April 2024 to the latest date. The futures set stops there, so it uses exchange-traded funds that follow the same markets
(their return minus cash). It passes with a Sharpe ratio of 0.3 or more. This includes 2026, so it is logged in `holdout_log.json` and happens once.

**Counting:** 6 versions, counted apart from the main tries, because they are judged as whole accounts (as with hold-Bitcoin and the stock picker).

## Reported, not judged
Results by group and by year, the CFD case, how it moves together with the S&P 500 and with the BTC bot, trades a year, trades open at once,
and the smallest account that could hold each market at this risk.

## Traps
- **Famous rules.** All three were published because they had worked. The 2012-2023 line is there for that reason, but 2012 is a rough cut-off: Clenow's book is from 2012, the AQR paper from 2017.
- **Chosen markets.** All of these still trade today. Choosing by "what can be traded now" is a mild form of hindsight.
- **Closing prices only.** A stop hit inside the day is filled at the next close, not at the stop. That can be better or worse than reality. The hard broker stop is not simulated.
- **We know the recent past.** Funds using this idea [lost 20% from May 2024 to May 2025](https://publishedresearch.cambridgeassociates.com/?p=19140) and
  [made 14.4% in 2026 to October](https://www.toptradersunplugged.com/trend-following-performance-report-october-2026/), so the fresh check is not fully blind.

## Rules this would break
The project allows two open trades. This needs 10 or more. The backtest is allowed because no money is involved.
**Nothing goes to demo until Rudolph has decided separate limits for a portfolio.** Live stays locked behind step 9.

## What breaks first
Small, not big. One futures contract can be far too large for a $25,000 account at 0.25% risk. At 10 to 100 times the size this problem goes away, and only the thinnest markets
(platinum, cotton, cattle) would need care.
