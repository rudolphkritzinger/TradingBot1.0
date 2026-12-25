# Does the Bitcoin bot's strategy work on other markets? Test plan (Transfer v1)

Written 2026-12-25, before any of these prices were run through the rules. Rudolph's question: does our strategy, or a similar one, carry over
to other markets (metals, energy, medical stocks and so on), and does any market do **better in recent years** than in old ones?
Every rule and number below is Claude's choice.

**In plain words:** we cook the Bitcoin recipe, unchanged, in about 570 other kitchens, sorted into 21 groups. We judge the groups, not the single best kitchen,
because with 570 tries some will look great by luck. The last three years stay in a sealed envelope until every choice is made.

**What would prove the idea wrong:** the same trades started on other days, or in random directions, do as well.

## The three steps
| Step | Prices used | What happens |
|---|---|---|
| **1. Exact rules** | Up to the end of 2022 | The demo bot's frozen rules on every market. Which groups work? Which got better over time? |
| **2. A similar version** | Up to the end of 2022 | Only for groups that pass the gate below: 7 related versions, one is picked |
| **3. Open the envelope, once** | **2023 to 2025** | Exact rules on all 21 groups, plus the picked version of each group that got through the gate |
| Locked | 2026 | Not downloaded |

Step 3 is where the "recent years are better" idea is really tested: a group is called improving **before** its latest three years are opened.

