# VPIN-filtered Bitcoin breakout v1: frozen spec and test plan (written before any run)

Written 2026-12-23. **Parked by Rudolph the same day, never run. It runs only if Rudolph reopens it** (STATUS.md, section 4). Rudolph's idea and brief.
Research behind it: [feasibility report](../2026-12-23_BTC_VPIN_feasibility.md). It advises against running this.

**In plain words:** when Bitcoin breaks out of its last day's range *and* trading was already unusually one-sided, go with the break, with a hard stop,
and be out within a day. The test asks one thing: does the "one-sided" filter make breakouts better than no filter, and better than just asking "is the market wild?"

**What would prove it wrong:** the same breakouts earn as much without VPIN, with a plain wildness filter, or with the VPIN signal shifted to random dates.

Separate track. `BTC_TrendH4 v1b`, its settings, its demo account and all bot code stay unchanged.

## 1. Strategy spec (V1, the candidate)
| Part | Rule |
|---|---|
| Market, bars | BTCUSDm (Exness), 1-hour bars built from 1-minute data, UTC |
| Signal data | Binance spot BTCUSDT 1-minute candles. VPIN only; never used for prices |
| Buy share of a minute | Normal curve of (close - previous close) / standard deviation of 1-minute changes over the past 30 days, that minute excluded |
| Parcel size V | Average daily volume of the past 30 full days / 50 |
| VPIN | Average imbalance of the last 16 completed parcels, stamped at the end of the minute that completed the last one |
| High VPIN | In the top 20% of hourly readings of the past 90 days (at least 30 days of history), **read when the breakout hour starts** |
| Buy | The 1-hour bar closes above the highest high of the previous 24 bars |
| Sell | The 1-hour bar closes below the lowest low of the previous 24 bars |
| Fill | Open of the Exness 1-minute bar that starts one full minute after the hour closes |
| First stop | 2 x ATR from the fill (ATR = average true range of the last 24 one-hour bars). Hard stop, placed with the order |
| Trailing stop | After each 1-hour close: best price since entry minus (plus) 3 x ATR at entry. Only ever tightens |
| Longest hold | 24 hours, then out at the next 1-minute open |
| Spread filter | Skip if the spread is above 1.5 x its median for that hour of the day over the past 30 days |
| Cost filter | Skip if spread + slippage is above 0.15R |
| Slippage | 0.01% per side assumed. On demo, a fill worse than 0.05% gets logged, not traded around |
| No entry | 20:30 to 22:30 UTC (rollover); while a trade is open; if Binance candles are missing in the last 10 minutes |
| Size | 0.25% of the account at the first stop |

**Where the numbers come from:** 16 parcels, 1/50 and 1-minute bars are the paper's or its source's. 24 hours = three of the paper's 8-hour blocks, where its effect sits.
The top 20%, 24-bar range and 2/3 ATR stops are my choices, fixed once and not tuned. The paper gives no threshold.

**Project risk rules applied:** daily cap 1%, weekly cap 3%, kill switch 12%, 3 new trades a day, pause for the day after 4 losses in a row.
Two gaps: the news pause can't be tested (no calendar in the data), and holding through rollover needs the exception Rudolph gave only to the trend bot.
The test assumes that exception; a demo would need his OK.

## 2. Four versions, and why each is needed
| Version | Filter | Why it must be there |
|---|---|---|
| **V1** | High VPIN, bulk method (the paper's) | The hypothesis. The only version that can pass |
| V2 | High VPIN from Binance's true buy/sell flag | If VPIN is real, a better measurement shouldn't destroy it |
| C0 | None | Shows what breakouts earn anyway |
| C1 | High wildness: price wildness of the last 24 hours, top 20% of 90 days | Shows whether VPIN is only wildness in disguise |

All four count: **tries 412 -> 416** if run. No other setting is tried. No second round on these prices.

## 3. Data
| Period | Role | How fresh |
|---|---|---|
| Feb 2018 to 17 Apr 2020, 2023 to 2025 | Main evidence | VPIN never looked at here, by us or the paper. Bitcoin prices heavily used by earlier tests |
| 18 Apr 2020 to 2022 | Included, reported apart | The paper's window, and used in our feasibility study |
| 2026 | Once, V1 only, only after a full pass | Weak: the trend bot has used 2026 prices, VPIN has not. Needs PF 1.1 and a profit |
| New demo trades | The real proof | The only fully clean evidence |

**Enough trades?** At least 597 for V1, 47 or more a year for every filtered VPIN version
([signal count](../2026-12-23_BTC_VPIN_signal_count.json); no profit was computed). If results swing about 1.3R per trade (assumption), that can detect an edge of
about 0.13R per trade. A smaller edge would be missed.

## 4. Costs
- Recorded Exness spread from 2021; 0.10% before (no record). Slippage 0.01% per side.
- **Main case: no overnight fee** (swap-free account). Second case: the recorded fee, longs 0.023% a night, Friday x3.
- Also reported: double spread and slippage.
- Median cost 0.052R per trade over all years, 0.033R in 2025 ([signal count](../2026-12-23_BTC_VPIN_signal_count.json)).

## 5. Pass bar (all must hold for V1, main case)
1. **The project's fixed bar, 2018 to 2025:** PF 1.2 or more, 150+ trades, every year profitable, worst drop 15R or less, better than 95% of 200 random-direction runs,
   better than always long.
2. **VPIN earns its place:** average R per trade above C0 **and** above C1.
3. **Not luck of timing:** PF better than 95% of 500 runs with the VPIN signal slid to a random date (at least 30 days away). This keeps its rhythm and breaks its link with price.
4. **Unseen years:** on Feb 2018 to 17 Apr 2020 plus 2023 to 2025 alone, PF 1.2 or more.
5. **Measurement:** V2 has PF 1.0 or more.

Fail any one: the track stops. V2, C0 or C1 looking good is not a pass; it would be a new idea needing new data.
If V1 passes only without the overnight fee, the verdict is "pass only while swap-free".

**Also reported:** the 8 worst and best trades; results without the top 5 trades; without the fee-free Binance months (July 2022 to March 2023); by hour and side;
how often the trend bot was already in the same trade, and the link between their weekly results.

## 6. Before the run: checks on the code
- Cut the data off at 20 random hours and recompute: every signal up to then must stay identical (no peeking at the future).
- Shift Binance by +60 minutes: signals must change. Shift nothing: match the signal count file.
- Recompute 5 trades by hand from the 1-minute file.
- When one minute touches both stop and favourable price, the stop counts.

## 7. If it passed
- Demo only, on its **own demo account**: the guard allows one trade per market, so it could block the trend bot.
- The bot would need live Binance candles (MT5 `WebRequest`), a new thing that can fail. No fresh candles means no new trades; the hard stop sits at Exness.
- MT5's Strategy Tester can't make web requests, so the bot check would need a saved VPIN file.
- New bot code needs Rudolph's OK. Live stays blocked until step 9 passes.

## Traps
- **Prior evidence is against it:** VPIN added nothing to wildness and volume in the feasibility study.
- **Same Bitcoin prices** as most of the 412 earlier tries.
- **Range breakouts are crowded and often fail.** The 24 "failed breakout" defenders lost too, so neither side is easy ([defender](../2026-12-23_BTC_Defender_v1.md)).
- Before 2021 the spread is assumed. Real slippage right after a breakout is probably worse than 0.01%; the double-cost line matters.
- **At 10 to 100 times the size**, fills right after a breakout get painful first: everyone's stops and entries sit at the same price. The Binance feed is second.
