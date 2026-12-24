# BTC trend bot: Safe, Balanced and Bold risk profiles

Run 2026-12-24. Plan written first: [plan](plans/2026-12-24_BTC_risk_profiles_plan.md). Script: `backtests/btc_risk_profiles.py`.
Every number below is in [the results file](2026-12-24_BTC_risk_profiles.json) unless another source is linked. 2026 prices not used. No new
strategy settings, so the tries count does not change.

**In plain words:** same bot, same trades, bigger or smaller bets. Up to 2% a trade, double the bet gives about double the growth and
nearly double the falls. Beyond about 2.5% the falls keep growing and the growth doesn't. The brakes must be set for each size, because today's 12% kill switch would stop the Bold profile in about 9 of 10 runs.

**Status:** Rudolph approved Balanced and Bold on 2026-12-24 and Extra Bold with a 50% kill switch the same day ([section 6](#6-extra-bold)). Extreme (4%) is a
proposal and Claude advises against it ([section 7](#7-extreme-proposal-not-approved)). The demo bot keeps
running on Safe. Nothing here is for the live account.

## 1. The three approved profiles

| | Safe (today, unchanged) | Balanced | Bold |
|---|---|---|---|
| Risk per trade | 0.25% | 0.5% | 1% |
| Daily loss cap | 1% | 1.5% | 3% |
| Weekly loss cap | 3% | 2% | 4% |
| Kill switch, below the account's peak | 12% | 20% | 30% |
| Smallest account that can trade the median 2025 stop | $8,708 | $4,354 | $2,177 |

Everything else stays as in `BTC_trend.set`: 4-loss pause, 3 new trades a day, 3x exposure, news and rollover rules.
Balanced has a lower weekly cap than Safe because the plan's rule takes the tightest cap that costs no growth. Safe's caps are older and looser than
this bot needs.

## 2. What each profile did in 10,000 random three-year runs, brakes on

| Profile | If the edge is like | Yearly growth, middle run | Unlucky run (1 in 20) | Runs that lose money | Worst drop, middle run | Bad-luck drop (1 in 20) | Kill switch fires |
|---|---|---|---|---|---|---|---|
| Safe | Backtest 2018-2025 | +4.8% | +1.2% | 1.0% | 4.0% | 6.5% | 0.0% |
| Safe | Unseen years 2021-2025 | +3.2% | 0.0% | 5.2% | 4.2% | 7.2% | 0.0% |
| Safe | Weak, like 2026 | +1.7% | -1.2% | 17.4% | 4.6% | 8.1% | 0.2% |
| Safe | No edge at all | -0.1% | -2.6% | 51.9% | 5.6% | 10.0% | 1.0% |
| Balanced | Backtest 2018-2025 | +9.7% | +2.3% | 1.1% | 7.9% | 12.6% | 0.1% |
| Balanced | Unseen years 2021-2025 | +6.3% | -0.2% | 5.5% | 8.2% | 13.7% | 0.2% |
| Balanced | Weak, like 2026 | +3.3% | -2.5% | 18.1% | 9.0% | 15.6% | 0.7% |
| Balanced | No edge at all | -0.2% | -5.2% | 52.9% | 10.8% | 19.0% | 3.3% |
| Bold | Backtest 2018-2025 | +19.2% | +3.9% | 1.6% | 15.1% | 23.6% | 0.7% |
| Bold | Unseen years 2021-2025 | +12.3% | -1.0% | 6.5% | 15.8% | 25.8% | 1.5% |
| Bold | Weak, like 2026 | +6.0% | -5.8% | 20.0% | 17.2% | 29.0% | 3.9% |
| Bold | No edge at all | -0.9% | -10.1% | 55.7% | 20.7% | 30.0% | 13.2% |
| 2% risk, no brakes (see section 6) | Backtest 2018-2025 | +38.2% | +6.7% | 1.8% | 27.7% | 41.9% | - |
| 2% risk, no brakes (see section 6) | Weak, like 2026 | +10.3% | -11.3% | 23.2% | 31.7% | 50.3% | - |

**Read the weak rows first.** The backtest rows come from the best of 18 settings, so they flatter the bot.

**Why Bold needs its own brakes:** at 1% risk with today's limits (1% day, 3% week, 12% kill switch), the kill switch fired in 87% of
runs on the backtest edge and 93% on the weak edge, usually after about a year.

**What the kill switch can't do:** spot a bot with no edge in time. With no edge at all, Bold's fired in only 13% of three-year runs. The demo pass bar
([STATUS.md](../STATUS.md), section 3b) is the earlier warning: a 14.4R drop is red, which is about 14% of the account on Bold and under 4% on Safe.

## 3. Was the quick table in chat too rosy?

Slightly: its bad-luck drops were up to 2 points too low (Bold 27% then, 29% now). Its growth numbers hold up. Both earlier estimates were correct sums; they answered different questions.
At 0.5% risk, closed trades only, old overnight fee, one change at a time:

| Step | Bad-luck drop (1 in 20) | Runs with a drop of 12% or more |
|---|---|---|
| Step 7: backtest edge, 427 trades, single trades | 16.8% | 25.9% |
| 165 trades instead of 427 | 13.4% | 8.7% |
| 165 trades, blocks of 8 | 11.2% | 3.3% |
| weak edge by shrinking winners (the chat table) | 14.5% | 12.6% |
| weak edge by cutting every trade (step 7's way) | 19.2% | 36.3% |
| weak edge, single trades | 16.8% | 22.2% |
| weak edge, 427 trades, single trades | 23.4% | 58.9% |

- **Length explains most of it.** Step 7 ([report](2026-12-20_BTC_TrendH4_step7.md)) ran 427 trades, about eight years. The chat table ran three. More time means more chances of a deep drop.
- **Order explains the rest.** Keeping trades in blocks of 8 gives smaller drops than mixing every trade on its own.
- **Both left out falls while a trade is open.** Adding them raises the weak-edge bad-luck drop from 14.5% to 15.7% at 0.5%.
- **With everything included,** 0.5% risk with the old 1/3/12 limits trips the 12% kill switch in 6% of three-year runs on the backtest edge and 18% on
  the weak edge. Use these numbers, not the chat table's.

## 4. How the brakes were chosen

By the plan's rules, fixed before the run.

- **Caps:** 3 full losses a day and 4 a week cost no measurable growth. A daily cap of 2 losses cost about 5%, just over the limit.
- **Kill switch:** the lowest that fires in at most 1% of runs on the backtest edge and 10% on the weak edge.

| Kill switch | Balanced: backtest | Balanced: weak | Bold: backtest | Bold: weak |
|---|---|---|---|---|
| 12% | 6.7% | 19.4% | 84.2% | 90.2% |
| 15% | 1.4% | 6.3% | 50.5% | 67.3% |
| 20% | 0.1% | 0.7% | 14.6% | 32.2% |
| 25% | 0.0% | 0.0% | 3.3% | 12.2% |
| 30% | 0.0% | 0.0% | 0.7% | 3.9% |
| 35% | 0.0% | 0.0% | 0.1% | 0.9% |
| 40% | 0.0% | 0.0% | 0.0% | 0.2% |

Balanced missed 15% narrowly (1.4% against 1%), so the rule gives 20%. 15% is a fair stricter choice.

## 5. Checks on the choice

| Check | Safe | Balanced | Bold |
|---|---|---|---|
| One year, weak edge: runs that lose money | 30.3% | 30.7% | 32.0% |
| One year, weak edge: bad-luck drop | 5.4% | 10.6% | 20.0% |
| Eight years, weak edge: kill switch fires | 2.5% | 5.5% | 18.6% |
| Every trade mixed on its own, weak edge: kill switch fires | 0.6% | 1.8% | 7.9% |
| Overnight fee charged again, backtest edge: yearly growth | +4.6% | +9.2% | +18.2% |
| Real order 2018 to 2025: worst drop | 3.5% | 6.7% | 12.8% |
| Largest trade size against the account (limit 3x) | 0.39x | 0.78x | 1.56x |

## 6. Extra Bold

**In plain words:** twice Bold's bet. It makes the most money when the edge is real, and it can halve the account even then. Only for money you can lose.

Risk per trade 2%, daily cap 4%, weekly cap 8%, kill switch 50%, picked by the same rules (plan addition written before the run).

| If the edge is like | Yearly growth, middle run | Unlucky run (1 in 20) | Runs that lose money | Worst drop, middle run | Bad-luck drop (1 in 20) | Kill switch fires |
|---|---|---|---|---|---|---|
| Backtest 2018-2025 | +37.3% | +6.5% | 2.0% | 27.2% | 41.1% | 0.7% |
| Unseen years 2021-2025 | +23.1% | -2.9% | 7.4% | 28.5% | 44.4% | 1.5% |
| Weak, like 2026 | +10.6% | -11.5% | 22.2% | 30.8% | 49.0% | 4.1% |
| No edge at all | -2.4% | -18.7% | 58.0% | 36.4% | 50.0% | 13.5% |

| Kill switch | Fires, backtest edge | Fires, weak edge | Yearly growth, weak edge |
|---|---|---|---|
| 30% | 33.8% | 53.7% | +5.9% |
| 35% | 15.3% | 33.4% | +8.9% |
| 40% | 6.2% | 18.7% | +10.2% |
| 45% | 2.2% | 9.3% | +10.5% |
| 50% | 0.7% | 4.1% | +10.6% |
| 55% | 0.1% | 1.4% | +10.6% |

- **40% is a fair stricter choice.** It costs little growth, but stops the bot in more runs, and a stopped bot needs a decision from Rudolph.
- **After a full loss, the bot stops for the day,** because a second loss could pass the 4% cap.
- **Bigger bets pay less and less.** From Bold to Extra Bold on the weak edge, growth goes from 6.0% to 10.6% a year, and the bad-luck drop from 29.0% to 49.0%.
- With every trade mixed on its own, the weak-edge kill switch fires in 10.0% of runs, right at the 10% line.
- 1 of the 427 past trades would have been bigger than 3x the account, so the bot would refuse it.
- Smallest account for the median 2025 stop: $1,088. In the first year on the weak edge, 33.7% of runs lose money.
- A losing streak of 10 in a row happened in the backtest. At this size it costs about 18% of the account.

**Against holding Bitcoin** (real trade order, February 2018 to 2025, $10,000 start): Bold $40,536 with a worst drop of 12.8%, Extra Bold $129,109 with 25.5%, holding $106,049
with 77.6% ([numbers](2026-12-24_BTC_profiles_vs_hold.json), `research/btc_profiles_vs_hold.py`). This is the backtest edge, so it flatters the bot.

## 7. Extreme (proposal, not approved)

**In plain words:** four times Bold's bet, twice Extra Bold's. It does not double the gains. On the backtest edge it earns a little more, on the two weaker
edges it earns less, and in most runs the account falls by half at some point. **Advice: don't use it. Extra Bold is the sensible ceiling.**

Risk per trade 4%, daily cap 12%, weekly cap 16%, kill switch 80%, picked by the same rules (second plan addition, written before the run).

| If the edge is like | Yearly growth, middle run: Extra Bold | Extreme | Bad-luck drop (1 in 20): Extra Bold | Extreme | Falls by half or more: Extra Bold | Extreme |
|---|---|---|---|---|---|---|
| Backtest 2018-2025 | +37.3% | +43.7% | 41.1% | 70.8% | 0.7% | 50.0% |
| Unseen years 2021-2025 | +23.1% | +19.7% | 44.4% | 74.9% | 1.5% | 59.7% |
| Weak, like 2026 | +10.6% | +0.1% | 49.0% | 80.0% | 4.1% | 71.2% |
| No edge at all | -2.4% | -19.0% | 50.0% | 80.0% | 13.5% | 86.3% |

- **It only just meets the plan's bar** (the middle run on the weak edge makes money): +0.1% a year. With every trade mixed on its own it is -0.6%, and over
  eight years -0.7%, so in practice it is zero.
- **Runs that lose money, weak edge:** 49.8%, against 22.2% on Extra Bold.
- **An 80% kill switch hardly protects anything.** Lower ones fire too often to pass the rule: 50% fires in half of the runs even on the backtest edge.
- **Real trade order, 2018 to 2025, $10,000 start:** $169,101 with a worst drop of 63.7%. Extra Bold: $129,109 with 25.5%.
- Smallest account for the median 2025 stop: $544.

**Why it falls short:**
1. **The bot refuses trades bigger than 3x the account.** At 4% that blocks 20 of the 427 past trades, and they were good ones (+48R together,
   [other run](2026-12-24_BTC_extreme_risk.json), `research/btc_extreme_risk.py`).
2. **Deep falls are hard to climb out of.** After an 80% drop the account must grow five times over to get back. Even without the 3x limit, the weak edge gives
   +11.0% a year at 4% ([numbers](2026-12-24_BTC_extreme_risk_no_size_limit.json)), against +10.6% for Extra Bold with the limit.

**How growth changes with the bet size** (no caps and no kill switch, 3x limit on; added after seeing the Extreme result):

| Risk per trade | Yearly growth, backtest | Yearly growth, weak | Bad-luck drop, weak | Falls by half or more, weak |
|---|---|---|---|---|
| 1% | +19.3% | +5.9% | 29.2% | 0.0% |
| 2% | +38.2% | +10.3% | 50.3% | 5.3% |
| 2.5% | +47.5% | +12.1% | 58.6% | 16.0% |
| 3% | +41.6% | +5.0% | 67.4% | 36.5% |
| 4% | +43.7% | -0.1% | 80.1% | 71.6% |
| 5% | +26.9% | -12.7% | 89.0% | 92.0% |

A wider sweep followed: [how far the risk can be pushed](2026-12-24_BTC_risk_limits_sweep.md).
Growth peaks around 2.5% and then falls, because the 3x limit starts to block trades. 2.5% was spotted after the fact, so treat it as a hint, not a tested pick.

**Two Extreme runs exist.** The chart against holding Bitcoin used a daily cap of 8% and ends at $145,143. This report uses 12%, because 8% costs 8.2% of the
yearly growth and the plan allows 5%. Both say the same thing.

## Limits

- No profile makes a weak bot good. With no edge the middle run loses money at every size, and bigger bets lose more.
- Mixing single trades on the weak edge, Bold's kill switch fires in 7.9% of runs, still under the 10% line but twice as often.
- Not simulated: news pause, spread filter, lot rounding, and stops filled far past their price in a crash. A stop filled three times too far costs 6%
  of the account on Extra Bold, 3% on Bold and 0.75% on Safe.
- The worst trade in the data lost 1.12R. A worse one can happen.
- One Bitcoin bot alone on the account. A second coin on the same account needs the caps worked out again.
- **If this ran 10 to 100 times bigger:** bigger bets hit slippage first, because breakout orders sit where everyone else's do. Bold gets there at a
  quarter of Safe's account size.
