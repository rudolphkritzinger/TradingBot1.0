# How far can the BTC bot's risk be pushed? (plan, written before the run)

Written 2026-12-24, committed before the run. Rudolph asked for "a bunch of tests with different risk profiles to see how far I can push it", and what
happens at 3% if the bot doesn't block as many trades.

**In plain words:** turn the bet size up step by step until the account breaks, with the bot's "no trade bigger than 3x the account" rule on, loosened and off.

## What runs
- Risk per trade: 1, 2, 2.5, 3, 3.5, 4, 5, 6, 7, 8, 10 and 12%.
- Trade-size limit: 3x the account (today), 5x, 8x, and off.
- Same 427 trades, same simulation, seed and 10,000 three-year runs as [the risk profiles](../2026-12-24_BTC_risk_profiles.md). No daily or weekly cap and no kill
  switch, so the raw risk shows. 2026 prices are not used.
- Edges: backtest, unseen years, weak (like 2026), and **weak with late stops**: three losing trades, evenly spread over the list (about one every 2.6 years),
  lose three times what they should, as if the price jumped past the stop. This is an assumption, not something the data shows.
- Known already: at a 3x limit, growth on the weak edge was highest near 2.5%, and 4% earned about nothing.

## What counts as broken (fixed now)
A setting is broken if **any** of these is true:
1. The middle weak-edge run earns less than Extra Bold's raw 10.3% a year. More risk for less money is pointless.
2. More than 1 in 4 weak-edge runs fall by half or more.
3. The bad-luck drop (1 in 20 weak-edge runs) is 75% or more. The account then needs four times its money to get back.
4. The middle run with late stops loses money.

Then, for the highest unbroken setting and for 3% with a 5x limit, daily cap, weekly cap and kill switch are chosen by the rules of the risk profiles plan.

## Traps
- With this many settings the best one looks better than it is. Trust the shape of the curve, not the single winner.
- The 3x limit is a confirmed risk rule. This run changes nothing in the bot. Loosening it needs Rudolph's explicit OK.
- The limit protects against price jumps past the stop, which this data barely contains. So its benefit is understated here. The report therefore also shows what
  one sudden jump would cost at each limit.