## Markets
| Kind | Groups | Prices |
|---|---|---|
| Metals (4) | silver, platinum, palladium, copper | Oanda hourly, about 2005 on, [free set](https://huggingface.co/bunqi) |
| Energy (3) | US oil, Brent, natural gas | same |
| Farm goods (4) | corn, wheat, soybeans, sugar | same |
| US indices (4) | S&P 500, Nasdaq 100, Dow 30, Russell 2000 | same |
| Europe indices (7) | Germany, UK, France, Europe 50, Switzerland, Netherlands, Spain | same |
| Asia-Pacific indices (6) | Japan, Hong Kong, Australia, China A50, Singapore, China H | same |
| Main currencies (7) | EURUSD, GBPUSD, USDJPY, USDCHF, AUDUSD, NZDUSD, USDCAD | same |
| Currency crosses (8) | EURJPY, GBPJPY, AUDJPY, EURGBP, EURCHF, EURAUD, GBPCHF, AUDNZD | same |
| Smaller currencies (9) | US dollar against MXN, ZAR, TRY, NOK, SEK, PLN, HUF, SGD, CNH | same |
| Government bonds (6) | US 2, 5, 10, 30 years, UK 10, Germany 10 | same |
| **US stocks, 10 sectors (504)** | financials, consumer goods (two groups), industrials, technology, **health care**, energy, utilities, materials, telecom | Alpaca 30-minute, 2016 on, adjusted for splits and dividends |
| Newer coins (10) | Highest USDT volume July to December 2020 among pairs that traded every day, leaving out the 17 coins already tested, stablecoins, coins that track another asset, and leveraged tokens | Binance archive |

- **Stocks:** every S&P 500 member on [2 July 2016](https://github.com/datasets/s-and-p-500-companies/commit/763d9fe), sectors as listed that day, including the companies that later died or were bought.
  Using today's list would quietly pick the winners. Trades start in July 2016.
- **Bitcoin and gold are shown for comparison only.** Their years are already used ([gold](../2026-12-24_Gold_round1.md)).
- A market is left out only for missing or broken prices, listed in the report.

## Exact rules (`n20_k4_sma200`)
As in [the bot's rules](../../docs/btc-trend-bot.md): 4-hour bars on UTC clock blocks, break of the 20-bar high or low, only with the 200-bar average, first stop 2 ATR,
trailing stop 4 ATR, no entry in the 20:00 block, held over nights and weekends, both directions.
- **Stocks** use normal New York hours only, so a stock has 2 or 3 such bars a day, as it would on an MT5 chart. A price jump past the stop fills at the opening price, not at the stop.
- Before running, the new script must reproduce the Bitcoin backtest's 427 trades exactly.

## Costs (assumptions, spread and slippage, % of price per round trip)
US and Europe indices 0.03, Asia 0.04 · silver 0.10, copper 0.08, platinum 0.15, palladium 0.35 · oil 0.06, natural gas 0.35 · farm goods 0.20 ·
main currencies 0.015, crosses 0.025, smaller 0.08 (lira 0.15) · bonds 0.03 · stocks 0.08 · coins 0.14.
Main case: no overnight fee (the account is swap-free; not confirmed for these markets). Second case: 0.02% a night, currencies and bonds 0.005%, three nights on Wednesday. Double costs are also shown.

## How a group is scored
- Every market in a group gets an equal share of the risk. PF (profit factor) = money won divided by money lost. R = the amount risked on a trade.
- **Two random comparisons, 1,000 runs each; the harder one counts:** (a) the whole group's trades moved together to other dates, same directions; (b) a coin flip per calendar month for the direction,
  shared by the group. Markets in a group move together, so they are never shuffled separately.

**Gate to step 2** (either one, prices up to 2022):
- **Works:** PF above 1.0 after costs, beats 80% of random, at least half of its markets have PF above 1.0, 30+ trades. These are the Potential lines of the [three grades](2026-12-23_Three_Grades_plan.md).
- **Improving:** the average trade in the later part beats the earlier part, and the later part alone meets the "works" lines. Parts: to 2014 against 2015-2022; stocks to 2019 against 2020-2022. Newer coins are too young for this.

**The 7 similar versions:** break of 20 or **100** bars (slower markets may need a longer look) x both directions or **buy only** (stocks and indices tend to rise) x trailing stop 4 or **8** ATR (more room for slow trends).
Pick: the best middle PF of a version and its neighbours, on the years that got the group through the gate. If the exact rules win, they stay.

## Pass bar on 2023-2025 (the sealed years)
| Grade | Needs |
|---|---|
| **Candidate** | Through the gate, and on 2023-2025: PF 1.2+, 150+ trades, worst drop 15R or less, beats 95% of random, more than always buying (two-way versions), all 3 years profitable |
| **Potential** | Through the gate, and on 2023-2025 it meets the "works" lines again |
| **Drop** | Anything else, however good one single market looks |

**Do improving markets stay improving?** All markets with 20+ trades in each part are split into improvers and the rest on prices up to 2022. Yes, if improvers make more per trade than the rest in 2023-2025
and that gap beats 90% of random splits that keep whole groups together.

## Traps
- **Luck:** with 21 groups about 4 clear an 80% line by chance, and just under 1 clears it twice. One Potential group is what luck alone would give.
- Many groups are one bet: indices with stock sectors, dollar pairs with each other.
- Trend rules on [28 futures markets](../2026-12-23_MultiMarketTrend_v1.md) had already faded by 2012, so I expect most groups to fail. That test and others showed us some of these markets, though never with these rules.
- Several other ideas already used US500, oil and USDJPY prices. The stock years also contain only one long fall (2022).
- **At 10 to 100 times the size:** overnight price jumps in stocks would hurt first, because a stop can't protect against them.

## Counting and what happens next
Tries: 21 (one per group), plus 7 for each group through the gate. Nothing goes on the demo from this test, and the Bitcoin bot doesn't change.
A Candidate would get its one 2026 check only after Rudolph says yes.

## Change before any run (2026-12-25, 14:20 UTC)
**Stocks: the 15 most traded members of each sector instead of all 504,** ranked by dollars traded from January to June 2016, still on the July 2016 list. Telecom has only 5, so that makes 140 stocks.
Reason: the free price source allows about 200 requests a minute and one stock needs about 100, so all 504 would take over 4 hours. Nothing had been run through the rules yet, apart from the
Bitcoin check (427 of 427 trades the same). Everything else stays. Total: about 206 markets instead of 570.

## Price problems found, before 2023-2025 was opened (15:35 UTC)
- Left out: Alcoa (AA), DuPont (DD), Dow (DOW), United Technologies (UTX). Each split into new companies and the price source never adjusted for it, so the chart has a fake jump (-74%, -63%, +115%, -70%).
  All other overnight jumps above 17% were read one by one and look like real news (oil crash, March 2020, earnings, drug trials).
- Lockheed Martin's prices stopped in August 2016 under the 2016 name lookup. They were downloaded again under today's lookup.
- A 4-hour bar with a wick more than 3 times beyond its own prices counts as a broken print (one minute of ATOM, October 2025).
- I had already seen the first results up to 2022 for the two sectors involved (materials, industrials). Both failed the gate before and after the fix.
