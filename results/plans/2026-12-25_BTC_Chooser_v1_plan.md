# Bot, hold or cash: can a chooser beat the Bitcoin bot? (plan, written before any run)

Written 2026-12-25. Rudolph's idea (18:00 UTC): work out when it is smart to run the bot, when to just hold Bitcoin, and when to sit in cash.

**In plain words:** a coach with three players picks one each week. First we ask how good a coach who already knows the results would be, then how often a
normal coach must be right, and only then whether any real coach is that good.
**What would prove it wrong:** a mix that never chooses (half bot, half holding) or the bot alone does as well as every chooser.

The demo bot, its account and all bot code stay unchanged. 2026 is not loaded.

## The three choices
| Choice | Size before scaling |
|---|---|
| Bot | The demo bot's frozen rules at 2.5% risk a trade, Rudolph's highest normal risk (25 Dec) |
| Hold | The whole account in Bitcoin, hard stop 20% below the entry of that stretch, then cash until the next decision |
| Cash | Nothing, earns 0% |

The bot always runs on paper, so a switch to it takes over its open trade, if there is one. Every switch pays spread and slippage on what is bought or sold.
Accounts are valued every 4 hours. Main score, as in the search rounds: **growth per year when sized to the same 20% worst drop**. Plain dollars are shown beside it.

## Part 1. The ceiling (information, nobody can trade it)
- A chooser with perfect hindsight, deciding every week, month, quarter or year, 22 March 2018 to 31 December 2025.
- A chooser that is right only part of the time. When wrong, it takes one of the other two at random. 200 runs for each hit rate. The answer: how often must it be right to beat the bot alone?

## Part 2. Real choosers: 7 rules x 2 rhythms = 14 versions
Decisions on Monday 00:00 UTC or on the 1st of the month, using only days already closed.
"Up" = above the 200-day average. "Wild" = 14-day average range (%) above its middle value of the past 365 days, as in the condition map.

| Rule | Hold | Bot | Cash | Why it could work |
|---|---|---|---|---|
| A. Trend first | Up | Down and quiet | Down and wild | Coins have momentum |
| B. Quiet first | Wild and up | Quiet | Wild and down | Our condition map: the bot earns in quiet markets |
| C30, C90. Recent winner | Whichever made most in the last 30 or 90 days, cash if both lost | | | Strategies may have streaks |
| M. Cheap or expensive | Cheapest third of its own past | Middle third | Most expensive third | Price against what holders paid (MVRV) |
| L. Learner | Highest forecast from six signals, cash if both forecasts are below zero | | | Lets the data choose. Ridge regression, penalty 10, relearned at every decision from the past only, bot for the first year |
| V. Vote | Majority of A, B, C90 and M, tie = bot | | | Errors may cancel |

The learner's signals: price against its 200-day average, 30-day return, trendiness, wildness against its middle value, the bot's last 90 days, MVRV.
No other averages, lookbacks or sizes will be tried. The hold/switch plan of 23 December ruled that out on these prices.

## Practice prices and the bar to lock
Exness Bitcoin, 22 March 2018 to 2025. These years are heavily used, and rule B comes from them, so a pass here proves nothing alone. A version is locked only if all six hold:

| # | Line | Needed |
|---|---|---|
| 1 | Growth at a 20% drop | At least 1.1 x the bot alone, and more than holding |
| 2 | Choosing adds something | More than the fixed half bot, half hold mix |
| 3 | Not luck | Beats 95% of 1,000 copies of its own calendar moved to random dates |
| 4 | Both halves | Beats the bot in 2018-2021 and in 2022-2025 |
| 5 | Not fussy | The same rule in the other rhythm also beats the bot |
| 6 | ETH, unchanged | Beats the ETH bot alone, 2018-2025 |

At most 3 are locked, best growth first. Second case, reported only: overnight fee on buys.

## The exam: Bitcoin 2013 to March 2018, once
Nobody in this project has scored anything on these prices (Bitstamp, 1-minute, warm-up from 2012). Used **only** if a version is locked. Lines 1, 2 and 3 again, with 0.10% spread
and 0.02% slippage a side, and four times that as a second case. The learner is trained on the practice years. A miss is a Drop.
If nothing is locked, the exam stays sealed.

## Traps
- Only two or three big Bitcoin cycles: few truly different decisions.
- 14 versions: about one could pass line 3 by luck alone.
- The bot's own settings were chosen on 2018-2025, which flatters the bot here.
- Counted as whole accounts, apart from the trade-based tries, like the hold/switch test.

## Added 2026-12-25 after the practice run, before the exam
Nothing was locked. Rudolph chose on a decision card to let the near miss, the weekly learner (`L|week`), take the exam once anyway.
Nothing in the rule, the script or the bar changed: lines 1 to 3, all three must hold at 0.10% spread. A miss is a Drop, with no second look.
Checked beforehand without scoring: 0 impossible bars, no missing minutes, and the daily close is within 0.3% (middle value) of Coin Metrics' price. The script was rehearsed on made-up prices.
