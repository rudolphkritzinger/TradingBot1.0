# Trading bot project: full review

26 December 2026. Written by Claude, the AI that also did most of the work reviewed here, so read the self-criticism as incomplete. This is research, not financial advice.

## 1. The short version

**The project has one real lead, a safe way of testing it, and far too much paper around it.**

- **The lead:** a Bitcoin bot that follows big moves. It made money on every long stretch we tested. It has just started on a practice account, and it hasn't made a real trade yet.
- **The size of the prize:** at today's careful setting, expect roughly 2% to 5% a year before surprises, not the large numbers in our research tables.
- **The doubt:** nearly all its profit comes from a few huge trades and from Bitcoin rising. Since 2021 its short trades have made nothing.
- **The search for more:** 62 rounds gave no second, independent edge. All four teams that passed a check lean on the same Bitcoin bot.
- **The retests of 26 December:** six shelved ideas each sat one exam on prices they had never seen. None passed, and all six are now dropped.

**What went well:** rules written before tests, failures logged, and no real money risked.
**What went badly:** too many ideas on the same old prices, too many pages, and a practice test that is easier to pass than it looks.

**What I suggest, in this order:**

1. **Keep the bot switched on.** It was off for 44 of its first 93 hours.
2. **Stop searching old prices.** Don't start round 63.
3. **Finish what is already started:** the Bitcoin bot, then the ETH bot. Build nothing else.
4. **Tighten the gate to real money.** As written, a bot with no edge gets through almost half the time.
5. **Decide what success means:** how much money, how big a fall you accept, and what you'd do with the money otherwise.
6. **One short update a week,** and one page to look at.

## 2. Where things stand today

| Track | Status | What it can still teach us |
|---|---|---|
| Bitcoin trend bot | On a practice account since 22 December 2026. No real trade yet | Does it work in real time? Needs about 30 trades, or 6 months |
| ETH bot, same rules | Code written, not compiled or installed | More trades sooner, but ETH and Bitcoin move together |
| Bitcoin and ETH on one account ("team C") | Code waits for approval | Only if the shared brakes work. It's no new proof of an edge |
| One bot for all players on a crypto exchange | Plan only | Nothing until the parts are proven |
| Paper race, 8 runners | Starts 1 January 2027, first result 6 February | The only clean test of the teams |
| Real money | Locked | |

**The bot's log, read on 26 December.** It was off three times: 18 hours (MetaTrader closed), 2 hours (a restart, cause unknown) and 24 hours (probably the PC asleep). No trade was missed, because the price made no new low while it could only sell short. With an open trade, the stop at the broker would have stayed, but it would not have trailed the price.

## 3. Background for an outside reader

**Who and what.** One person with a home PC wants an automated trading bot. They are learning as they go. Claude does the research and the code and proposes; the owner decides.

**Tools.** Python for research. The final bot is in MQL5, the language of the MetaTrader 5 trading program, at the broker Exness. Prices come from the broker and free public sources.

**Why the rules are strict.** An earlier bot without stop-losses, which added to losing trades, lost everything in every test.

**Rules that never bend**
- Every trade has a hard stop at the broker. Never add to a loser.
- Risk 0.25% of the account a trade, at most 1% lost a day and 3% a week. A kill switch stops everything 12% below the account's high point.
- No real money before the practice test passes.

**The ten steps:** ground rules, idea, data, research, written rules, backtest, stress test, build, practice test, small live test. The Bitcoin bot is at step 9.

**Words used below**

| Word | Meaning |
|---|---|
| R | The amount risked on one trade. +3R is a win of three times the risk |
| Profit factor (PF) | Money won divided by money lost. 1.0 is break-even |
| Worst drop | Largest fall from a high point |
| Gain for the risk | A year's average profit divided by its usual swing (Sharpe ratio) |
| Check | One look, once, at years kept aside. Miss it and the idea is dropped |
| Locked | Settings frozen before that look |
| Team | Several rules run together, each with equal risk |
| Growth at a 20% drop | Growth a year after sizing the bets so the worst fall was 20%. It makes strategies comparable. The size is chosen with hindsight, so it's no forecast |

**How an idea is judged**
1. Write the rule, the reason it should work, the costs and the pass bar before looking.
2. Test on "practice years". Compare with random trades, double costs and nearby settings.
3. Lock at most a few. Look once at the years kept aside.
4. Follow survivors on paper, on new prices.
5. Build, then test on a practice account.

**Grades:** Drop, Potential (worth one more try), Candidate (passes the strict bar on unseen prices). **Nothing has ever reached Candidate,** and that includes the Bitcoin bot.

