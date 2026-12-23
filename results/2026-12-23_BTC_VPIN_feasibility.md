# VPIN and Bitcoin: what the paper shows, and can we use it? (2026-12-23)

**Verdict: the data works, the costs are fine, but the idea looks weak. VPIN says almost nothing about the size of later moves that recent price
wildness and trading volume don't already say.** No strategy was tested. Tries stay 412.

**In plain words:** VPIN measures how one-sided trading is, like noticing that everyone in a shop is suddenly selling. One-sided trading does come
before bigger price moves. But it mostly happens when the price is already jumping around, and that you can see on the chart without VPIN.
It's a smoke alarm that rings when you can already see the smoke.

Numbers without a link come from [`2026-12-23_BTC_VPIN_feasibility.json`](2026-12-23_BTC_VPIN_feasibility.json) (script `research/vpin/feasibility.py`)
or, for signal counts, [`2026-12-23_BTC_VPIN_signal_count.json`](2026-12-23_BTC_VPIN_signal_count.json) (script `research/vpin/signal_count.py`).
"The paper" is Kitvanitphasu, Kyaw, Likitapiwat and Treepongkaruna, Research in International Business and Finance 81 (2026) 103163
([journal](https://doi.org/10.1016/j.ribaf.2025.103163), [free full text](https://nva.sikt.no/registration/019aa19e8564-a5504667-a308-49d9-950b-76aaca5798dc)), read in full.

## 1. What the paper did
| Item | In the paper |
|---|---|
| Data | Binance trades, 18 Apr 2020 to 30 Dec 2022, 985 days, 2,128,975,213 trades |
| Time step | 8-hour blocks: 00-08, 08-16, 16-24 UTC |
| VPIN | Sum of \|buy volume - sell volume\| over n parcels of equal volume V, divided by n x V. **n = 16**, scaled down from 50 a day to match 8 hours |
| Price input | 1-minute bars; last price = volume-weighted average of the minute's last second |
| Value per block | Average of the VPINs whose run of parcels **starts** in that block |
| Jumps | Three jump tests (Barndorff-Nielsen and Shephard; Lee and Mykland 2008; Jiang and Oomen 2008). Size = sign x square root of \|RV - BV\| (total wildness minus its smooth part) |
| Model | VAR: VPIN and jump size explained by 6 past blocks of both, plus weekday and time of day |

**Not stated in the paper:** how trades are split into buys and sells, the size of V, the spread estimate used in the split, and any "high VPIN" threshold.
It says it follows [Easley, López de Prado and O'Hara (2012)](https://www.stern.nyu.edu/sites/default/files/assets/documents/con_035928.pdf), whose
method is "bulk classification": the share of a minute's volume counted as buying is the normal curve of (price change / its usual size),
and V = 1/50 of average daily volume. So the calculation can be rebuilt closely, not exactly.

**What it found:** VPIN helps predict later jumps in all three jump tests. **What it did not show:**
- **No trading test**, no costs, no check on later data.
- **No control for how wild or busy the market already was.** That is the known weak spot of VPIN: Andersen and Bondarenko found it a poor predictor
  of short-run volatility, with a "mechanical relation" to trading intensity ([2014](https://www.kellogg.northwestern.edu/academics-research/research/detail/2014/vpin-and-the-flash-crash/)).
- **A small effect.** The significant 2-block coefficients are 0.005 and 0.007 (its Table 4). Times one typical VPIN swing of 0.082 (its Table 2) that is a jump
  about 0.04% to 0.06% bigger. One Exness round trip costs 0.04%.
- **A likely look-ahead.** A VPIN that *starts* in a block needs the next 16 parcels, about 8 hours, to finish. As written, "past" VPIN overlaps the block it predicts.

A student project on one year of Binance futures reached our conclusion too: VPIN added about nothing to 30-minute volatility forecasts
([GitHub](https://github.com/francescovalente30902/btc-order-flow-toxicity), not peer reviewed). A better-known study found VPIN useful among other
features for the direction of volatility changes, with accuracy around 0.56 to 0.58 and no profit test
([Easley and co-authors](https://stoye.economics.cornell.edu/docs/Easley_ssrn-4814346.pdf)).

## 2. Can Binance data rebuild it? Yes
| Check | Result |
|---|---|
| Is it the spot market? | Yes: we count 2,105,675,390 spot trades on the same 985 days, 1.1% below the paper |
| Do we need every trade? | No. Binance's free 1-minute candles already hold volume and buyer-started volume. On 3 test days, rebuilding them from 0.8 to 11.7 million aggregate trades matched **exactly** |
| Does our VPIN look like the paper's? | Average 0.153 against 0.157, spread 0.063 against 0.082. Using Binance's own buy/sell flag gives 0.079, so the paper clearly used the bulk method |
| Gaps | 8,562 missing minutes from Aug 2017 to 2025, nearly all before 2022 |
| Size | About 1 minute to download, against roughly 55 GB of zipped aggregate trades |

Aggregate trades would add only the "last second" price, which makes no practical difference at this scale (judgement, not tested).

**Watch out:** Binance charged no fee on this market from [July 2022](https://www.aol.com/binance-eliminates-bitcoin-trading-fees-151827013.html) to
[March 2023](https://en.cryptonomist.ch/2023/03/28/binance-reinstates-bitcoin-fees/), which inflated volume. Any threshold must be relative to recent months, never one fixed VPIN level.

## 3. Lining up Binance with Exness: works
- **Clock:** both are UTC. Minute-by-minute moves match best at zero shift in every year: correlation 0.78 in 2018, 0.92 in 2020, 0.99 in 2025. At one hour's shift it is 0.
- **Lag:** a small echo one minute later in most years up to 2023 (0.03 to 0.09), so Exness is sometimes seconds behind. The spec waits one full minute before entering.
- **Price gap** (Exness in USD against Binance in USDT): usually within 0.16% since 2021, but -1.7% to +0.8% in 2018.
- **Rule:** Binance supplies VPIN only. Breakout levels, stops, fills and costs all come from Exness prices.

## 4. Are the moves big enough for Exness's costs? Yes, easily
Exness cost for one round trip: 0.0205% median spread in 2025 plus 0.01% slippage per side = **0.0405%**. The latest recorded spread is 0.0141%.
Zero overnight fee. In 2021 the median spread was 0.109%, so older trades cost more.

Average move, up or down, after a high VPIN (top 20% of the last 90 days), paper's window:
| Next | High VPIN | Other hours | Other hours, **equally wild market** | Extra from VPIN itself (95% range) | Move / cost | Right direction needed to break even |
|---|---|---|---|---|---|---|
| 4 h | 1.23% | 0.92% | 1.14% | +8% (+2% to +14%) | 30x | 51.7% |
| 8 h | 1.64% | 1.34% | 1.61% | +2% (-6% to +9%) | 41x | 51.2% |
| 24 h | 2.87% | 2.48% | 2.89% | -1% (-9% to +9%) | 71x | 50.7% |

So cost is not the problem. **Direction is**: VPIN doesn't give one, and the break-even rates assume wins and losses of equal size.

## 5. Does VPIN add anything new? Hardly
| Predicting the next 8 hours | VPIN alone | Past wildness + volume | Both | On 2022, fitted on 2020-21: without / with VPIN |
|---|---|---|---|---|
| How wild it gets (R², 1 = perfect) | 0.190 | 0.6847 | 0.6848 | 0.669 / 0.670 |
| Size of the move (R²) | 0.042 | 0.138 | 0.139 | 0.126 / 0.118 |

- **The link in the paper is real but borrowed.** VPIN moves together with the wildness of the last 8 hours (rank correlation 0.57).
- **The look-ahead matters.** One typical swing in VPIN goes with a jump 0.119% bigger in the next block when VPIN is stamped at its start, as the paper describes,
  and 0.032% when stamped at the moment it is known. About three quarters disappears.
- Binance's true buy/sell flag gives a tiny, statistically visible extra (R² 0.6847 to 0.6856), too small to matter.
- **A breakout creates its own high VPIN.** 23% of breakout hours have a high VPIN when they start and 42% when they end. A filter read at the end partly measures the breakout itself.

The one surviving lead is the +8% at 4 hours. It controls for wildness, not volume, and it is about size, not direction.

## 6. What this means for a strategy
1. A VPIN filter will mostly act as a "the market is wild" filter. The trend bot earned +5.8R in wild markets against +143.6R in quiet ones
   ([condition map](2026-12-23_BTC_Condition_Map.md)). That is a different strategy, but it is a warning.
2. Any test must beat a plain wildness filter, or VPIN isn't earning its extra data feed.
3. The frozen test is ready in [the plan](plans/2026-12-23_BTC_VPIN_Breakout_v1_plan.md). **Recommendation: don't run it; park the idea.**
   What would change that: evidence that VPIN predicts *direction* after a breakout, or a jump effect that survives the volatility check on other data.

## Limits
- Our jump measure is the paper's formula without its significance step, so section 5 is a close copy, not an exact one.
- Only the paper's own window was used for prediction. 2018 to April 2020 and 2023 to 2025 were not looked at, so they are still clean for VPIN.
- "Equally wild" compares hours in ten groups of 24-hour wildness. Its groups were formed over the whole window.
- 15 versions of the VPIN formula (parcel size x usual-price-change window) were compared only to see which matched the paper's average, never on later price moves.
- 2026 was not used, except the Exness spread column for today's cost.
