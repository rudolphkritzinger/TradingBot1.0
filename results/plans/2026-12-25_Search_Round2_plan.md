# Search round 2: plan, written before the run

**In plain words:** round 1 taught us that small moves get eaten by costs, and that buying a falling price doesn't go together with a hard stop. So this round tries four ideas where
someone reacts late, or is forced to act, and where the expected move is much bigger than the cost. Same auditions, same bar, same rules as [round 1](../2026-12-25_Search_Round1.md).

| | Idea | Why it could work | Evidence, honestly | Versions |
|---|---|---|---|---|
| **H** | **Buy stock indices the morning after fear jumps** | Investors pay to get rid of risk, and buyers get paid for taking it | US shares made about 0.48% the day after a big jump in the VIX, 1986 to 2018 ([study](https://www.nber.org/system/files/working_papers/w25817/revisions/w25817.rev0.pdf)). The same study found nothing for jumps in plain price swings | Top 10% or 20% of jumps x hold 1 or 3 days |
| **I** | **Coins that haven't followed Bitcoin yet** | News reaches the smaller coins later, because few people watch them all | Coins predict each other's next returns ([study](https://ideas.repec.org/a/eee/dyncon/v163y2024ics0165188924000551.html)) | Bitcoin's move over 4 or 24 hours x hold 12 or 48 hours |
| **J** | **Against the crowded side in coins** | Traders on borrowed money pay each other a fee. When one side pays unusually much, it is crowded and gets forced out | I found no study that proves it. The reason is mechanical | Most extreme 5% or 10% x hold 3 or 7 days |
| **K** | **Commodity currencies that haven't followed raw materials yet** | Australia, New Zealand and Canada earn their money from raw materials | Weak: the lagged effect exists day to day, but comes and goes ([study](https://www.nber.org/papers/w17998.pdf)) | Move of 1 or 1.5 times normal x hold 2 or 5 days |

**16 versions.** VIX = the US stock market's fear gauge.

**Left out on purpose:**
- Buying shares after good company news: the effect [has gone for all but the smallest companies](https://anderson-review.ucla.edu/is-post-earnings-announcement-drift-a-thing-again).
- Natural gas after the weekly storage report: one market, about 50 trades a year at best, so it can hardly reach the bar.
- Following a huge day in raw materials, the opposite of round 1's failed idea: 2023 to 2025 is already used for "go with the move" ideas on those markets ([ledger](../../docs/price-ledger.md)).

## Exact rules
Hard stop on every trade: 2 ATR (the average daily range of the last 20 finished days). Signals use only what was known before the entry. Entry at the next bar's opening price. At most 2 trades open,
one per market, strongest signal first. A price jump past the stop fills at the next opening price.
- **H:** Japan 225, Euro 50, US 2000 (one per part of the world). Signal: the VIX rose, and its one-day change is in the top 10% or 20% of the last 500 days. Buy at the first hour of that index's own next
  exchange day. Sell after 1 or 3 exchange days. Buy only.
- **I:** 25 coins, every hour. Bitcoin moved more than 2 times its normal over the window, and the coin made less than half of that move (each measured against its own normal). Trade the coin in Bitcoin's direction.
- **J:** the same 25 coins, once a day at 00:00 UTC. The fee's average over the last 9 payments is in the lowest or highest 5% (10%) of the last 270. Buy if it is in the low end and negative. Sell if it is in
  the high end and above the normal 0.01%.
- **K:** AUD, NZD and CAD against the dollar, once a day at 17:00 London. The average 5-day move of eight raw materials is more than 1 (1.5) times normal, and the currency made less than half of it. Trade the
  currency in the same direction.

## Prices
| Part | Years | Use |
|---|---|---|
| Practice | H and K 2005 to 2022, I 2018 to 2022, J July 2020 to 2022 | Everything up to the lock |
| **Sealed** | **2023 to 2025** | Once, only the locked versions |
| Locked | 2026 | Not used. Needs Rudolph's yes |

Costs, round trip, % of price (assumptions): indices 0.03 to 0.04, coins 0.15, currencies 0.015. No overnight fee. Oanda, Binance, and a [public copy of Cboe's VIX file](https://github.com/datasets/finance-vix).

## Pass bars: the same as in round 1
**To be locked (practice years), all of these:** PF above 1.0, and at least 1.0 at double costs · beats 80% of random versions on the harder comparison · at least half of its neighbours make money ·
the later half of the years makes money · at least 50 trades a year. The best version leads its idea, and **at most 3 ideas** are locked. (PF = money won divided by money lost.)

**Sealed check:** **Candidate, waiting for 2026** = PF 1.2+, 150+ trades, worst drop 15R or less, beats 95% of random, all 3 years profitable. **Potential** = PF above 1.0 and beats 80%. **Drop** = anything else.

**Random comparisons:** 300 runs with the same signals moved to other dates; for I, J and K also 300 coin flips per month for the direction.

**Luck is counted over both rounds:** 42 versions together. Round 1 alone would already lock 0.52 ideas by luck.

**If nothing passes, the search stops here.** No round 3 without rethinking the approach.

## Traps
- **The seal is weaker for coins.** Breakout and calm-market ideas were already scored on most of these coins' 2023 to 2025 prices. I and J bet for other reasons, but I know how those years went for trends.
- J has only two and a half practice years, with one boom and one crash in them.
- The 25 coins are ones that still traded in 2025, or nearly all of them. Dead coins are missing, which flatters buying.
- H buys after bad days, close to what failed in round 1. The difference is the fear gauge, and holding for days, not hours.
- Coins move together: 2 open trades are often one bet.
- **At 10 to 100 times the size,** I breaks first: small coins are thin, and slow followers disappear when more people chase them.

## Changed before the run
A test that hides the future from the script found a small mistake shared with round 1: a market's very first bar could read the last price in the file. It is fixed. Round 1 was run again: still 0 of 26 locked.

Tries: 16. Total would go from 548 to 564. Nothing here touches the demo bot, bot code or risk limits.