## 4. The Bitcoin bot: the evidence

**The rule.** On 4-hour bars, buy when the price passes its highest point of the last 20 bars, but only above its 200-bar average. Sell short in the mirror case. The first stop is 2 times the average bar range (ATR) away. The stop then trails the best price by 4 ATR. There is no profit target. That gives about 50 to 60 trades a year.

### For
| Period | Trades | PF | Total | Were these years clean? |
|---|---|---|---|---|
| 2013 to March 2018 | 251 | 2.72 | +207.6R | Yes, the rule was frozen first. No pass bar had been set |
| 2018 to 2025 | 427 | 1.61 | +149.3R | No, the best of 18 settings was picked here |
| of which 2021 to 2025 | 283 | 1.42 | +69.8R | Partly: picked blind each year, from a menu made with these years in view |
| 2026 to mid-December | 62 | 1.21 | +8.2R | Yes, opened once |

- **The clean early years are the best evidence.** On 2013 to March 2018, random directions did as well only 0.004% of the time, or 2% after allowing for 576 tries. Without its best 10 trades it still made +105R. But always buying at the same moments made +181.8R against the bot's +202.1R (both with the overnight fee), so most of it was Bitcoin rising.
- It still earned at double costs (PF 1.50 on 2018 to 2025). The 2018 to 2026 rows also charge overnight fees, which this account doesn't pay at the moment.
- The bot's code makes the same decisions as the backtest: 427 of 427 trades, once a cautious shortcut of the backtest is copied.
- At the same 20% worst drop it mostly beat holding Bitcoin:

| Growth a year at a 20% drop | Bot | Holding Bitcoin |
|---|---|---|
| 2013 to March 2018 | 99.5% | 30.2% |
| July 2018 to 2022 | 32.5% | 7.9% |
| 2023 to 2025 | 42.1% | 42.2% |
| January to 23 November 2026 | 10.3% | -15.1% |

- **The price source matters.** The 2023 to 2025 figure uses the broker's prices. On prices from the Binance exchange the bot made 31.5%, and holding 42.2%.

### Against
- **The edge has shrunk in every newer period:** 2.72, then 1.61, then 1.21.
- **A few trades carry it.** The best 10 of 427 made 122R of the 149R. Without them PF is 1.11, and on 2021 to 2025 the bot would have lost 38.8R. That's normal for trend following, but it makes 30 trades a poor test.
- **Selling short adds little.** Buys made +125.3R and shorts +24.0R. Since 2021, shorts made -2.2R.
- **Much of it is Bitcoin rising.** On 2021 to 2025, always buying at the same moments made +72.6R against the bot's +69.8R. In two versions of the random-direction test, luck did as well 15% and 22.5% of the time there. Our limit is 5%.
- **Those five years alone don't prove an edge.** The average trade was +0.25R, and the likely range runs from -0.05R to +0.60R.
- **Luck can't be ruled out on 2018 to 2025.** Random directions with the same exits do this well 0.26% of the time. But after 576 tries, the best one would look this good by luck 78% of the time. That sum treats all tries as separate, so it is on the harsh side.
- **It doesn't travel.** None of 21 other groups of markets passed. On eight coins nobody had looked at, PF was 1.08. ETH does well, but it was picked as the best of eight.
- **It was let through by exception.** It failed one line of its own bar, because 2022 lost 2.8R. The owner allowed the 2026 check anyway.

**My reading:** probably a real edge that looks weaker since 2021, and mostly specific to Bitcoin. Its main worth is avoiding Bitcoin's deep falls, not beating it in good years.

### What it could earn
Middle result of 10,000 simulated three-year runs with the brakes on, at 0.25% risk:

| If the edge is like | Growth a year | On a $25,000 account | Three-year runs that lose money |
|---|---|---|---|
| The backtest, 2018 to 2025 | +4.8% | about $1,200 | 1% |
| 2021 to 2025 | +3.2% | about $800 | 5% |
| 2026 | +1.7% | about $425 | 17% |
| No edge | -0.1% | about -$25 | 52% |

Doubling the risk roughly doubles both columns, up to about 2.5% a trade. Beyond that the falls keep growing and the growth doesn't.

## 5. The practice test is easier to pass than it looks

**This is the most important new finding of the review.** The approved rule: after 30 trades, green means a total of -0.2R or better and a worst drop of 9.6R or less. Green, plus a working machine, opens the door to small real money. Amber means wait for 60 trades.

I replayed that rule 40,000 times:

| If the bot's true edge is | Green at 30 trades | Green at 30, or later at 60 |
|---|---|---|
| Like the backtest | 66% | 77% |
| Like 2026 | 53% | 62% |
| **None at all** | **41%** | **47%** |

