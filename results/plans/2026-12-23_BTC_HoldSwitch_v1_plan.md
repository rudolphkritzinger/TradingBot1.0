# Hold Bitcoin in uptrends, switch in downtrends (plan, written before any run)

Written 2026-12-23. Rudolph's idea (15:31 UTC): hold Bitcoin while it is in an uptrend, and switch to a trading bot in a downtrend to prevent losses.
Sent to Rudolph at 15:35 UTC. The coordinator chat then chose to run it as written and told Rudolph so; Rudolph had not replied to the plan itself.

**In plain words:** when it's sunny, leave the washing outside (hold Bitcoin). When clouds come, bring it in, and either wait (cash) or do another job (the bot).
The test asks two things: do we see the clouds in time, and is the other job worth doing?
**What would prove it wrong:** the switch comes so late, or flips so often, that it does no better for its risk than the demo bot alone.

The demo bot, its account and all bot code stay unchanged.

## 18 versions
| Choice | Options |
|---|---|
| **When is it an uptrend?** Checked once a day after the 00:00 UTC close | Price above its 100-day average / price above its 200-day average / 50-day average above the 200-day average |
| **What happens in a downtrend?** | Cash / the demo bot, buys and sells / the demo bot, sells only |
| **How much to hold?** | Fixed 20% of the account / 20% on average, but less when Bitcoin is wild and more when it is quiet (never above 30%) |

3 x 3 x 2 = 18.

Shared rules
- Switch at the first price after the daily check. Anything open from the other side is closed at the switch.
- The hold has a **hard stop 20% below its entry**. After a stop it waits for the next new uptrend signal.
- The bot uses its frozen demo rules (`n20_k4_sma200`) at 0.25% risk per trade.
- "Wild" = 30-day volatility against its own middle value of the previous 365 days.
- Exness prices, March 2018 to December 2025. Binance daily closes from August 2017 are used only to warm up the averages.

Details filled in before the run (they change no choice above)
- The hold is set back to its target size on the first day of each month, and so is the "always hold 20%" yardstick. Otherwise a long rise would turn 20% into over half the account.
- Accounts are valued every 4 hours, open trades included, for every line in the comparison. The worst drop is measured on those values.
- The clock starts on 22 March 2018, when both the averages and the bot have enough history.
- The sliding calendar in line 4 moves by at least 30 days and wraps around.
- These versions are judged as whole accounts, not trades, so they are **counted apart** from the 412 tries, like the stock picker's 3.

**Why 20% and not everything?** Bitcoin fell 77% at its worst in these years (BTCUSDm price file). A full-size hold can't live under the 12% kill switch.
The same results are also shown five times bigger (hold 100%, bot 1.25%), only to compare with "just buy Bitcoin".

## Costs
- **Main case: no overnight fee**, because Rudolph's account is swap-free (told 2026-12-23).
- **Second case: the recorded fee** (buys pay 0.023% a night, triple on Fridays, about 8% a year). Exness says it can withdraw swap-free status from accounts
  that don't trade mostly during trading hours ([Exness](https://www.exness.com/blog/product/swaps-overnight-fees/)), and a hold of weeks may count against it.
- Both cases: recorded spread (0.10% before 2021) and 0.01% slippage per side.
- The demo bot is recalculated with the same costs, so the comparison is fair.

## Pass bar
The project's fixed bar needs 150 trades. A hold makes only a few dozen, so it can't be judged that way. This bar replaces it for this test only.
"Return for risk" = average growth per year divided by the worst drop. All must hold for the ONE version picked, in the main case.

1. **Better than just holding:** worst drop at most half of holding the same 20% all the time, and return for risk at least 1.5 times as good.
2. **Better than what we have:** return for risk at least 10% above the demo bot alone. If not, the bot alone is the better use of the account.
3. **The downtrend bot earns its place:** return for risk above the same version with cash. If cash is as good, the answer is "sell and wait".
   If the picked version is itself a cash version, this line counts as missed for the bot, and the finding is reported that way.
4. **Not luck:** better return for risk than 95% of 500 runs with the same uptrend calendar slid to a random date.
5. **Years it wasn't picked on:** pick on 3 years, trade the next, 2021 to 2025. At least 3 of 5 years profitable, and return for risk above holding.
6. **Another coin:** unchanged on ETH 2018 to 2025, return for risk above holding ETH and above zero.

**How the one version is picked:** the highest middle value of return for risk among itself and its neighbours (one choice different).
**With the overnight fee:** if it passes the main case but misses line 1 or 2 with the fee, the verdict is "pass only while swap-free".

**2026:** not used unless all six pass. Then once, on the picked version, logged in `holdout_log.json`. It is weak evidence: we already know Bitcoin fell in 2026,
and the bot has used that year. After that, only new demo trades count.

## Also reported
$100 at full size against buy and hold; how often it switches; false switches; what the bot earned in downtrends only; how often the daily loss cap would fire.

## Known problem with the project rules
The daily loss cap is 1% of the account. A 20% hold loses that much whenever Bitcoin falls 5% in a day, which happened 152 times from March 2018 to December 2025
(BTCUSDm price file, daily closes), about 20 times a year. The test runs **without** the daily cap on the hold and says so. A pass would still need Rudolph to decide: a smaller hold, or
a separate account with its own limits.

## After this
- **Pass:** only a candidate. A demo needs its own account, new bot code and Rudolph's OK.
- **Fail:** no second round of averages or sizes on these prices.

## Traps
- **Few big decisions.** A few dozen holds, a handful of them decisive. Eight years hold only two or three big Bitcoin cycles.
- **Same Bitcoin prices** as many earlier tries (412 across the whole project), and the 200-day average is famous because it worked on Bitcoin's past.
- **The demo bot already does part of this.** 125.3R of its 149.3R came from buys
  ([v1b file](../runs/2026-12-15_BTC_TRENDH4_v1b.json)), so in uptrends the two overlap.
- **An average reacts late.** On 12 March 2020 Bitcoin lost about 39% in one day (BTCUSDm price file). Neither the switch nor a stop fully protects against that.
- Before 2021 the spread is assumed, not recorded.
- At 10 to 100 times the size, selling the whole hold at one moment would slip first.
