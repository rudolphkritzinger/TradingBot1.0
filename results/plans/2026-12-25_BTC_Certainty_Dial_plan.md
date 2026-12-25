# When is it safe to turn the BTC bot's risk up? (plan, written before the run)

Written 2026-12-25, committed before the run. Rudolph asked how to tell certain times from uncertain ones, so the bot can bet more in the first and less in
the second, with as many tests as needed. The goal he named: find when, if ever, it is safe to go to **5% a trade**.

**In plain words:** we give the bot 20 different "weather reports", each known before the trade starts. For each one we check whether the bot really earned more
in good weather. Then we check the same weather report on 16 other coins. Only a report that works in both places may touch the bet size.

## Rules that make this fair
1. **Same average risk.** A dial that simply bets more always looks better. Every dial is compared with a flat bet that has the same average risk, or the same bad-luck drop.
2. **Known before entry.** Each signal uses only completed 4-hour bars before the entry bar, or trades already closed. Each is ranked against its own past (last 365 days,
   at least 60; own-results signals against the last 100 trades, at least 20). Unknown = normal size.
3. **2026 is not used.** The demo trades are the later check.
4. **Nothing in the bot changes.** Bot code and risk rules need Rudolph's OK, and the demo stays at 0.25%.

## Data
- Bitcoin: the bot's 427 backtest trades, 2018 to 2025, Exness prices and costs, no overnight fee (swap-free account).
- Exam: the same frozen rules on 16 other coins, Binance prices, assumed costs: ETH, EOS, XRP, TRX, ADA, ETC, NEO, BNB, LTC, QTUM, IOTA, XLM, ICX, ONT, VET, LINK.
  Their trades were seen before, but nobody sorted them by these signals (except the quiet-market filter, tried on ETH).

## The 20 signals
| Group | Signals |
|---|---|
| Weather | 1 wildness (14-day range in % of price) · 2 wildness rising or falling (5-day against 30-day) · 3 width of the 20-bar box in ATR · 4 straightness of the last 30 days · 5 how unsteady the daily range is |
| Trend | 6 distance from the 200-bar average · 7 last 30 days' move · 8 distance from the 200-day average · 9 distance from the one-year high (6 to 9 counted in the trade's direction) |
| Crowd | 10 volume against its 30-day average · 11 size of the last bar · 12 share of coins trending the same way · 13 ETH (for ETH: Bitcoin) trending the same way · 14 how closely the coins move together |
| Calendar | 15 weekend or weekday · 16 buy or sell |
| Own results | 17 total of the last 10 trades · 18 current drop from the peak · 19 losing streak · 20 days since the last trade closed |

Already seen on Bitcoin, so not fresh there: 1 (quiet was better) and 4 (sideways was better), [condition map](../2026-12-23_BTC_Condition_Map.md).

**The dial:** best third of the signal's range 1.5x, middle 1x, worst third 0.5x (two-way signals: 1.5x and 0.5x). Bitcoin decides which end is "certain". Then it is frozen.

## Tests and pass bar
Score = average result divided by its spread, per trade (the thing that decides how much risk an account can carry). It doesn't change when all bets are scaled.

| Test | Pass needs |
|---|---|
| A. Bitcoin, luck check | better than 95% of 5,000 runs with the same dial shifted to other trades |
| B. Bitcoin, both halves | better than flat in 2018-2021 and in 2022-2025 |
| C. Best of 20 | better than 95% of the best score luck gives when 20 signals are tried, both ends allowed |
| D. Exam on 16 coins, direction frozen | pooled score better than 95% of shifted dials (same shift for all coins), and better than flat on 11+ of 16 |
| E. Neighbours | better than flat with rank windows of 180 and 730 days and with a softer dial (1.25 / 0.75), in 3 of 3 |
| F. Account | at the same bad-luck drop as a flat 2%, the middle weak-edge run grows at least 1 point a year faster |

- **Certain:** all six. Then I write a proposal for the demo.
- **Potential:** A, B and D. Worth watching on demo trades, no change to the bet size.
- **Drop:** anything else.

Also run, as whole methods:
- **G. Certainty score:** all signals that pass A, averaged. And the honest version: each year 2021 to 2025, pick the best signal from earlier years only and use it that year.
  Pass: better score than flat over the five years together and in 3 of 5.
- **H. Account brakes:** halve the bet when the account is 10, 20 or 30% below its peak; and the reverse, 1.5x at a new peak. Compared at equal bad-luck drop. Pass: test F.