- So green says "nothing is badly broken". It does not say "it works".
- Our rule for paper tests is stricter than our rule for real money: 100 trades, PF 1.2, and better than 95% of random versions.
- **No practical test can prove this bot.** Separating an edge as good as the backtest from luck takes about 380 trades, or 7 years. With the 2021 to 2025 edge it takes about 760.

I designed this gate, and I should have shown this table when it was approved.

**Suggested change.** Keep Part A (the machinery) as it is. Call Part B a safety check. Then treat the first real money as a paid experiment: an amount the owner can afford to lose completely, half risk, a fixed total loss at which it ends for good, and no increase before 100 trades. This changes an agreed rule, so the owner has to approve it.

## 6. All the ideas

### Retests of 26 December
Nineteen ideas were graded Potential. Six of them could still be tested on prices they had never been scored on: older years, or other countries. Each got one frozen version, one exam and one strict bar, all written down first. The other 13 stay on the shelf. For most, no unseen prices are left or their one try is used. One is covered by another test, and two had already stopped working in later years.

**Result: 0 of 6 passed. All six are now Drop.**

The bar for the first five: PF 1.2 after costs, 150 trades, profit in 75% of the years, worst drop of 15R or less, better than 95% of random versions, PF above 1.0 at double costs, and still working in the later years.

| Idea | Exam years | PF | Years with a profit | Lines missed |
|---|---|---|---|---|
| US500, first break of the opening range | 2005 to 2023 | 0.85 | 11% | 6 of 7 |
| Government bonds at month end, seven more countries and older US years | 1978 to 2024 | 1.24 (1.09 abroad since 2015) | 57% | 1 of 8 |
| Month-end laggard: own whichever of shares and bonds fell behind | 1982 to 2024 | 1.50 (0.96 abroad since 2015) | 67% | 1 of 8 |
| Gold into the weekend | 1975 to 2006 | 1.00 | 50% | 5 of 7 |
| Breakout after a quiet day, five markets | 2003 to 2017 | 1.11 | 53% | 5 of 7 |

The sixth, owning a share index only above its 200-day average, was tried in ten countries. It grew 1.7% a year and simply holding grew 2.2%, at the same worst drop.

- **The two month-end ideas came closest.** They missed only the line on good years. They look real in the past, but outside the US they have hardly paid since 2015.
- **The month-end exams weren't fully unseen.** An earlier round had traded the UK and Germany at month end with another rule, on 1997 to 2014. So the years since 2015 are the cleanest.
- **One earlier test was unfair.** The first laggard test compared itself with days that were bad by selection. A fair comparison gave it the same grade.

**What do the coin bots add to the teams?** We replaced their rules with simply owning the coins, then left the coins out. Growth a year at the same 20% drop, July 2020 to 2025, years already seen:

| Team | With the bots | Coins simply owned | No Bitcoin or ETH bot |
|---|---|---|---|
| A | 57.7% | 33.3% | 46.5% |
| B with helper | 65.9% | 39.1% | 42.1% |
| C | 50.0% | 26.5% | 15.8% |
| First with helper | 45.8% | 36.9% | 27.4% |

So over the whole stretch the timing rules added something that owning the coins didn't. Team C depends on them most. For teams A and B, leaving the coins out was better than simply owning them.

### Everything tried, by family
STATUS counts 576 settings in trade-by-trade tests, and about 123,600 in whole-account tests. Nearly all of the second number are automatic mixes of the same few players: 99,302 come from one round.

| Family | What we tried | Outcome |
|---|---|---|
| US index, within the day | Opening range, gap fade, last half hour, pullback, overnight range, noise band | Break-even before costs, losing after |
| Trend rules | Bitcoin, ETH, 204 other markets, 28 futures, stocks at new highs | Bitcoin and ETH only |
| Tuning the Bitcoin bot | 40 versions, 15 repairs, a "defender", switching to holding or cash, options instead of stops | Nothing beat the simple rule |
| Coins | Late followers, new listings, crowded trades, order flow, coin against coin, day trades | Good up to 2022, mostly gone since. One helper passed, then lost about 20% in each of the last two quarters of 2025 |
| Fees and lending | Funding fees, dated futures, staking, lending dollars | A real income, but shrinking, and an exchange can fail. The fees can't be earned at Exness |
| Calendar | Month end, turn of month, Tokyo payday, bond auctions, seasons, company buy-back weeks, January funds | Often real, but small and fading |
| US companies | Strong stocks, news, takeovers, index changes, big investors, same-day moves | All dropped, in several separate tests |
| Forced sellers and gaps | Rebalancing funds, blank-cheque companies, closed-end funds, preferred shares, fallen bonds | Costs took most of it |
| Options and odds | Selling and buying insurance, a prediction market | Fairly priced |
| Savings-like | Nasdaq fund, with timing, leverage or insurance | Timing gives a calmer ride with less growth. Adding the Bitcoin bot beside the fund helped, on years already seen |
| Gold and oil | Gold in five ways, oil by weekday | All dropped. The last one, buying into the weekend, failed its retest |

