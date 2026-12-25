# Strategy search, round 1: seven ideas that trade often (plan)

Written 2026-12-25, committed before any idea was run on any price. Rudolph asked for the [four-step search](../../docs/strategy-search.md); every choice and number below is Claude's.

**In plain words:** seven ideas audition on old prices. Each has a reason to work and trades often enough to be proven or dropped within about a year. At most three get one try on
2023 to 2025, which this kind of idea has never been scored on. **2026 is not downloaded and not touched.** If something survives, Rudolph is asked first.

This is mostly the opposite of the Bitcoin bot. Breakouts [failed in 21 groups of markets](../2026-12-25_Transfer_v1.md), so five of the seven bet on a price snapping back and two on the clock.
None of them follows a trend.

## The ideas
| | Idea | Why it might work | Markets | Versions |
|---|---|---|---|---|
| **A** | **Buy a stock index that closes near its low of the day** | Buyers get paid for stepping in when others rush out ([country funds study](https://arxiv.org/abs/2306.12434v1)) | 13 indices: UK, France, Europe 50, Switzerland, Netherlands, Spain, Japan, Hong Kong, Australia, China A50, Singapore, China H, Russell 2000 | Close in the lowest 10% or 20% of the day's range x out after 1 day, or at the first close in the top half (5 days at most) = 4 |
| **B** | **Currencies fall in their own working hours** | Local firms and funds sell their own currency to buy foreign ones ([Swiss National Bank paper](https://snb.ch/en/publications/research/working-papers/2011/working_paper_2011_04)) | EUR, GBP, CHF, AUD, NZD against the dollar | Sell it in its own hours, buy it in US hours, or both = 3 |
| **C** | **The dollar rises before the London 16:00 rate and falls after** | Funds must buy dollars at the daily benchmark ([Bank of Canada paper](https://www.bankofcanada.ca/2021/10/staff-working-paper-2021-48/)) | EUR, GBP, CHF, AUD, NZD, CAD against the dollar | Before, after, or both = 3 |
| **D** | **Closely linked currencies snap back** | Similar economies hold the rate in a range | EURGBP, EURCHF, AUDNZD | 1.5 or 2.5 ATR from the 20-day average x out at the average, or after 5 days = 4 |
| **E** | **Metals, gas and farm goods give back a huge day** | Forced buying and selling overshoots in thin markets | Silver, platinum, palladium, copper, natural gas, corn, wheat, soybeans, sugar | Day of 1.5 or 2.5 ATR x hold 1 or 3 days = 4 |
| **F** | **Coins bounce after a crash** | Borrowed positions are closed by force, whatever the price ([overreaction study](https://ideas.repec.org/a/eee/intfin/v65y2020ics1042443120300780.html)) | 25 coins, without Bitcoin | Crash over 4 or 24 hours x hold 12 or 48 hours = 4 |
| **G** | **Big US stocks bounce after a sharp 3-day fall** | Same as A, for single shares | 136 of the most traded S&P 500 members of July 2016, dead companies included | Fall of 2 or 3 times normal x hold 3 or 5 days = 4 |

**26 versions.** Left out on purpose: holding US shares overnight, because the New York Fed reports that effect [has been about zero since 2021](https://libertystreeteconomics.newyorkfed.org/2026/07/the-disappearing-overnight-drift/);
Germany 30 and the other US indices in A, crude oil in E and dollar-yen in B and C, because similar ideas were already scored there ([ledger](../../docs/price-ledger.md)).

## Exact rules
ATR = the average daily range of the last 20 finished days. Every trade has a hard stop. A price jump past the stop fills at the next opening price. If the stop and the exit fall in the same bar, the stop counts.
Signals use finished bars only, and the trade opens at the next bar's opening price.
- **A:** the day = the index's own exchange hours in whole hours. Buy at the start of the hour in which that market closes, or the first bar after it. Stop 2 ATR.
- **B:** own hours 08:00 to 16:00 local time (Frankfurt, London, Zurich, Sydney, Auckland). US hours: 11:00 to 16:00 New York. Stop 1 ATR. Sundays and Fridays after the New York close never trade.
- **C:** before = 13:00 to 16:00 London, after = 16:00 to 20:00 London. Stop 1 ATR.
- **D:** checked once a day at 17:00 London. Against the move, stop 2 ATR. "Out at the average" is checked daily, 10 days at most.
- **E:** checked at 14:00 New York against the same time a day earlier. Against the move, stop 1.5 ATR.
- **F:** fall of 3 times the usual move over that window (standard deviation of the last 30 days). Buy the next hour, stop 2 ATR.
- **G:** 3-day fall measured against the last 60 days' standard deviation. Buy at the next day's open, sell at the open 3 or 5 days later. Stop 2 ATR.

**Open trades:** A, D, E, F and G hold at most 2 trades at once, like the bot's risk rule, strongest signal first. In B and C all pairs trade together at the same moment, so each day counts as one trade with the risk spread evenly.

## Prices
| Part | Years | Use |
|---|---|---|
| Practice | 2005 to 2022 (coins 2018 to 2022, stocks 2016 to 2022) | Everything up to the lock |
| **Sealed** | **2023 to 2025** | Once, only the locked versions |
| Locked | 2026 | Not downloaded. Needs Rudolph's yes |

Sources: Oanda hourly ([free set](https://huggingface.co/bunqi)), Binance archive, Alpaca daily with splits and dividends. Script: `backtests/search_data.py`.

**Costs, round trip, % of price (assumptions):** indices 0.03, Asia 0.04 · main currencies 0.015 · linked currencies 0.025 · silver 0.10, copper 0.08, platinum 0.15, palladium and gas 0.35, farm goods 0.20 ·
coins 0.30, double the usual, because spreads widen in a crash · stocks 0.08. No overnight fee in the main case (swap-free account, not confirmed for these markets).

## Pass bars
**Step 1, to be locked (practice years).** All of these:
1. Profit factor above 1.0 after costs, and at least 1.0 at double costs.
2. Beats 80% of random versions, using the harder comparison (below).
3. At least half of its neighbours (one choice different) make money.
4. The later half of the practice years also makes money. Many published effects fade.
5. At least 50 trades a year.

The version with the best middle profit factor of itself and its neighbours leads its idea. Then **at most 3 ideas** are locked, highest middle profit factor first. B and C are the same bet, and so are A and G: only one of each pair.

**Step 2, sealed check (2023 to 2025).**
| Grade | Needs |
|---|---|
| **Candidate, waiting for 2026** | Profit factor 1.2+, 150+ trades, worst drop 15R or less, beats 95% of random, all 3 years profitable |
| **Potential** | Profit factor above 1.0 and beats 80% of random |
| **Drop** | Anything else |

**Random comparisons, 300 runs:** A, D, E, F, G: the same signals moved together to other dates. B, C: the same trades at every other hour of the day. For B, C, D and E also a coin flip per month for the direction.

**What luck alone would give:** the whole of step 1 is repeated on randomly moved signals, to count how many ideas would be locked by chance.

## Traps
- **2023 to 2025 is not perfectly sealed.** I know breakouts lost money there in most of these markets, which slightly favours ideas that bet the other way. Published studies also cover some of the markets. A miss counts fully; a pass is weaker and still needs 2026.
- Costs are assumed. Not every market is on Exness.
- Buying shares or coins after a fall also earns when everything rises. The date comparison is there for that.
- Two losing trades at once is normal for A, E, F and G: crashes hit everything together, which is exactly when these ideas buy.
- **At 10 to 100 times the size,** F would break first: there are few buyers in a coin crash.

Tries: 26. Total would go from 522 to 548. Nothing here touches the demo bot, bot code or risk limits.