## The 5% question
- Safe means the four "not broken" rules of the [risk limits plan](2026-12-24_BTC_risk_limits_sweep_plan.md), unchanged: weak-edge growth of at least 10.3% a year, at most 1 in 4 weak-edge
  runs falling by half, bad-luck drop under 75%, and still growing with three late stops.
- **I. 5% ladder:** certain trades 5%, middle 2%, uncertain 1%, for the signals graded Potential or better, and for quiet markets whatever its grade. Trade-size limit 3x, 5x and off.
- **J. What it would take:** how much must a "certain" trade earn on average before 5% passes the four rules?

Weak edge, late stops, seed, blocks of 8 trades and 10,000 three-year runs: as in the [risk profiles](../2026-12-24_BTC_risk_profiles.md). No caps and no kill switch, so the raw risk shows.

## Traps
- **427 trades is little.** The report states the smallest gap these tests could have noticed. "Not found" is not the same as "doesn't exist".
- **Coins move together,** so 16 coins are far fewer than 16 separate exams. That is why all coins get the same shift in test D.
- **Quiet markets have the tightest stops,** so 5% there means the biggest trades. The 3x rule may refuse exactly those, and a price jump would hurt most there.
- The 20 signals are counted as tries of an idea in the report, apart from the strategy settings count (no strategy setting changes).
- **At 10 to 100 times the size,** the certain trades hit slippage first, because they are the largest.

## Addition, written after tests A to J and before the runs below
Two things changed. Rudolph set the frame (25 Dec): **2.5% is the highest normal risk, and the question is when 5% is safe.** And the first tests showed that calm markets
(signal 1) are the strongest lead: clear on 15 of 16 coins, but only better than 89% of luck on Bitcoin, so by the bar above it is a Drop. The bar stays as it is.
What follows is a look at that lead, not a second chance for it to pass.

- **K. The 2.5% / 5% ladder.** Certain = the calmest third, sixth or tenth of the last year. Certain trades 5%, normal 2.5%, wild third 2.5%, 1.25%, 0.5% or no trade.
  Trade-size limit 3x, 5x and off. 36 ladders. A ladder is worth it only if **all** hold:
  1. it passes the four safety rules;
  2. its middle weak-edge run grows at least 1 point a year faster than a flat 2.5% with the same trade-size limit;
  3. **it stays safe if the signal turns out worthless:** with the dial shifted to random trades, the middle of 200 tries still halves in at most 1 run in 4;
  4. its weak-edge growth beats 95% of those 200 shifted dials.
- **L. One calm score.** The average rank of every weather signal that passed the exam on the coins, same dial, one test on Bitcoin (tests A, B and F). The individual Bitcoin
  results were already seen, so this is weak evidence.
- **M. Dose and response.** Average result per tenth of calmness, on Bitcoin and on the 16 coins. A real effect should fade gradually, not jump.
- **N. Luck in test F.** How often shifted dials pass test F by chance.
- Fix: the "1.5x at a new peak" brake in test H never switched on, because the peak included open profits. It now uses the closed balance.
- Three reverse brakes (1.5x while below the peak) ran without being in the plan. They are reported as extras.

## Second addition, written after K to N and before the runs below
None of the 36 ladders passed. The nearest miss still halved in 25.7% of runs, needed trades of 7.8x the account, and got much worse if calm means nothing. One thing stood out: at 5% the
3x rule **refuses** the calm trades instead of making them smaller. So a last round asks what does work.

- **O. Between 2.5% and 5%.** Normal 2.5%; certain 2.5% (only cutting the wild trades), 3%, 3.5%, 4% or 5%; wild 2.5%, 1.25%, 0.5% or none. Certain = calmest third, calmest tenth, or the
  best third of the calm score (L). Trade-size limit: 3x refusing (today), 3x shrinking the trade to fit, 5x shrinking. The same four checks as K, against a flat 2.5% with the same limit rule.
  Checks 3 and 4 only run where 1 and 2 pass.
- **P. What win rate 5% needs.** A simple coin-toss account, 158 trades in three years, losers -1.02R, average result held at +0.13R (weak) or +0.37R (backtest): the win rate at which a flat 5%
  halves in at most 1 run in 4.
- With this many ladders, some pass by luck. Whatever passes is a proposal to watch on the demo, not a setting to switch on.