### The four teams
The "helper" bets against newly listed coins and owns Bitcoin, ETH and older coins.

| Team | Passed on 2023 to 2025 | 2026, once. Growth at a 20% drop, 11.4% needed |
|---|---|---|
| A: both bots, Nasdaq trend, fees, coins in uptrends | Yes | 9.3%, missed |
| B: both bots, other coins' fees, coins in uptrends, gold trend. Helper added later | Yes | 8.9%, missed |
| C: both bots, both fees, index dips | Yes | **19.6%, passed** |
| First: Bitcoin bot, Nasdaq trend, bonds, gold, fees. Helper added later | Yes | 6.8%, missed |

- **These are cousins, not four proofs.** The first team moved almost exactly like the Bitcoin bot (0.97, where 1 is identical).
- **Most of their members were picked with 2023 to 2025 already in view.**
- **Team C's pass is thin.** If no team were better than the bot, at least one of four would still pass 34% of the time. So the pass is hardly evidence by itself. One day in August brought 16.3%, and without its five best days it would have lost 18.8%. One member, index dips, has since failed on older years.

### What the search taught us
1. **Old prices flatter.** The middle idea kept 39% of its score on unseen years, and 29% since round 16.
2. **Checks passed:** 5 of 32 in rounds 1 to 46, and 0 of 3 after that. All five came from rounds 3, 4 and 12.
3. **Known patterns fade.** Published research says the same: stock patterns earned 26% less on later data and 58% less after publication (McLean and Pontiff, 2016).
4. **Costs decide.** Anything that trades often needs a far bigger move than the spread.
5. **Our detector is weak too.** On made-up prices it found only 28% to 42% of edges almost as good as the bot (37% to 78% after a later change). So "nothing found" doesn't mean "nothing there".

## 7. The process, honestly

### What works
- **Pass bars are written before the run,** and failures are kept.
- **Kept-aside years are guarded,** with a ledger of which prices are used.
- **Costs are included** from the start, with a double-cost test.
- **Safety came first.** The leverage limit, news pause, daily cap and kill switch were each triggered on purpose before the start.
- **Most ideas get closed after a miss.** The trend idea is the exception: it got several extra rounds of tuning.
- **Exceptions are logged** with their reasons.

### What doesn't
| Problem | Evidence | Whose doing |
|---|---|---|
| **Too much, too fast** | 62 rounds in under 20 hours. A person can't judge that, so approval became a formality | Mostly Claude. The owner said don't stop, but I set the pace |
| **Too much to read** | About 110,000 words of reports, guides and status, plus a 25,000-word project document, 19 web pages and 139 pull requests (saved batches of work), in 12 days. The status file, meant as a quick start, has 14,600 words | Claude |
| **The same years used again and again** | 2023 to 2025 served as the check for many related teams and coin ideas. 2026 is used for both bots and all four teams | Both |
| **The bar moved** | Raised for test 2, then fixed, then split into three grades after nearly every idea had failed. Several near misses got an extra check | Both, always logged |
| **Rules overridden** | At least seven logged exceptions, most of them for more tests of the trend idea | Owner decided, Claude ran them |
| **Flattering numbers up front** | Tables show 60% or 94% growth a year. Those use much bigger bets than the bot's 0.25%, often sized with hindsight | Claude |
| **Mistakes** | The luck count of three rounds was wrong and had to be redone. One month-end test used an unfair comparison. 2026 was opened once by accident. All were disclosed | Claude |
| **Nobody noticed the bot was off** | It was found by reading the log for this review, days later | Claude |
| **Building ahead of proof** | ETH bot, team bot and exchange plan were all started before the first bot made a trade | Both |

### The missing piece
**The project never says what winning means.** I found no amount of money, no date and no alternative to beat in its documents. Without that, every result leads to one more test.

## 8. What I suggest

### Next two weeks
1. **Set the PC never to sleep,** or move the bot to a small rented server (VPS). Claude adds a daily "is it alive?" check that speaks up only when something is wrong.
2. **Install the ETH bot** on its own practice account, as already planned.
3. **Write one paragraph on the goal:** starting amount, largest fall accepted, and what the money would do otherwise, such as sit in an index fund.
4. **Decide on the stricter gate** in section 5.

