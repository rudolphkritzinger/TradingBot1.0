# Oil: Thursdays, big days and weekday profiles (ideas 5, 8 and 14): test plan

Written 2026-12-24, before any version was run. Rudolph chose these ideas, which unparks USOIL for research only.
Every number below is Claude's choice. From the [ranked list](../2026-12-24_Pattern_ideas.md).

**In plain words:** first, is Thursday really special? Second, when oil is having a big day, does it keep going? Third, does giving each weekday its own
"usual direction" help, or is it just the second idea in disguise?
**What would prove it wrong:** shuffled weekday labels do as well as the real ones.

A session runs from 00:00 to 23:00 SA time in the New York summer and 01:00 to 24:00 in winter (18:00 to 17:00 New York). Always flat at the end.

## Versions (6)
| | Rule |
|---|---|
| O1 Thursday | Buy at Thursday's session open, sell at its end. Not tuned |
| O2 to O5 Big day | At 11:00 or 13:00 New York, if the move since the open is 1.5 or 2 times its usual size at that time (last 20 sessions), follow it to the end |
| O6 Weekday profile | Each January, a weekday's direction is the sign of its average session over the 5 years before. Trade it only if the price is already on that side at 04:00 New York (10:00 SA time in summer), and hold to the end. Not tuned |

Hard stop: one average daily range (last 20 sessions), which is 1R. Also reported, without trades: how much oil moves on each weekday, and the 16:30 to 18:00 stretch from the chart.

## Prices
| Part | Years | Source |
|---|---|---|
| O1 | 2005 to 2025 | Oanda oil minute prices, [the set behind the chart](https://huggingface.co/datasets/bunqi/OANDA_WTICOUSD_West-Texas-Oil) |
| O2 to O5: pick one | 2005 to 2012 | Same |
| O2 to O5: check, once | 2013 to 2025 | Same |
| O6 | 2010 to 2025, because it needs 5 years first | Same |
| Thursdays after the chart ended | 22 October to 23 December 2026, O1 only, for information | Same. About 8 days, too few to prove anything |

The rest of 2026 stays locked. The [older free set](https://github.com/FutureSharks/financial-data) (2005 to May 2020) is used to check that the two agree.
Sessions with a price under $10 (April 2020) are left out, and the result with them is shown too.

## Costs and comparisons
- Costs: 0.05% of price for the round trip plus 0.01% slippage per side, my assumption. The real Exness spread must be measured. Then double.
- O1: 10,000 shuffles of the weekday labels, compared with the **best** of the five days, because Thursday was picked for being the best.
- O2 to O5 (2,000 runs): coin-flip direction; the same clock time on random days.
- O6 (2,000 runs): shuffled weekday labels; and the same rule with no weekday at all, simply following the 04:00 direction. If that does as well, the weekday adds nothing.

At 10 to 100 times the size: fills around news get worse first, and a stop can be jumped.

## How it is judged
The proposed [score from 0 to 100](../2026-12-24_Pattern_ideas.md) on the check years: profit factor (money won divided by money lost) 30, hardest random comparison 30,
profitable years 20, profit factor at double costs 20. **60 or more: dig deeper. 35 to 59: shelf. Under 35: set aside.** Under 100 trades: 60 at most.
The old grade (Drop, Potential, Candidate) is shown beside it. A good score leads to more research, never straight to the demo; the Candidate bar still guards that.
**Tries:** every version in the table counts in STATUS.md.