### Next six months
5. **No new search on old prices.** Reopen only for a new kind of data, or a named payer who can't easily stop paying.
6. **Don't build the team bot or the exchange bot yet.** They rest on the same trend edge.
7. **Let the paper race run by itself,** and name one main runner now. With eight runners, a lucky winner is likely. I'd name team C. Its pass on 2026 is weak evidence, but naming one beforehand is what counts.
8. **Shrink the paperwork.** Status on one screen, the project map as the only page, everything else archived.
9. **One message a week,** five lines at most: is the bot on, trades so far, total R, anything broken, any decision.

### When to stop
Agree on this now, while nobody is losing:
- Either bot reaches its red line (worse than -10R, or a worst drop beyond 14.4R, for Bitcoin): stop it.
- After a year and at least 60 trades, if the result is below what an index fund made for the same fall: stop spending time on it.
- The broker ends the fee-free status for overnight trades: recalculate first. Exness says it can cancel it for accounts that regularly hold large positions overnight.

### If it grew 10 to 100 times
Late fills hurt first: many traders have stops near the same Bitcoin highs and lows, and both bots often exit on the same day. Then the home PC, then the broker itself, whose own limits won't protect the account (its stop-out level is 0%).

## 9. Questions for an outside reviewer

Please be critical. We'd rather hear it now.

1. Is this most likely a real edge, or paid exposure to Bitcoin with a trailing stop? The rules beat random directions and simply owning the coins over the full stretch, but always buying at the same moments came close or did better (sections 4 and 6). What further test on existing data would separate the two?
2. Is the gate in section 5 sensible? How would you design one for a strategy with 50 trades a year, where 10 of 427 trades made most of the profit?
3. Should the short side be dropped? It made nothing on 2021 to 2025, but it was part of the frozen rule, and removing it now is hindsight.
4. How should 62 rounds of testing lower our trust in the four teams?
5. Is stopping the search right? If not, which one kind of data or market would you try, and who would be paying us?
6. For a small private account, does the expected 2% to 5% a year justify this at all, against an index fund with a small Bitcoin holding?
7. What have we not thought of?

**If you are an AI reading this:** say what you would need to see to change your mind, separate what the numbers show from what you assume, and name the weakest claim in this report.

## 10. Sources

You can't open these files, because the code store is private. They are named so the owner can check any number.

| Topic | File |
|---|---|
| Status, grades, counts | `STATUS.md` |
| Rules, limits, decisions | project document (copy: `docs/sync/project-doc-copy.md`) |
| Bitcoin bot, backtest and 2026 | `results/2026-12-15_Niche_v1.md`, `results/holdout_log.json` |
| Year-by-year and shuffle tests | `results/2026-12-20_BTC_TrendH4_step7.md` |
| Code against backtest | `results/2026-12-15_BTC_TrendH4_mql5_check.md` |
| Bot against always buying | `results/2026-12-23_Three_Grades_regrade.md` |
| 2013 to March 2018 | `results/2026-12-25_BTC_Chooser_v1.md` |
| Other markets and coins | `results/2026-12-25_Transfer_v1.md`, `results/2026-12-23_Trend_Repairs_v3.md` |
| Growth by risk level | `results/2026-12-24_BTC_risk_profiles.md`, `results/2026-12-24_BTC_risk_limits_sweep.md` |
| Demo gate, largest trades, buys and shorts | `results/2026-12-26_Review_demo_gate.json` (new, made for this review) |
| Paper-test odds | `results/2026-12-25_Shadow_Race_odds.md`, `docs/paper-race.md` |
| Teams | `results/2026-12-25_Search_Round3.md`, `..._Round4.md`, `..._Round12.md`, `..._Round13.md`, `results/2026-12-26_Four_teams_2026.md`, `results/2026-12-26_Team_ranking.md`, `results/2026-12-26_TeamC_bot_checks.md` |
| Search rounds and scores | `results/*_Search_Round1.md` to `..._Round62.md`, `docs/search-scorecard.md` |
| Bot running time | the bot's own log on the owner's PC, read 26 December 2026 |
| Retests and luck questions | `results/plans/2026-12-26_Retest_potential_plan.md`, `results/2026-12-26_Retest_potential.md`, `results/2026-12-26_Retest_questions.json` |

Outside sources: [McLean and Pontiff, 2016](https://ivey.uwo.ca/media/3775549/pontiff.pdf) · [Exness on overnight fees](https://www.exness.com/blog/product/swaps-overnight-fees/)
