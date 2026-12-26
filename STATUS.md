# STATUS

**Read this first in every chat.** It says where each strategy stands, what is open, and who has to act.
Update it at the end of every chat, then **update the [project map](https://claude.ai/artifact/AsSBgVf5vT5aJky3Agf33d)**
([how](docs/project-map/README.md)) and **run the [sync check](docs/sync/README.md)**. The [project doc](https://claude.ai/artifact/Ne2oDvAjyoK23rnCTkcdeB) holds the
rules, specs and logs; if the two disagree, the doc wins and this file gets fixed.

Last updated: **2026-12-25**.

**In plain words:** the Bitcoin trend bot is now running on the practice (demo) account, after every safety
brake was tested once. It needs about a month to prove the machinery works and about 30 trades to prove the
results look like the backtest. Meanwhile ETH joins the demo on its own account, bolder risk profiles get drafted,
and two older ideas get one round of refining.

Source rule: every number here links to the file it came from.

---

## 1. Where each strategy is (one track per strategy)

| Strategy | Step now | State | Blocking it |
|---|---|---|---|
| **BTC H4 trend breakout** (on demo, grade Potential) | **9 Demo forward test** | Running on demo 492047911 since 22 Dec 2026, 16:07 SA time; all brake drills passed ([demo_start.md](results/2026-12-22_BTC_TrendH4_demo_start.md)) | Time: Part A about 4 weeks, Part B 30 trades |
| **ETH H4 trend bot** (the Bitcoin bot's rules, own demo account) | **8 Build** | Code merged 2026-12-24 ([PR 43](https://github.com/rudolphkritzinger/tradingbot1.0/pull/43)), not compiled yet. The rules match 406 of 406 backtest trades. It has its own demo pass bar ([demo preparation](results/2026-12-24_ETH_TrendH4_demo_prep.md)) | Second demo account and MT5, compile, self-test, brake drills ([guide](docs/eth-trend-bot.md)) |
| Trend breakout, improved version (other coins first) | Stopped at 4 Research | Grade: **Drop**. **Failed** its one 2026 check on 2026-12-23: the picked ETH version scored PF 0.99, -1.2R over 133 trades on seven coins, needed PF 1.1 ([2026 check](results/2026-12-23_ETH_TrendH4_v2_2026_check.md)). Before that: eight coins failed ([stage 1](results/2026-12-23_Coins_TrendH4_stage1.md)), the ETH pick was a near miss at PF 2.86 on 2018-2025 ([ETH v2](results/2026-12-23_ETH_TrendH4_v2.md)), and the same 40 versions on Bitcoin failed ([BTC v2](results/2026-12-23_BTC_TrendH4_v2.md)). A last round of 15 repairs also failed; the demo bot's own rules, on Bitcoin and ETH together, held up best (PF 1.69, every year profitable) ([repairs](results/2026-12-23_Trend_Repairs_v3.md)). Tuning ends | Nothing. ETH joins the demo test on its own demo account (decided 24 Dec) |
| US500 intraday and multi-day ideas | Stopped at 4 Research | None passed the strict bar. Grade **Potential**: opening range breakout. **Drop**: the rest ([grades](results/2026-12-23_Three_Grades_regrade.md)). The gap fade held 5 days had its one refining round on 2026-12-23 and **failed** on unseen years, 2016 to 2023: PF 1.11 (needed 1.2), and buying on random days did better ([result](results/2026-12-23_US500_GapFade_v2.md)). The noise band had its round on 2026-12-24 and **failed** on the same years: PF 0.99. Its original rules did better there (PF 1.25) but missed the bar by one year ([result](results/2026-12-24_US500_NoiseBand_v2.md)) | Nothing |
| Qullamaggie-style stock picker (US stocks, not Exness) | Stopped at 4 Research | Grade: **Drop**. Test 1 **failed** 2026-12-23: the strongest stocks lost 90% and beat 0% of random portfolios ([result](results/2026-12-23_StockPicker_Test1.md)). Version A had to pass for the idea to continue | Nothing |
| Adaptive idea: a defender next to the BTC trend bot, or holding Bitcoin in uptrends | Stopped at 4 Research | Grades: holding in uptrends **Potential**, defender **Drop**. **Holding in uptrends failed** 2026-12-23, 5 of 6 checks: it beat buy and hold, but gave less for its risk than the demo bot alone (1.19 against 1.55) ([result](results/2026-12-23_BTC_HoldSwitch_v1.md)). **The defender failed** 2026-12-23: 0 of 24 versions passed, and the best one next to the trend bot gave less for its risk than the bot alone ([result](results/2026-12-23_BTC_Defender_v1.md)). The condition map stays useful: the bot earns most in quiet markets, almost nothing in wild ones ([map](results/2026-12-23_BTC_Condition_Map.md)) | Nothing |
| Bot, hold or cash: a weekly chooser | Stopped at 4 Research | Grade: **Drop**. Run 2026-12-25: 0 of 14 versions passed all six lines. The one near miss, a learner that decides weekly, took one exam on 2013 to March 2018 with Rudolph's yes and **missed**: 42.0% a year at a 20% worst drop against 99.5% for the bot alone. A chooser with perfect hindsight would turn $100 into about $1.8 million ([result](results/2026-12-25_BTC_Chooser_v1.md)) | Nothing |
| VPIN Bitcoin breakout (one-sided trading as a filter) | Stopped at 4 Research | **Parked by Rudolph** 2026-12-23, nothing backtested. The data works and moves are 30 to 70 times the cost, but VPIN adds almost nothing to recent price wildness and volume ([report](results/2026-12-23_BTC_VPIN_feasibility.md)). A frozen four-version test stays on file ([plan](results/plans/2026-12-23_BTC_VPIN_Breakout_v1_plan.md)). | Nothing |
| Gold ideas (trend, Asia hours, London breakout, into the weekend, Western hours) | 4 Research | Round run 2026-12-24. **Potential**: buying gold into the weekend, score 67 of 100. **Drop**: gold trend, Asia hours and London breakout, each refined once and then failed on unseen 2006-2016; selling in Western hours lost ([result](results/2026-12-24_Gold_round1.md)) | Nothing. On the shelf (Rudolph, 24 Dec); gold's 2026 prices stay locked |
| Other niche ideas (index dip-buy, turn of month, ...) | Stopped at 4 Research | None passed the strict bar. Grade **Potential**: index dips, quiet-day breakout. **Drop**: turn of the month, Bitcoin evening hours, Bitcoin weekend gap ([grades](results/2026-12-23_Three_Grades_regrade.md)). Bitcoin on Mondays had its one refining round on 2026-12-24 and **failed** on 16 other coins: PF 1.08 (needed 1.2), and other nights did nearly as well ([result](results/2026-12-24_BTC_Mondays_v2.md)) | Nothing |
| Pattern ideas (month end, Tokyo payday dollars, oil by weekday) | 4 Research | First round run 2026-12-24, scored 0 to 100. **Potential**: US bonds in the last 3 days of the month (97), month-end laggard (60). **Drop**: oil on Thursdays, oil big days, oil weekday profile (all 0) ([result](results/2026-12-24_Pattern_round1.md)). Tokyo payday dollars (94) had its one refining round the same day and **failed** on Exness prices: PF 1.19 (needed 1.2), 2 of 4 years profitable (needed 3) ([result](results/2026-12-24_TokyoFix_v2.md)) | Nothing. Next in line: US bonds at month end |
| Post-earnings drift | 2 Idea | Parked: needs daily data for 20 to 30 Exness stocks | Nothing |
| Stock trend (small and mid-size US stocks at new highs, not Exness) | Stopped at 4 Research | Grade: **Drop**. **Failed** 2026-12-23, 0 of 3 versions: the best made 87.6% in 2017-2025, less than a small-company fund (104.7%) and less than random stocks with the same stops ([result](results/2026-12-23_StockTrend_v1.md)) | Nothing |
| 3x Nasdaq above its 200-day average (US fund, not Exness) | Stopped at 4 Research | Grade: **Potential** for the same rule without leverage (12.6% a year, worst drop 39.8%). The 3x version **failed** 2026-12-23, 5 of 8 checks: 19.9% a year against 14.7% for the plain Nasdaq, but a worst drop of 88.1%. None of 24 versions beat the same rule without leverage on return for risk ([result](results/2026-12-23_Nasdaq3x_Trend_v1.md)) | Nothing |
| Bitcoin bot's rules on other markets (204 markets in 21 groups) | Stopped at 4 Research | Grade: **Drop**. **Failed** 2026-12-25: no group passed on 2023-2025, and markets that were improving up to 2022 did no better afterwards than the rest. Closest: consumer stocks, buy only, PF 1.23, but it beats only 70% of random ([result](results/2026-12-25_Transfer_v1.md)) | Nothing |
| Search round 1: seven bounce and time-of-day ideas (indices, currencies, raw materials, coins, stocks) | Stopped at 4 Research | Run 2026-12-25 on prices up to 2022: 0 of 26 versions were good enough to lock, so 2023 to 2025 was not opened. Grade **Potential**, but not worth a round: buying an index that closes near its low (PF 1.07, all of it before 2014). **Drop**: the other six ([result](results/2026-12-25_Search_Round1.md)) | Nothing |
| Search round 2: four ideas about late or forced reactions (indices, coins, currencies) | Stopped at 4 Research | Run 2026-12-25: 1 of 4 ideas was locked, coins that follow Bitcoin late, and it **missed** its one check on 2023 to 2025: PF 1.02 (needed 1.2), 1 of 3 years profitable. Grade **Potential**, but not worth a round: that one, and buying indices after fear jumps. **Drop**: betting against the crowded side in coins ([result](results/2026-12-25_Search_Round2.md)), and commodity currencies that lag behind raw materials, which had its one refining round the same day: 0 of 12 versions qualified ([result](results/2026-12-25_Raw_Materials_v2.md)) | Nothing |
| **Team of five** (Bitcoin bot, Nasdaq trend, bonds at month end, gold into the weekend, funding fees) | 4 Research | Search round 3, run 2026-12-25. Grade **Potential**. At the same 20% worst drop it grew 44.6% a year on July 2018 to 2022 (bot 32.5%) and 94.5% in its one check on 2023 to 2025 (bot 42.1%, holding Bitcoin 42.2%). With the size fixed beforehand: 61.6%. Those years were not fresh for four of the five members ([result](results/2026-12-25_Search_Round3.md)) | **Flagged for 2026** (Rudolph, 25 Dec): not yet, only if no better team turns up ([plan](results/plans/2026-12-25_Team_2026_check_plan.md)) |
| **Three more teams** (search round 4) | 4 Research | Run 2026-12-25: 957 teams, 7 locked, 3 passed the check on 2023 to 2025. Grade **Potential**. Best: Bitcoin bot + ETH bot + Nasdaq trend + Bitcoin and ETH fees + coins in uptrends, 60.0% a year with the size fixed beforehand (first team 61.6%, bot 37.9%). All four teams need the Bitcoin bot, so they are close to one bet ([result](results/2026-12-25_Search_Round4.md)) | Rudolph wants 5 to 10 teams |
| **Bitcoin trades within one day** (search round 44) | 4 Research | Run 2026-12-26. Grade: **Drop**. Long or short Bitcoin going by the first hours, the US opening, a large hour or a left range, always out by midnight. Before costs the best earned 0.1 to 0.2% a trade on 2013 to 2022, about what a trade costs. Best team 0.02 and 0.62 for its risk (0.70 needed on both stretches). Nothing locked, 2023 to 2025 unopened ([result](results/2026-12-26_Search_Round44.md)) | Nothing |
| **Lending dollars to coin traders** (search round 43) | 4 Research | Run 2026-12-26. Grade: **Drop**. Lend dollars on the Bitfinex exchange and collect the interest. After a 5% yearly charge for the danger of the exchange it earned 5.2 to 6.3% a year above treasury bills on August 2016 to 2019, but -0.1 to 2.2% on 2020 to 2022 (3% needed), and the 36% loss of the 2016 hack wiped out the first stretch. Nothing locked, 2023 to 2025 unopened ([result](results/2026-12-26_Search_Round43.md)) | Nothing |
| **Bitcoin by money and mood in the wider world** (search round 42) | 4 Research | Run 2026-12-26. Grade: **Drop**. Own Bitcoin while the dollar is weak and people are calm. One team passed on both 2013 to March 2018 and April 2018 to 2022, then missed its one check on 2023 to 2025: 33.2% a year at a 20% drop, against 42.1% for holding ([result](results/2026-12-26_Search_Round42.md)) | Nothing |
| **Good companies abroad against their markets** (search round 41) | 4 Research | Run 2026-12-26. Grade: **Drop**. Own cheap, strong, sound or careful big companies and bet against their region's market, November 1991 to 2012. The best main setting scored 0.19 for its risk (0.70 to 1.0 needed), and 0.39 without any costs. Nothing locked, 2013 to August 2025 unopened ([result](results/2026-12-26_Search_Round41.md)) | Nothing |
| **Shares, unless the economy turns down too** (search round 40) | 4 Research | Run 2026-12-26. Grade: **Drop**. Hold US shares, go to cash only when price and news about jobs, building or lending are both bad, 1968 to 2004. All 12 versions paid better for the risk than holding (0.35), but the best had 0.49 and 0.70 was needed. Nothing locked, 2005 to August 2025 unopened ([result](results/2026-12-26_Search_Round40.md)) | Nothing |
| **Seasons in 48 futures markets** (search round 39) | 4 Research | Run 2026-12-26. Grade: **Drop**. Own what usually rises in the same weeks of earlier years, and the winter rule. One team of two met the whole bar on 1990 to 2014 (1.04 for its risk) and missed its one check on 2015 to March 2024 (0.24, 0.70 needed) ([result](results/2026-12-26_Search_Round39.md)) | Nothing |
| **US companies that are suddenly busy, same day** (search round 38) | 4 Research | Run 2026-12-26. Grade: **Drop**. Joined or faded the first move of unusually busy US companies, out the same day, February 2016 to 2020. The best version earned 0.067% a trade before costs, and a trade costs about 0.2%. All 12 versions lost every year. Nothing locked, 2021 to 2025 not downloaded ([result](results/2026-12-26_Search_Round38.md)) | Nothing |
| **Funds with built-in leverage that bleed** (search round 37) | 4 Research | Run 2026-12-26. Grade: **Drop**. Bet against both sides of 2x and 3x fund pairs, July 2009 to 2016. They do lose value, but after a 5% borrowing fee the best scored 0.62 for its risk (1.0 needed) and lost at double costs. Nothing locked, 2017 to 2025 unopened ([result](results/2026-12-26_Search_Round37.md)) | Nothing |
| **Be the shop on a prediction market** (search round 36) | 4 Research | Run 2026-12-26. Grade: **Drop**. Wait with standing orders on Kalshi instead of buying in a hurry, July 2021 to 2023. Orders got filled mostly when they were wrong: -3.86 or worse for the risk at the main settings, and even the kindest count of fills lost. Nothing locked, 2024 and 2025 unopened ([result](results/2026-12-26_Search_Round36.md)) | Nothing |
| **Mispriced odds on a prediction market** (search round 35) | 4 Research | Run 2026-12-26. Grade: **Drop**. Bet against long shots and three other habits on Kalshi, a US exchange for yes/no contracts, July 2021 to 2023. The odds were fair, so every version lost after costs (-0.99 or worse for its risk at the main settings). Nothing locked, 2024 and 2025 unopened ([result](results/2026-12-26_Search_Round35.md)) | Nothing |
| **One team of the near misses** (search round 34) | 4 Research | Run 2026-12-26. Grade: **Drop**. Combine three small edges that were each too weak: rebalancing funds, blank-cheque companies and preferred shares, 2012 to 2020. Scored 0.84 for its risk (1.0 needed), mostly from the second half of 2020. Not locked, 2021 to 2025 unopened ([result](results/2026-12-26_Search_Round34.md)) | Nothing |
| **Preferred shares that fall behind their twins** (search round 33) | 4 Research | Run 2026-12-26. Grade: **Drop**. Buy US preferred shares and small bonds that fell behind papers like them, 2017 to 2020 and 2012 to 2016. The rebound earned in both, but 0.56 for its risk in the search years, and 0.42 after one refining round (1.0 needed). Nothing locked, 2021 to 2025 unopened ([result](results/2026-12-26_Search_Round33.md)) | Nothing |
| **Blank-cheque companies below their cash** (search round 32) | 4 Research | Run 2026-12-26. Grade: **Drop**. Buy blank-cheque companies (SPACs) for less than the cash they hold, July 2017 to 2020. Best 1.49 for its risk, but owning all of them scored 1.55, and nearly all profit came from the second half of 2020. Nothing locked, 2021 to 2025 unopened ([result](results/2026-12-26_Search_Round32.md)) | Nothing |
| **Closed-end funds that sell too cheaply** (search round 31) | 4 Research | Run 2026-12-26. Grade: **Drop**. Buy small US closed-end funds that people sell too cheaply, July 2006 to 2016. Only December's losers earned: 0.64 for its risk, and 0.67 after one refining round (0.70 needed). Then, with Rudolph's yes, one check of owning all of them every January: 0.50 on 2017 to 2025, missed ([round 31](results/2026-12-26_Search_Round31.md), [January check](results/2026-12-26_January_funds.md)) | Nothing |
| **Trading around forced rebalancing** (search round 30) | 4 Research | Run 2026-12-26. Grade: **Drop**. Trade around pension funds that must sell what rose, shares or bonds, mostly at month end, 1997 to 2014. Best team 0.69 for its risk, and 0.76 after one refining round (1.0 needed). One day late, only 0.35 of it was left (0.50 needed). Nothing locked, 2015 to March 2024 unopened ([result](results/2026-12-26_Search_Round30.md)) | Nothing |
| **What Bitcoin owners do** (search round 29) | 4 Research | Run 2026-12-25. Grade: **Drop**. Own Bitcoin or cash, going by the public records of its network: users, miners, big wallets, old coins. Two teams beat holding on 2013 to March 2018 and on April 2018 to 2022. On their check, 2023 to 2025, they grew 25.7% and 26.5% a year at a 20% worst drop, and holding 42.0% ([result](results/2026-12-25_Search_Round29.md)) | Nothing |
| **Get paid for waiting** (search round 28) | 4 Research | Run 2026-12-25. Grade: **Drop**. Own what pays for waiting in bonds, shares, currencies, metals, energy and farm goods. The best team had a gain for the risk of 1.23 in 1990 to 2009, and 0.35 on its check, 2010 to March 2024 (0.70 needed) ([result](results/2026-12-25_Search_Round28.md)) | Nothing |
| **Raw materials that are linked in real life** (search round 27) | 4 Research | Run 2026-12-25. Grade: **Drop**. Bet on the gap between linked goods, such as beans and soy oil, 1990 to 2009. The best main setting, time of year, had a gain for the risk of 0.21 after costs and 0.64 without (1.0 needed). Betting that a gap closes lost even without costs. 2010 to March 2024 stays unopened for these ideas ([result](results/2026-12-25_Search_Round27.md)) | Nothing |
| **The same raw material for two delivery months** (search round 26) | 4 Research | Run 2026-12-25. Grade: **Drop**. Own one delivery month and sell another, 1990 to 2009. All 15 versions lost after costs. The best, owning the later month, had a gain for the risk of -0.41, and 0.72 without costs (1.0 needed). 2010 to March 2024 stays unopened for these ideas ([result](results/2026-12-25_Search_Round26.md)) | Nothing |
| **What producers and big funds hold** (search round 25) | 4 Research | Run 2026-12-25. Grade: **Drop**. Follow the weekly US reports on who owns and who has sold each future, 1990 to 2009. The best, taking over the producers' risk, had a gain for the risk of 0.46 (1.0 needed). 2010 to March 2024 stays unopened for these ideas ([result](results/2026-12-25_Search_Round25.md)) | Nothing |
| **US bond auctions** (search round 24) | 4 Research | Run 2026-12-25. Grade: **Drop**. Own US bonds for a week after each government auction. Gain for the risk 1.12 in 1990 to 2009, locked, then 0.22 on its check, 2010 to March 2024 (0.70 needed). What is left sits around month end, which the first team already uses ([result](results/2026-12-25_Search_Round24.md)) | Nothing |
| **Following hurried buyers and large trades** (search round 23) | 4 Research | Run 2026-12-25. Grade: **Drop**. Own coins with unusually hurried buying or large trades, sell the opposite ones, July 2020 to 2022 and 2018 to March 2020. The best main setting had a gain for the risk of 0.14 (1.0 needed). 2023 to 2025 stays unopened for these ideas ([result](results/2026-12-25_Search_Round23.md)) | Nothing |
| **Two prices for the same thing** (search round 22) | 4 Research | Run 2026-12-25. Grade: **Drop**. Digital dollars, wrapped coins, twin shares, and the same coin on two futures markets. The last one was refined once and locked with a gain for the risk of 2.58 up to 2022, then missed its check on 2023 to 2025 with -1.16, because the fees dried up ([result](results/2026-12-25_Search_Round22.md)) | Nothing |
| **Bonds and share indices against each other** (search round 21) | 4 Research | Run 2026-12-25. Grade: **Drop**. Own the best-looking bonds or share indices of different countries and sell the worst, 1990 to 2009. The best, strong against weak bonds, had a gain for the risk of 0.29 (1.0 needed). 2010 to March 2024 stays unopened for these ideas ([result](results/2026-12-25_Search_Round21.md)) | Nothing |
| **Special moments of companies** (search round 20) | 4 Research | Run 2026-12-25. Grade: **Drop**. Takeovers, share splits and new listings in US companies, July 2016 to 2020. The best, owning companies being taken over, grew 3.7% a year with a gain for the risk of 0.48 (1.0 needed). 2021 to 2025 stays unopened for these ideas ([result](results/2026-12-25_Search_Round20.md)) | Nothing |
| **Selling coins for a later date** (search round 19) | 4 Research | Run 2026-12-25. Grade: **Drop**. Own Bitcoin or ETH and sell the future that ends on a fixed date, 2020 to 2025. The best grew 4.5% a year above cash, about 2.5% since 2022, with a gain for the risk of 0.63 (1.0 needed). September 2017 to 2019 stays unopened ([result](results/2026-12-25_Search_Round19.md)) | Nothing |
| **Following company news** (search round 18) | 4 Research | Run 2026-12-25. Grade: **Drop**. Bosses buying their own shares, and results days, in hundreds of US companies, July 2016 to 2020. All 18 versions lost after costs. 2021 to 2025 stays unopened for company news ([result](results/2026-12-25_Search_Round18.md)) | Nothing |
| **Buying tickets on big moves** (search round 17) | 4 Research | Run 2026-12-25. Grade: **Drop**. Options on Bitcoin and ETH, September 2017 to 2021. The best, on a big rise, grew 21.7% a year at a 20% worst drop, but beat holding in only 54.8% of reshuffled histories (80% needed). 2022 to 2025 stays unopened ([result](results/2026-12-25_Search_Round17.md)) | Nothing |
| **Selling Bitcoin insurance** (search round 16) | 4 Research | Run 2026-12-25. Grade: **Drop**. Real option prices from Deribit, September 2017 to 2021. Five of six players lost money, the best earned 0.45 for the risk taken and 1.0 was needed. 2022 to 2025 stays unopened ([result](results/2026-12-25_Search_Round16.md)) | Nothing |
| **Trends in hundreds of coins** (search round 15) | 4 Research | Run 2026-12-25. Grade: **Drop**. One team was good enough as a partner on April 2020 to 2022, then earned nothing in its check on 2023 to 2025: -0.04 for the risk taken, 0.70 needed ([result](results/2026-12-25_Search_Round15.md)) | Nothing |
| **Materials and currencies against each other** (search round 14) | 4 Research | Run 2026-12-25. Grade: **Drop**. Seven players on 25 raw materials and 12 currencies, 1990 to 2009. Costs ate the gains. High against low interest currencies got through and missed its check on 2010 to March 2024: 1.3% a year against 6.6% for holding the S&P 500 ([result](results/2026-12-25_Search_Round14.md)) | Nothing |
| **Teams with the helper** (search round 13) | 4 Research | Run 2026-12-25. Grade: **Potential**. Eight teams written down in advance, on years already seen. **Two passed:** first team + helper and team B + helper, which grew 74.3% and 94.7% a year in 2023 to 2025 with the size fixed beforehand (the bot: 37.9%). A team without a coin bot made 57.8% with a 12.5% worst drop, but missed one line. Still four teams ([result](results/2026-12-25_Search_Round13.md)) | Claude: follow them on paper from 1 January 2027 |
| **New coins partner** (search round 12) | 4 Research | Run 2026-12-25. Grade: **Potential**. Bets against newly listed and high-fee coins, and owns Bitcoin, ETH and older coins. **Passed** its one check on 2023 to 2025 as a partner for the bot: 0.98 for the risk taken, and it moves with neither Bitcoin nor the bot (0.02). It grew only 10.2% a year at a 20% worst drop, and lost 20.9% and 19.4% in the last two quarters of 2025 ([result](results/2026-12-25_Search_Round12.md)) | Claude: follow it on paper from 1 January 2027 |
| **US stocks against each other** (search round 11) | Stopped at 4 Research | Run 2026-12-25. Grade: **Drop**. Eight players on 2017 to 2020: the best team grew 3.4% a year above cash at a 20% worst drop, against 18.2% for holding the Nasdaq fund, and paid 0.31 for its risk (a partner needed 1.0). 2021 to 2025 was not opened ([result](results/2026-12-25_Search_Round11.md)) | Nothing |
| **Strongest funds each month** (search round 10) | Stopped at 4 Research | Run 2026-12-25. Grade: **Drop**. 0 of 24 versions beat holding on 2006 to 2015: the best grew 1.8% a year above cash at a 20% worst drop, against 3.5% for holding the Nasdaq fund. 2016 to 2025 was not opened ([result](results/2026-12-25_Search_Round10.md)) | Nothing |
| **Sell stock market insurance** (loss always limited, search round 9) | Stopped at 4 Research | Run 2026-12-25. Grade: **Drop**. 0 of 41 teams beat holding on 2010 to 2019: the best grew 11.8% a year above cash at a 20% worst drop, against 14.4% for holding the Nasdaq fund. 2020 to 2025 was not opened ([result](results/2026-12-25_Search_Round9.md)) | Nothing |
| **Teams of strong company groups, without coins** (search round 8) | Stopped at 4 Research | Run 2026-12-25. Grade: **Drop**. One of 1,008 teams was locked on 1990 to 2012. It **missed** its one check on 2013 to August 2025: 5.4% a year above cash at a 20% worst drop, against 9.8% for the best of holding US stocks or the Nasdaq ([result](results/2026-12-25_Search_Round8.md)) | Nothing |
| **Teams that lean less on the Bitcoin bot** (search rounds 5 to 7) | Stopped at 4 Research | Run 2026-12-25. Grade: **Drop**. Without any coin bot: best 37.3% a year on old prices, not enough ([round 5](results/2026-12-25_Search_Round5.md)). With one coin bot as one voice of many: one near miss, which Rudolph let take its one check on 2023 to 2025. It **missed**: 20.1% a year against 42.1% for the bot at the same drop ([round 6](results/2026-12-25_Search_Round6.md)). With eight new players: five teams locked, all five missed ([round 7](results/2026-12-25_Search_Round7.md)) | Nothing |
| Trend following across many markets (18 to 28 markets, not only Exness) | Stopped at 4 Research | Grade: **Potential**, but not worth a round. **Failed** 2026-12-23: 0 of 6 versions passed. The best made 2.3% a year at a 12% worst drop (needed 4%). It paid well from 2000 to 2011 (Sharpe 0.80) and almost nothing from 2012 to 2023 (0.14) ([result](results/2026-12-23_MultiMarketTrend_v1.md)) | Nothing |

Roadmap steps: 1 ground rules · 2 idea · 3 data · 4 research · 5 strategy spec · 6 backtest · 7 stress test ·
8 build · 9 demo forward test · 10 small live test. Each step's "done when" list is in the project doc.

### On demo: BTC trend breakout, 4-hour bars (setting `n20_k4_sma200`, frozen)

Buy (or sell) when Bitcoin breaks its 20-bar high (or low) in the direction of the 200-bar average, first stop
2 x ATR, trailing stop 4 x ATR. Rules: [docs/btc-trend-bot.md](https://github.com/rudolphkritzinger/tradingbot1.0/blob/main/docs/btc-trend-bot.md).

| Check | Result | Source |
|---|---|---|
| Build period Feb 2018 to Dec 2025, real swap | 427 trades, PF 1.61, +149.3R, worst drop 12.2R, only 2022 lost (-2.8R) | [Niche_v1.md, v1b update](results/2026-12-15_Niche_v1.md) |
| Strict fixed bar | Not passed (fails "every year profitable" because of 2022); 2026 check approved by Rudolph anyway | [Niche_v1.md](results/2026-12-15_Niche_v1.md), [holdout_log.json](results/holdout_log.json) |
| 2026 hold-out, used once | PASS: 62 trades, PF 1.21, +8.2R, worst drop 9.6R, 22.6% winners | [holdout_log.json](results/holdout_log.json) |
| Candidate grade, on years the settings were not picked on (2021-2025) | **Not reached, so Potential:** beats 77.5% of random directions (needs 95%) and made +69.8R against +72.6R for always buying. The other lines pass. The demo carries on | [grades](results/2026-12-23_Three_Grades_regrade.md) |
| Older prices, 2013 to March 2018, looked at beside the chooser exam | 251 trades, PF 2.72, +207.6R, worst drop 8.4R, all 5 full years profitable, no overnight fee. No pass bar was set, so the grade doesn't change. The edge shrinks over time | [Chooser exam, section 5](results/2026-12-25_BTC_Chooser_v1.md) |
| Double costs | PF 1.50 | [Niche_v1.md, v1b update](results/2026-12-15_Niche_v1.md) |
| Step 7 walk-forward (settings picked blind on 3 older years, 2021-2025 unseen) | PASS: 4 of 5 unseen years profitable, PF 1.42, +69.8R on 283 trades; the blind pick was the frozen setting every year | [step7.md](results/2026-12-20_BTC_TrendH4_step7.md) |
| Step 7 Monte Carlo (427 trades, 10,000 shuffles, 0.25% risk) | PASS: 95th-percentile worst drop 7.7% (shuffle), 8.7% (bootstrap), under the 12% kill switch; it fires in 0.05-0.5% of runs | [step7.md](results/2026-12-20_BTC_TrendH4_step7.md) |
| Monte Carlo, weaker edge like 2026 | Worst drop 95th pct 13.6-17.0%: the 12% kill switch fires in 13-24% of runs. Expect about 4 four-loss pauses a year | [step7.md](results/2026-12-20_BTC_TrendH4_step7.md) |
| MQL5 rules vs backtest | Same 427 of 427 trades with the backtest's entry-bar shortcut; 404 without it | [BTC_TrendH4_mql5_check.md](https://github.com/rudolphkritzinger/tradingbot1.0/blob/main/results/2026-12-15_BTC_TrendH4_mql5_check.md) |
| Trades per year to expect | About 50 to 60 | [btc-trend-bot.md](https://github.com/rudolphkritzinger/tradingbot1.0/blob/main/docs/btc-trend-bot.md) |
| Demo equity needed for the smallest lot at 0.25% risk | About $8,000 at today's volatility | [btc-trend-bot.md](https://github.com/rudolphkritzinger/tradingbot1.0/blob/main/docs/btc-trend-bot.md) |

---

## 1b. Every idea and its grade

The home of each idea's grade. The project map's **Ideas** bubble is built from this table, so a new idea is one new row here.
Grades: `Testing`, `Potential`, `Drop` or `Parked` (what they mean: section 4). The bot on demo is not in this table.

| Idea | Market | Grade | Step reached | In one line | Source |
|---|---|---|---|---|---|
| US bonds at month end | Bonds | Potential | 4 | Last 3 days of the month: profit factor 1.79 on 2016-2025, 9 of 10 years profitable. Needs a bond market, not confirmed at Exness. | [2026-12-24_Pattern_round1.md](results/2026-12-24_Pattern_round1.md) |
| Month-end laggard, stocks or bonds | Many markets | Potential | 4 | Profit factor 2.32 on 2016-2025, but only 81 trades. | [2026-12-24_Pattern_round1.md](results/2026-12-24_Pattern_round1.md) |
| Gold into the weekend | Gold | Potential | 4 | Buy Thursday evening, sell Friday evening: profit factor 1.24 on 2006-2016 and 1.32 on 2017-2025. Part of it is simply gold rising. | [2026-12-24_Gold_round1.md](results/2026-12-24_Gold_round1.md) |
| Nasdaq above its 200-day average | US indices | Potential | 4 | Without leverage it made 12.6% a year. It grows slower than just holding (14.7%), and its worst drop was 39.8%. | [2026-12-23_Three_Grades_regrade.md](results/2026-12-23_Three_Grades_regrade.md) |
| Buy index dips | US indices | Potential | 4 | Profit factor 1.19 over 473 trades. It lost in 2022 and 2025. | [2026-12-23_Three_Grades_regrade.md](results/2026-12-23_Three_Grades_regrade.md) |
| US500 opening range breakout | US indices | Potential | 4 | Profit factor 1.16. 2025 made almost nothing, and it only breaks even at double costs. | [2026-12-23_Three_Grades_regrade.md](results/2026-12-23_Three_Grades_regrade.md) |
| Hold Bitcoin in uptrends | Bitcoin and coins | Potential | 4 | It beat buy and hold, but gave less for its risk than the demo bot (1.19 against 1.55). | [2026-12-23_BTC_HoldSwitch_v1.md](results/2026-12-23_BTC_HoldSwitch_v1.md) |
| Trend following across many markets | Many markets | Potential | 4 | Profit factor 1.26, but it has paid almost nothing since 2012. | [2026-12-23_Three_Grades_regrade.md](results/2026-12-23_Three_Grades_regrade.md) |
| Breakout after a quiet day | Many markets | Potential | 4 | Profit factor 1.06. It loses money at double costs. | [2026-12-23_Three_Grades_regrade.md](results/2026-12-23_Three_Grades_regrade.md) |
| Buy an index that closes near its low | Stock indices | Potential | 4 | Profit factor 1.07 on 2005-2022, but it lost from 2014 on and only breaks even at double costs. Not worth a round. | [2026-12-25_Search_Round1.md](results/2026-12-25_Search_Round1.md) |
| Coins follow Bitcoin late | Bitcoin and coins | Potential | 4 | Missed its one check on 2023-2025: profit factor 1.02, and 1.2 was needed. Not worth a round. | [2026-12-25_Search_Round2.md](results/2026-12-25_Search_Round2.md) |
| Buy stock indices after fear jumps | Stock indices | Potential | 4 | Profit factor 1.12 on 2005-2022, but the later half loses. Not worth a round. | [2026-12-25_Search_Round2.md](results/2026-12-25_Search_Round2.md) |
| Team of five ideas, equal risk | Many markets | Potential | 4 | Beat the Bitcoin bot and holding at the same worst drop, on 2018-2022 and in its one check on 2023-2025. Four of the five members had seen those years. | [2026-12-25_Search_Round3.md](results/2026-12-25_Search_Round3.md) |
| Three more teams from round 4 | Many markets | Potential | 4 | 3 of 7 locked teams passed on 2023-2025. All of them lean on the Bitcoin and ETH bots and need funding fees. | [2026-12-25_Search_Round4.md](results/2026-12-25_Search_Round4.md) |
| Earn Bitcoin and ETH funding fees | Bitcoin and coins | Potential | 4 | 12% to 15% a year on 2020-2022 with tiny drops, but exchange risk is not in the test. Not possible on Exness. | [2026-12-25_Search_Round3.md](results/2026-12-25_Search_Round3.md) |
| Teams that lean less on the Bitcoin bot | Many markets | Drop | 4 | The best one missed its one check on 2023-2025: 20.1% a year against 42.1% for the bot at the same drop. | [2026-12-25_Search_Round6.md](results/2026-12-25_Search_Round6.md) |
| Bitcoin trades within one day | Bitcoin | Drop | 4 | Bitcoin does keep going the way it started the day, but only by about what a trade costs. | [2026-12-26_Search_Round44.md](results/2026-12-26_Search_Round44.md) |
| Lending dollars to coin traders | US dollars on Bitfinex | Drop | 4 | Good interest, but it is pay for a real danger: one hack cost more than three years of interest. | [2026-12-26_Search_Round43.md](results/2026-12-26_Search_Round43.md) |
| Bitcoin by money and mood in the wider world | Bitcoin | Drop | 4 | Its moments were no better than random dates. Choosing when to own Bitcoin from outside signals has now failed twice on 2023 to 2025. | [2026-12-26_Search_Round42.md](results/2026-12-26_Search_Round42.md) |
| Good companies abroad against their markets | Shares in Japan, Europe and Asia | Drop | 4 | Kinds of big companies earn almost nothing against their market, in the US and abroad. | [2026-12-26_Search_Round41.md](results/2026-12-26_Search_Round41.md) |
| Shares, unless the economy turns down too | US shares | Drop | 4 | Economic news picks bad times a little better than price alone, but shares alone pay too little for their risk to reach the bar. | [2026-12-26_Search_Round40.md](results/2026-12-26_Search_Round40.md) |
| Seasons in 48 futures markets | Futures | Drop | 4 | The winter rule stopped mattering: since 2015 every starting month did about the same. Patterns anybody can read from a calendar seem used up. | [2026-12-26_Search_Round39.md](results/2026-12-26_Search_Round39.md) |
| US companies that are suddenly busy, same day | US stocks, minute prices | Drop | 4 | The moves go on a little, but quick trades give away more than they win. A published result without the price gap in it is no evidence. | [2026-12-26_Search_Round38.md](results/2026-12-26_Search_Round38.md) |
| Funds with built-in leverage that bleed | US leveraged funds | Drop | 4 | The profit goes to whoever lends the funds. It would need a borrowing fee of 2% a year or less. | [2026-12-26_Search_Round37.md](results/2026-12-26_Search_Round37.md) |
| Be the shop on a prediction market | Kalshi | Drop | 4 | A standing order that waits an hour is hit when news comes. Only shops that change prices within seconds earn the gap. | [2026-12-26_Search_Round36.md](results/2026-12-26_Search_Round36.md) |
| Mispriced odds on a prediction market | Kalshi | Drop | 4 | The crowd's odds on weather, indices and rates were about right. Hurrying to buy costs more than any mistake in the price. | [2026-12-26_Search_Round35.md](results/2026-12-26_Search_Round35.md) |
| One team of the near misses | US stocks, funds and futures | Drop | 4 | Combining helps only when the members are good. Three weak edges didn't make a strong one. | [2026-12-26_Search_Round34.md](results/2026-12-26_Search_Round34.md) |
| Preferred shares that fall behind their twins | US preferred shares | Drop | 4 | A pattern can be real and still belong to whoever trades cheapest. Costs took a third of the gain or more. | [2026-12-26_Search_Round33.md](results/2026-12-26_Search_Round33.md) |
| Blank-cheque companies below their cash | US stocks | Drop | 4 | A good score that comes from one boom isn't an edge. In their second year, a discount was a warning, not a bargain. | [2026-12-26_Search_Round32.md](results/2026-12-26_Search_Round32.md) |
| Closed-end funds that sell too cheaply | US funds | Drop | 4 | Small funds do recover every January, but the gain halved after 2016 and is too small for its risk. | [2026-12-26_Search_Round31.md](results/2026-12-26_Search_Round31.md), [2026-12-26_January_funds.md](results/2026-12-26_January_funds.md) |
| Trading around forced rebalancing | Many markets | Drop | 4 | Month end earns a little in shares, bonds and currencies, but most of it is gone if you trade one day late. | [2026-12-26_Search_Round30.md](results/2026-12-26_Search_Round30.md) |
| What Bitcoin owners do | BTC | Drop | 4 | The records of the Bitcoin network picked good moments until 2022, and no better than random dates since. | [2026-12-25_Search_Round29.md](results/2026-12-25_Search_Round29.md) |
| Get paid for waiting | 48 futures markets | Drop | 4 | Being paid for waiting was a real income until about 2014, and hardly anything since. | [2026-12-25_Search_Round28.md](results/2026-12-25_Search_Round28.md) |
| Raw materials that are linked in real life | 17 pairs of raw materials as futures | Drop | 4 | Large gaps between linked raw materials more often kept growing than closed. | [2026-12-25_Search_Round27.md](results/2026-12-25_Search_Round27.md) |
| The same raw material for two delivery months | 21 raw materials as futures | Drop | 4 | The difference between two delivery months pays a little before costs, and costs eat all of it. | [2026-12-25_Search_Round26.md](results/2026-12-25_Search_Round26.md) |
| What producers and big funds hold | 40 futures markets | Drop | 4 | Taking over the producers' risk pays a little, but too little after costs. Producers are no guide to where prices go. | [2026-12-25_Search_Round25.md](results/2026-12-25_Search_Round25.md) |
| US bond auctions | US bond futures, 2 to 30 years | Drop | 4 | Real for 20 years, then it faded. A known effect gets traded away. | [2026-12-25_Search_Round24.md](results/2026-12-25_Search_Round24.md) |
| Following hurried buyers and large trades | 637 coin futures, 208 older coins | Drop | 4 | What worked a little in 2020 to 2022 lost in 2018 to 2020, so it was luck. | [2026-12-25_Search_Round23.md](results/2026-12-25_Search_Round23.md) |
| Two prices for the same thing | Digital dollars, wrapped coins, coin futures, US shares | Drop | 4 | The gaps are smaller than the costs, and the one that paid faded after 2022. | [2026-12-25_Search_Round22.md](results/2026-12-25_Search_Round22.md) |
| Bonds and share indices against each other | 10 bonds and rates, 9 share indices | Drop | 4 | Too weak even without costs: 0.51 at best where 1.0 was needed. | [2026-12-25_Search_Round21.md](results/2026-12-25_Search_Round21.md) |
| Special moments of companies | US stocks | Drop | 4 | Bets against new companies lose badly in wild years; waiting for takeovers pays less than holding. | [2026-12-25_Search_Round20.md](results/2026-12-25_Search_Round20.md) |
| Selling coins for a later date | Bitcoin and ETH futures | Drop | 4 | Earns a little above cash, too little for leaving the coins with an exchange. | [2026-12-25_Search_Round19.md](results/2026-12-25_Search_Round19.md) |
| Following company news | US stocks | Drop | 4 | Almost nothing before costs, a loss after them. | [2026-12-25_Search_Round18.md](results/2026-12-25_Search_Round18.md) |
| Buying tickets on big moves | Bitcoin and ETH options | Drop | 4 | Paid when Bitcoin rose, so mostly another way of owning it. | [2026-12-25_Search_Round17.md](results/2026-12-25_Search_Round17.md) |
| Selling Bitcoin insurance | Bitcoin and ETH options | Drop | 4 | The tickets were not too dear: the price moved more than buyers paid for. | [2026-12-25_Search_Round16.md](results/2026-12-25_Search_Round16.md) |
| Trends in hundreds of coins | Coins | Drop | 4 | Paid in 2020 and 2021, nothing in 2023 to 2025. | [2026-12-25_Search_Round15.md](results/2026-12-25_Search_Round15.md) |
| Materials and currencies against each other | Futures | Drop | 4 | Small gains before costs, almost none after, on 34 years. | [2026-12-25_Search_Round14.md](results/2026-12-25_Search_Round14.md) |
| Teams with the helper | Several | Potential | 4 | Two of eight teams passed, on years already seen, so only new prices can prove them. | [2026-12-25_Search_Round13.md](results/2026-12-25_Search_Round13.md) |
| New coins partner | Bitcoin and coins | Potential | 4 | Passed its one check on 2023-2025 as a partner for the bot, but the last two quarters of 2025 lost about 20% each. | [2026-12-25_Search_Round12.md](results/2026-12-25_Search_Round12.md) |
| US stocks against each other | Stocks | Drop | 4 | Best team on 2017-2020: 3.4% a year above cash, against 18.2% for holding the Nasdaq fund at the same drop. | [2026-12-25_Search_Round11.md](results/2026-12-25_Search_Round11.md) |
| Strongest funds each month | Many markets | Drop | 4 | 0 of 24 versions beat holding on 2006-2015: at best 1.8% a year above cash, against 3.5% for holding at the same drop. | [2026-12-25_Search_Round10.md](results/2026-12-25_Search_Round10.md) |
| Sell stock market insurance | Stock indices | Drop | 4 | 0 of 41 teams beat holding on 2010-2019: at best 11.8% a year above cash, against 14.4% for holding at the same drop. | [2026-12-25_Search_Round9.md](results/2026-12-25_Search_Round9.md) |
| Teams of strong company groups, without coins | Many markets | Drop | 4 | Missed its one check on 2013-2025: 5.4% a year above cash, against 9.8% for holding at the same drop. | [2026-12-25_Search_Round8.md](results/2026-12-25_Search_Round8.md) |
| Tokyo payday dollars | Currencies | Drop | 4 | Refined once, then narrowly missed on Exness prices: profit factor 1.19, and 1.2 was needed; 2 of 4 years profitable. | [2026-12-24_TokyoFix_v2.md](results/2026-12-24_TokyoFix_v2.md) |
| Bitcoin rules on other markets | Many markets | Drop | 4 | None of 21 groups passed on 2023-2025. Markets that were improving did not keep it up. | [2026-12-25_Transfer_v1.md](results/2026-12-25_Transfer_v1.md) |
| Currencies in their own working hours | Currencies | Drop | 4 | The pattern is there before costs (profit factor 1.16), but costs are bigger than the gain. | [2026-12-25_Search_Round1.md](results/2026-12-25_Search_Round1.md) |
| The dollar around the London rate | Currencies | Drop | 4 | Best profit factor 0.89 after costs. | [2026-12-25_Search_Round1.md](results/2026-12-25_Search_Round1.md) |
| Linked currencies snap back | Currencies | Drop | 4 | Best profit factor 0.92, no better than random dates. | [2026-12-25_Search_Round1.md](results/2026-12-25_Search_Round1.md) |
| Raw materials give back a huge day | Many markets | Drop | 4 | Huge days tended to carry on: best profit factor 0.71. | [2026-12-25_Search_Round1.md](results/2026-12-25_Search_Round1.md) |
| Coins bounce after a crash | Bitcoin and coins | Drop | 4 | They do bounce on average, but the hard stop sells near the bottom: best profit factor 0.66. | [2026-12-25_Search_Round1.md](results/2026-12-25_Search_Round1.md) |
| Big stocks bounce after a sharp fall | Stocks | Drop | 4 | They kept falling on average: best profit factor 0.77. | [2026-12-25_Search_Round1.md](results/2026-12-25_Search_Round1.md) |
| Commodity currencies follow raw materials late | Currencies | Drop | 4 | Refined once with nine more pairs: 0 of 12 versions qualified, and the new pairs mostly lost (profit factor 0.72 to 1.06). | [2026-12-25_Raw_Materials_v2.md](results/2026-12-25_Raw_Materials_v2.md) |
| Against the crowded side in coins | Bitcoin and coins | Drop | 4 | The crowd was more often right: best profit factor 0.92. | [2026-12-25_Search_Round2.md](results/2026-12-25_Search_Round2.md) |
| Trend breakout on gold | Gold | Drop | 4 | Refined once, then failed on unseen 2006-2016: profit factor 0.97, and 1.2 was needed. | [2026-12-24_Gold_round1.md](results/2026-12-24_Gold_round1.md) |
| Gold in the Asia session | Gold | Drop | 4 | Refined once, then lost on unseen 2006-2016: profit factor 0.89. | [2026-12-24_Gold_round1.md](results/2026-12-24_Gold_round1.md) |
| Gold at the London open | Gold | Drop | 4 | Refined once, then made too little on unseen 2006-2016: profit factor 1.06, and 1.2 was needed. | [2026-12-24_Gold_round1.md](results/2026-12-24_Gold_round1.md) |
| Sell gold in Western hours | Gold | Drop | 4 | Lost in 8 of 9 years since 2017: profit factor 0.82. | [2026-12-24_Gold_round1.md](results/2026-12-24_Gold_round1.md) |
| Bet more in calm markets, less in wild ones | Bitcoin and coins | Drop | 4 | Missed its one 2026 check on 15 coins: calm trades did better, but the gap beat only 74% of luck, and 90% was needed. | [2026-12-25_Calm_2026_check.md](results/2026-12-25_Calm_2026_check.md) |
| Bitcoin on Mondays | Bitcoin and coins | Drop | 4 | Refined once, then failed on 16 other coins: profit factor 1.08, and 1.2 was needed. | [2026-12-24_BTC_Mondays_v2.md](results/2026-12-24_BTC_Mondays_v2.md) |
| US500 noise band | US indices | Drop | 4 | Refined once, then failed on unseen years: profit factor 0.99, and 1.2 was needed. | [2026-12-24_US500_NoiseBand_v2.md](results/2026-12-24_US500_NoiseBand_v2.md) |
| US500 gap fade | US indices | Drop | 4 | Refined once, then failed on unseen years: profit factor 1.11, and 1.2 was needed. | [2026-12-23_US500_GapFade_v2.md](results/2026-12-23_US500_GapFade_v2.md) |
| Trend breakout, ETH version | Bitcoin and coins | Drop | 4 | Failed its one check on 2026 prices: profit factor 0.99, and 1.1 was needed. | [2026-12-23_ETH_TrendH4_v2_2026_check.md](results/2026-12-23_ETH_TrendH4_v2_2026_check.md) |
| Choose bot, hold or cash | Bitcoin and coins | Drop | 4 | 0 of 14 choosers passed. The near miss failed its exam on 2013 to March 2018: 42.0% a year at a 20% worst drop, against 99.5% for the bot alone. | [2026-12-25_BTC_Chooser_v1.md](results/2026-12-25_BTC_Chooser_v1.md) |
| Trend breakout on eight coins | Bitcoin and coins | Drop | 4 | 2023 lost 5.5R, and the worst drop was 16.3R against a limit of 15R. | [2026-12-23_Coins_TrendH4_stage1.md](results/2026-12-23_Coins_TrendH4_stage1.md) |
| Defender for the Bitcoin bot | Bitcoin and coins | Drop | 4 | 23 of 24 versions lose money. | [2026-12-23_BTC_Defender_v1.md](results/2026-12-23_BTC_Defender_v1.md) |
| Qullamaggie stock picker | Stocks | Drop | 4 | The strongest stocks lost 90% and beat none of the random portfolios. | [2026-12-23_StockPicker_Test1.md](results/2026-12-23_StockPicker_Test1.md) |
| Stocks at new highs | Stocks | Drop | 4 | The best version made 87.6%, less than a small-company fund (104.7%). | [2026-12-23_StockTrend_v1.md](results/2026-12-23_StockTrend_v1.md) |
| Turn of the month | Many markets | Drop | 4 | Profit factor 1.21, but it beats 77.5% of random tries and needs 80%. Close. | [2026-12-23_Three_Grades_regrade.md](results/2026-12-23_Three_Grades_regrade.md) |
| Bitcoin evening hours | Bitcoin and coins | Drop | 4 | Loses money in all 8 years. | [2026-12-23_Three_Grades_regrade.md](results/2026-12-23_Three_Grades_regrade.md) |
| Bitcoin weekend futures gap | Bitcoin and coins | Drop | 4 | All 6 versions lose money. | [2026-12-23_Three_Grades_regrade.md](results/2026-12-23_Three_Grades_regrade.md) |
| First 30 minutes predicts the last 30 | US indices | Drop | 4 | Only 1 of 5 neighbouring settings makes money. | [2026-12-23_Three_Grades_regrade.md](results/2026-12-23_Three_Grades_regrade.md) |
| US500 opening drive pullback | US indices | Drop | 4 | The best version only breaks even. | [2026-12-23_Three_Grades_regrade.md](results/2026-12-23_Three_Grades_regrade.md) |
| US500 overnight range | US indices | Drop | 4 | The best version beats 56% of random tries. | [2026-12-23_Three_Grades_regrade.md](results/2026-12-23_Three_Grades_regrade.md) |
| Oil on Thursdays | Oil | Drop | 4 | Over 1,089 Thursdays since 2005 it loses after costs: profit factor 0.96. | [2026-12-24_Pattern_round1.md](results/2026-12-24_Pattern_round1.md) |
| Oil big days | Oil | Drop | 4 | Good on 2005-2012, then lost on 2013-2025: profit factor 0.85. | [2026-12-24_Pattern_round1.md](results/2026-12-24_Pattern_round1.md) |
| Oil weekday profile | Oil | Drop | 4 | Lost in all 16 years: profit factor 0.78. The weekday added nothing. | [2026-12-24_Pattern_round1.md](results/2026-12-24_Pattern_round1.md) |
| VPIN Bitcoin breakout | Bitcoin and coins | Parked | 4 | Parked by Rudolph before any backtest. A frozen test plan stays on file. | [2026-12-23_BTC_VPIN_feasibility.md](results/2026-12-23_BTC_VPIN_feasibility.md) |
| Post-earnings drift | Stocks | Parked | 2 | Waiting for daily data on 20 to 30 Exness stocks. | [STATUS.md](STATUS.md) |

---

## 2. Soft-block list: what is still open before the BTC bot's next step

Before a later step starts, these get listed and Rudolph confirms. Going ahead anyway is allowed, but the
override and the reason go in the doc's decision log. Nothing touches the live account until step 9 passes (hard block, no override).

| Step | Open item | Who |
|---|---|---|
| 5 Spec | Done 2026-12-20: rules copied into the doc's Step 5 | - |
| 7 Stress test | Done 2026-12-20: walk-forward and Monte Carlo both passed ([step7.md](results/2026-12-20_BTC_TrendH4_step7.md)). Nothing open. | - |
| 8 Build | Done 2026-12-20 (reported by Rudolph): compiled with 0 errors; `TB_SelfTest` 44 passed, 0 failed, account DEMO | - |
| 8 Build | Done 2026-12-22: brake drills passed (leverage guard, news pause, daily cap, kill switch), demo at $25,000 and 1:100, real strategy attached with `BTC_trend.set` ([demo_start.md](results/2026-12-22_BTC_TrendH4_demo_start.md)) | - |
| 9 Demo | Started 2026-12-22. Pass bar in section 3b. | - |

---

## 3. Decisions (Rudolph)

Decided 2026-12-20 (logged in the doc's decision log):
- **Rollover:** BTC trades stay open through the daily rollover, as in the backtest (`InpRolloverFlatten=false` in
  `BTC_trend.set`). A BTC-only exception to the step 1 flat-at-rollover rule; no new entries in the rollover window.
- **Step 7:** walk-forward and Monte Carlo run and both passed ([step7.md](results/2026-12-20_BTC_TrendH4_step7.md)). Not an override.
- **Live gate:** stays step 9 Part A passed + Part B green (not 100 demo trades).
- **PR 9:** approved and merged.

Decided 2026-12-23: both test plans approved (trend breakout: other coins first; Qullamaggie Test 1, later moved from QuantConnect to Alpaca's free data; it failed the same day).
Later that day, as overrides: 40 new ETH versions, the same 40 on Bitcoin, one 2026 check of the ETH pick on seven coins, and 15 repairs of the high scorers. All failed ([2026 check](results/2026-12-23_ETH_TrendH4_v2_2026_check.md)). The 2026 prices of ETH, XRP, TRX, ADA, ETC, NEO and BNB are now used.

Also 2026-12-23: Rudolph's Exness account is **swap-free**. New tests use no overnight fee as the main case and show the recorded fee second,
because Exness can withdraw it. Older results include the fee.

Also 2026-12-23: research ideas get three grades instead of pass or fail (section 4).

**Decided 2026-12-24, the combined plan** (Rudolph: "You can combine plan A and B please"; logged in the doc's decision log):
1. The Bitcoin demo bot runs unchanged at 0.25% risk per trade.
2. ETH joins the demo now, on its own demo account, with the Bitcoin bot's rules.
   PR 43 (the bot code) approved and merged the same day. That overrides ETH's open earlier steps, listed in the
   [demo preparation](results/2026-12-24_ETH_TrendH4_demo_prep.md).
3. Claude drafts bolder risk profiles. None is in use until Rudolph has seen and approved it.
   **Balanced (0.5%) and Bold (1%) approved 2026-12-24,** each with its own brakes ([report](results/2026-12-24_BTC_risk_profiles.md)). The demo stays on Safe (0.25%).
   Extra Bold (2%, kill switch 50%) also approved and merged on 2026-12-24 (PR 55).
   Rudolph also asked for Extreme. 4% and 3% break in a sweep of 1% to 12% risk; 2.5% is the highest that passes ([report](results/2026-12-24_BTC_risk_limits_sweep.md)). **Extreme (2.5%, kill switch 60%) approved and merged 2026-12-25 (PR 65):** the highest normal risk.
4. Two ideas each get their one round of refining: Bitcoin on Mondays, and the US500 noise band. Both rounds are done and both ideas are dropped ([Mondays](results/2026-12-24_BTC_Mondays_v2.md), [noise band](results/2026-12-24_US500_NoiseBand_v2.md)).

The demo pass bar, the live gate (first 50 live trades at 0.125% risk) and the risk limits in force don't change.

Still open:
1. **Parked:** post-earnings drift test. The small-cap path became the stock-picker track, which failed Test 1.
2. **Pattern ideas (24 Dec):** the first round is done ([result](results/2026-12-24_Pattern_round1.md)). Rudolph picked Tokyo payday dollars to dig into and approved its v2 plan; it narrowly missed and is dropped ([result](results/2026-12-24_TokyoFix_v2.md)). Next in line is US bonds at month end, which needs a place to trade US bonds. The 0 to 100 score was used; the strict bar still guards the demo.
3. **Gold (24 Dec):** Rudolph asked to start testing the gold ideas. Five ideas ran ([result](results/2026-12-24_Gold_round1.md)); one is left, gold into the weekend. He chose to leave gold here for now, so the once-only 2026 check was not run. Unknown: whether swap-free covers gold.
4. **When is 5% safe? (25 Dec, Rudolph's question): answered, not proven safe.** Calm markets were the best of 20 signals ([result](results/2026-12-25_BTC_Certainty_Dial.md)), but missed their one 2026 check ([check](results/2026-12-25_Calm_2026_check.md)). The bot keeps one risk level; 2.5% stays the highest normal risk.

**Decided 2026-12-25, the strategy search workflow** (Rudolph: "All the steps you mentioned should be part of our official workflow"): search widely, check
the locked best once on sealed prices, race the survivors on new prices on paper, and combine edges that hold up into one bot where feasible.
The rule is in the project doc, Step 4; working details in [strategy-search.md](docs/strategy-search.md). **Rounds 1 and 2 are done:**
11 ideas in 42 versions, one locked, and it missed its check ([round 1](results/2026-12-25_Search_Round1.md), [round 2](results/2026-12-25_Search_Round2.md)). There is no new idea for the race yet. Rudolph then chose to refine the raw materials idea once; it is dropped ([result](results/2026-12-25_Raw_Materials_v2.md)). **Later that day Rudolph said: don't stop until there is an edge that beats the Bitcoin bot and simply holding; combining is fine.** "Better" is read as: more growth at the same worst drop. **Round 3** found a team of five that does, on 2018 to 2025 ([result](results/2026-12-25_Search_Round3.md)). It needs fresh prices to be believed. Rudolph then said: don't test on 2026 yet, keep this team flagged, and find 5 to 10 teams as good or better. **Round 4** added three ([result](results/2026-12-25_Search_Round4.md)). Later that evening: another platform is fine, and focus on teams "that dont lean too heavily on my bot". [Round 5](results/2026-12-25_Search_Round5.md) and [round 6](results/2026-12-25_Search_Round6.md) locked none; Rudolph let one near miss take its check, and it missed. [Round 7](results/2026-12-25_Search_Round7.md) locked five, and all five missed. Rudolph then said: "Test as many theories as necessary till you find something", with strong funds as an example. [Round 8](results/2026-12-25_Search_Round8.md) tested groups of strong companies on 35 years; one team was locked, and it missed. [Round 9](results/2026-12-25_Search_Round9.md) sold stock market insurance and [round 10](results/2026-12-25_Search_Round10.md) held the strongest funds each month; neither beat holding, so nothing was locked. [Round 11](results/2026-12-25_Search_Round11.md) bought some US stocks and sold others short; nothing came close. [Round 12](results/2026-12-25_Search_Round12.md) bet against newly listed coins: the first partner for the bot that moves on its own passed its check, but it lost money in late 2025. It goes to the shadow race from 1 January 2027. [Round 13](results/2026-12-25_Search_Round13.md) added it to eight teams written down in advance: the first team and team B got better, and a team without a coin bot beat the bot and holding but missed one line. [Round 14](results/2026-12-25_Search_Round14.md) set raw materials and currencies against each other on 1990 to 2024, and costs ate the gains. [Round 15](results/2026-12-25_Search_Round15.md) followed trends in hundreds of coins: good up to 2022, nothing after. [Round 16](results/2026-12-25_Search_Round16.md) sold insurance on Bitcoin and ETH swings, on real option prices since 2017, and lost. [Round 17](results/2026-12-25_Search_Round17.md) bought them instead: not reliably better than holding. [Round 18](results/2026-12-25_Search_Round18.md) followed company news, and all six players lost. [Round 19](results/2026-12-25_Search_Round19.md) sold Bitcoin and ETH for a later date: it earned a little, too little for the risk. [Round 20](results/2026-12-25_Search_Round20.md) traded takeovers, share splits and new listings: nothing good enough. [Round 21](results/2026-12-25_Search_Round21.md) set government bonds and share indices of different countries against each other: nothing good enough. [Round 22](results/2026-12-25_Search_Round22.md) traded two prices for the same thing: one player was refined once and locked, and missed its check on 2023 to 2025. [Round 23](results/2026-12-25_Search_Round23.md) followed hurried buyers and large trades in hundreds of coins, and locked nothing. [Round 24](results/2026-12-25_Search_Round24.md) owned US bonds after government auctions: locked on 1990 to 2009, and it missed its check on 2010 to March 2024. [Round 25](results/2026-12-25_Search_Round25.md) followed what producers, big funds and small traders hold in 40 futures markets, and locked nothing. [Round 26](results/2026-12-25_Search_Round26.md) owned one delivery month of a raw material and sold another, in 21 markets, and locked nothing. [Round 27](results/2026-12-25_Search_Round27.md) bet on the gap between 17 pairs of linked raw materials, and locked nothing. [Round 28](results/2026-12-25_Search_Round28.md) owned what pays for waiting in 48 futures markets, locked three teams, and all three missed their check. [Round 29](results/2026-12-25_Search_Round29.md) owned Bitcoin going by the public records of its network, locked two teams, and both missed their check. [Round 30](results/2026-12-26_Search_Round30.md) traded around pension funds that must rebalance; month end came close, was refined once, and locked nothing. [Round 31](results/2026-12-26_Search_Round31.md) bought closed-end funds that small savers sell too cheaply; the January rebound came close, was refined once, and locked nothing. [Round 32](results/2026-12-26_Search_Round32.md) bought blank-cheque companies below the cash they hold; owning all of them did just as well, almost only in late 2020, so nothing was locked. [Round 33](results/2026-12-26_Search_Round33.md) bought preferred shares that fell behind papers like them; the rebound earned in eight of nine years but was too weak after costs, was refined once, and locked nothing. [Round 34](results/2026-12-26_Search_Round34.md) combined three near misses by a rule written in advance; the team scored 0.84 where 1.0 was needed, so nothing was locked. [Round 35](results/2026-12-26_Search_Round35.md) bet against long shots on a prediction market; the odds were fair and every version lost after costs. [Round 36](results/2026-12-26_Search_Round36.md) waited with standing orders on a prediction market; they were filled mostly when wrong, and all versions lost. [Round 37](results/2026-12-26_Search_Round37.md) bet against pairs of leveraged funds; they bleed, but the borrowing fee takes most of it, so nothing was locked. [Round 38](results/2026-12-26_Search_Round38.md) joined US companies that are suddenly busy, out the same day; costs ate the small effect several times over, so nothing was locked. [Round 39](results/2026-12-26_Search_Round39.md) tested if markets repeat the same weeks of earlier years; one team was locked and missed its check. [Round 40](results/2026-12-26_Search_Round40.md) held US shares unless price and economic news were both bad; a little better than holding, but far from the bar, so nothing was locked. [Round 41](results/2026-12-26_Search_Round41.md) owned kinds of big companies in Japan, Europe and Asia against their own markets; almost nothing to earn, so nothing was locked. [Round 42](results/2026-12-26_Search_Round42.md) owned Bitcoin going by the central bank's money, the dollar, interest and fear; one team was locked and missed its check. [Round 43](results/2026-12-26_Search_Round43.md) lent dollars to coin traders on an exchange and charged for the danger of that exchange; none was good enough. [Round 44](results/2026-12-26_Search_Round44.md) traded Bitcoin in and out on the same day; the small push it found was eaten by costs. The [paper race](docs/paper-race.md) has four locked runners. Rudolph still decides, when it comes to building: the brakes of a combined bot (proposal in the same file, part 4).

---

## 3b. Step 9 demo pass bar (BTC trend bot), approved 2026-12-20

**In plain words:** first we check the machine works (Part A, about a month). Then we check the results look like
the backtest's normal good and bad stretches (Part B, about 30 trades). A losing stretch alone isn't a fail:
even with a real edge, about 1 in 4 runs of 30 trades lose money ([demo_range.md](results/2026-12-20_BTC_TrendH4_demo_range.md)).
"R" = the amount risked on one trade (0.25% of the account).

**Part A: the machinery (about 4 weeks).** Passes when all are true:
1. The bot ran for 4+ weeks on demo with no crash or unexplained stop, and kept its brake state after any restart.
2. Every demo trade matches the Python replay (`btc_trend_mql5_check.py --mt5-log`): same 4-hour bar, same side.
   Any backtest trade the bot skipped has a logged reason (guard, outage, smallest-lot rule).
3. Real costs are no worse than 1.5x the backtest's: spread plus slippage per trade, and swap per night
   (backtest costs: [v1b plan](results/plans/2026-12-15_BTC_TrendH4_v1b_plan.md)).
4. The trailing stop moved at every 4-hour bar and only ever tightened; no rule broken in the event log
   (risk per trade, daily and weekly caps).
5. Brake drills were logged before the bot started.

**Part B: the results (first 30 demo trades, about 6 months at 50 to 60 trades a year).** Graded against
20,000 random 30-trade draws from the backtest ([demo_range.md](results/2026-12-20_BTC_TrendH4_demo_range.md)):

| Grade | Total R after 30 trades | Worst drop | Then |
|---|---|---|---|
| Green | -0.2R or better (not in the worst 25%) | 9.6R or less | Part B passed |
| Amber | between -10.0R and -0.2R | 9.6R to 14.4R | Keep running to 60 trades and re-check (`btc_demo_range.py --trades 60`) |
| Red | worse than -10.0R (worst 5%) | more than 14.4R | Stop the bot, find out why |

Any Part A failure is red too. Step 9 passes when Part A passes and Part B is green. Only then can step 10
(small live test) start; that hard block has no override.

**Research does not wait for step 9 to finish.** The research pause ends the day the BTC bot is running on demo.

---

## 4. Rules in force (2026-12-25)

- **Three grades for research ideas** (since 2026-12-23; the rule is in the project doc, Step 6). **Drop:** closed. **Potential:** makes money after
  costs, beats 80% or more of random versions, at least half of its neighbours make money, 30+ trades; it gets one round of refining, with a reason
  for each change. **Candidate:** passes the strict bar on prices it was not refined on, then demo. All past tests: 0 Candidate, 18 Potential,
  69 Drop ([grades](results/2026-12-23_Three_Grades_regrade.md), updated after the [gap fade](results/2026-12-23_US500_GapFade_v2.md), [noise band](results/2026-12-24_US500_NoiseBand_v2.md) and [Bitcoin Mondays](results/2026-12-24_BTC_Mondays_v2.md) checks, the [pattern ideas](results/2026-12-24_Pattern_round1.md), [Tokyo v2](results/2026-12-24_TokyoFix_v2.md), the [gold round](results/2026-12-24_Gold_round1.md) the [other markets](results/2026-12-25_Transfer_v1.md) [search round 1](results/2026-12-25_Search_Round1.md) [round 2](results/2026-12-25_Search_Round2.md), the [raw materials round](results/2026-12-25_Raw_Materials_v2.md), [round 3](results/2026-12-25_Search_Round3.md), [round 4](results/2026-12-25_Search_Round4.md), [round 5](results/2026-12-25_Search_Round5.md), [round 6](results/2026-12-25_Search_Round6.md), [round 7](results/2026-12-25_Search_Round7.md), [round 8](results/2026-12-25_Search_Round8.md), [round 9](results/2026-12-25_Search_Round9.md), [round 10](results/2026-12-25_Search_Round10.md), [round 11](results/2026-12-25_Search_Round11.md), [round 12](results/2026-12-25_Search_Round12.md), [round 13](results/2026-12-25_Search_Round13.md), [round 14](results/2026-12-25_Search_Round14.md), [round 15](results/2026-12-25_Search_Round15.md), [round 16](results/2026-12-25_Search_Round16.md), [round 17](results/2026-12-25_Search_Round17.md), [round 18](results/2026-12-25_Search_Round18.md), [round 19](results/2026-12-25_Search_Round19.md), [round 20](results/2026-12-25_Search_Round20.md), [round 21](results/2026-12-25_Search_Round21.md), [round 22](results/2026-12-25_Search_Round22.md), [round 23](results/2026-12-25_Search_Round23.md), [round 24](results/2026-12-25_Search_Round24.md), [round 25](results/2026-12-25_Search_Round25.md), [round 26](results/2026-12-25_Search_Round26.md), [round 27](results/2026-12-25_Search_Round27.md), [round 28](results/2026-12-25_Search_Round28.md), [round 29](results/2026-12-25_Search_Round29.md), [round 30](results/2026-12-26_Search_Round30.md), [round 31](results/2026-12-26_Search_Round31.md), [round 32](results/2026-12-26_Search_Round32.md), [round 33](results/2026-12-26_Search_Round33.md), [round 34](results/2026-12-26_Search_Round34.md), [round 35](results/2026-12-26_Search_Round35.md), [round 36](results/2026-12-26_Search_Round36.md), [round 37](results/2026-12-26_Search_Round37.md), [round 38](results/2026-12-26_Search_Round38.md), [round 39](results/2026-12-26_Search_Round39.md), [round 40](results/2026-12-26_Search_Round40.md), [round 41](results/2026-12-26_Search_Round41.md), [round 42](results/2026-12-26_Search_Round42.md), [round 43](results/2026-12-26_Search_Round43.md) and [round 44](results/2026-12-26_Search_Round44.md)). The demo pass bar, risk limits and live block are unchanged.
- **Research pause:** ended 2026-12-22, when the BTC bot started on demo. Research carries on during the demo test. No test runs
  until Rudolph has seen its plan.
- **Strategy search workflow** (since 2026-12-25; the rule is in the project doc, Step 4): search, sealed check, shadow race, combine. At most 3 ideas locked
  per round and 5 in the race; verdict after 100 race trades and at least 6 months ([why](results/2026-12-25_Shadow_Race_odds.md)). Prices still sealed: [price ledger](docs/price-ledger.md).
- **Soft block per strategy** (section 2); each strategy has its own track. **Hard block:** nothing touches live until step 9 passes.
- **Merging:** research PRs (backtests, results, data, dashboard, docs) merge once checks pass; bot code
  (`mql5/`, `.set` files, risk rules) needs Rudolph's explicit OK.
- **Weekly check-in:** Mondays at 07:36 Johannesburg time. Until the bot runs on demo it lists the open items in
  section 2; after that it asks for the MT5 trades log and grades it green, amber or red against the backtest. It also runs the full
  [sync check](docs/sync/README.md) against the live doc, map and dashboard, fixes what it finds and reports any mismatch.
- One open thread per job; finished threads get resolved.

---

## 4b. Pages and docs

| Page | What it's for |
|---|---|
| [Project map](https://claude.ai/artifact/AsSBgVf5vT5aJky3Agf33d) | Start here: click a track, or search past decisions, results and topics |
| [Project doc](https://claude.ai/artifact/Ne2oDvAjyoK23rnCTkcdeB) | Source of truth: rules, roadmap with "done when" lists, specs, decision log, results log |
| [Risk profile tester](https://claude.ai/artifact/3myuuMv88zigGWcrPHiSen) | Try risk limits with sliders, simulate how often the brakes fire, export MT5 .set settings |
| [Strategy stress tester](https://claude.ai/artifact/XRbJcY3pAyxqaoQnyzAivd) | Push the US500 opening range breakout with sliders against a random baseline (2026 locked) |
| [Results dashboard](https://claude.ai/artifact/CRKvkdVXC7cb9s2x6qNb7M) | Compare every backtest, failures included: timeline, filters, trades per setting |
| [Niche ideas report](https://claude.ai/artifact/YGq5d7V54SyYUFAY2dcHN4) | The ranked list of less common strategy ideas and how the 11 tested ones did |
| [Trend breakout test plan](https://claude.ai/artifact/TdirehRGWPZ9DLu86CW7Ah) | Same rules on eight other coins first, then 23 rule changes only if that passes |
| [VPIN breakout: research and test plan](https://claude.ai/artifact/QRsXpN5KKGrrvEmEVzkjkp) | What the VPIN paper shows, whether we can use it, and the frozen test |
| [Qullamaggie stock picking](https://claude.ai/artifact/2kxf2X9ekTfTchY2rDWjix) | How he picks stocks, how the bot can copy it, and the Test 1 plan |
| [High-return strategies outside Bitcoin](https://claude.ai/artifact/JdP55qHV79Aq2na5N3SXZ3) | Which non-Bitcoin ideas hold up after costs, ranked, and how the stock trend test went |
| [Repeatable market patterns](https://claude.ai/artifact/Mpj1fkVw7Tc7UaRckfUd6E) | 17 ideas scored and ranked, including oil on Thursdays, plus a proposed sliding scale. First round tested: month end scores well, oil doesn't ([result](results/2026-12-24_Pattern_round1.md)). Tokyo was refined and dropped ([result](results/2026-12-24_TokyoFix_v2.md)) |
| [Small-cap deep dive](https://claude.ai/artifact/XsQ3bGxwZrQC24CYN92Do5) | Small-cap momentum breakouts: how they work, why Exness can't trade them, platform options |

## 4c. One home per fact

Every fact has one home. The other places copy it or link to it, and the [sync check](docs/sync/README.md) flags any copy
that no longer matches. If two places disagree, the home wins.

| Fact | Its home | Who copies it | How a mismatch is caught |
|---|---|---|---|
| Rules, risk limits, strategy specs | Project doc | Bot settings (`config/profiles/*.set`), map | Check compares the risk limits and BTC settings, number by number |
| Decisions and lessons | Project doc, decision log and results log | Map | Every row must be linked to a map entry; a new or edited row is flagged |
| Current step, blockers, to-do list | STATUS.md | Project doc (roadmap, to do now), map | Map copies it when built; check compares the doc |
| Test numbers | `results/runs/`, `results/*.md`, `results/holdout_log.json` | Dashboard, STATUS.md, doc, map | Dashboard is built from them; check recounts the tries; every results report must be on the map |
| Grade of each idea | STATUS.md section 1b | Map | Map copies it when built; check compares the number of Potential and Drop ideas with section 4 |
| Demo pass bar | Project doc, Step 9 | STATUS.md section 3b | Check compares the grades |
| Explanations (why, what if) | Map (`docs/project-map/map.json`) | Nobody | Every entry must link to its source |

**Not covered:** the check compares steps, to-dos, limits, grades, counts and log rows. It can't tell whether a sentence written in
plain words still says the right thing, so a changed log row is flagged for Claude to reread. Claude's own notes (project memory) are
never a source.

**When it runs:** on every PR (GitHub, against the repo's copy of the doc), and by Claude against the live doc and pages after each
update and at the Monday check-in.

---

## 5. Tries count

**576 settings tried** across 47 tests, 4 passed the strict bar (3 ETH and 1 Bitcoin trend versions, none of them the one picked: [ETH v2](results/2026-12-23_ETH_TrendH4_v2.md), [BTC v2](results/2026-12-23_BTC_TrendH4_v2.md)). Counted from the standard results files in
[`results/runs/`](results/runs/) (one entry per setting), leaving out the BTC trend v1b re-run (18 settings, same
settings with real swap, marked `recheck_of` in [`results/dashboard/notes.json`](results/dashboard/notes.json)).

| Group | Settings | Source |
|---|---|---|
| US500 intraday, tests 1 to 5 | 120 | [results/runs/](results/runs/) `2026-12-14_US500_*` (24 each) |
| US500 multi-day holds | 32 | [2026-12-15_US500_MultiDayHolds_v1.json](results/runs/2026-12-15_US500_MultiDayHolds_v1.json) |
| Niche ideas, 11 tests | 133 | [results/runs/](results/runs/) `2026-12-15_*` except MultiDayHolds and TRENDH4_v1b |
| Trend breakout on eight other coins | 8 | [2026-12-23_COINS8_TRENDH4_v1.json](results/runs/2026-12-23_COINS8_TRENDH4_v1.json) (its ninth row only adds up the other eight) |
| ETH trend versions | 40 | [2026-12-23_ETH_TRENDH4_v2.json](results/runs/2026-12-23_ETH_TRENDH4_v2.json) (its first row repeats the current rules) |
| Bitcoin trend versions | 40 | [2026-12-23_BTC_TRENDH4_v2.json](results/runs/2026-12-23_BTC_TRENDH4_v2.json) (its first row repeats the current rules) |
| Trend repairs, Bitcoin + ETH | 15 | [2026-12-23_BTCETH_TRENDH4_v3.json](results/runs/2026-12-23_BTCETH_TRENDH4_v3.json) (its first row is the current rules on both coins, the yardstick) |
| Defender for the Bitcoin trend bot | 24 | [2026-12-23_BTC_DEFENDER_v1.json](results/runs/2026-12-23_BTC_DEFENDER_v1.json) |
| US500 gap fade held for days, refined | 12 | [2026-12-23_US500_GapFade_v2.json](results/runs/2026-12-23_US500_GapFade_v2.json) (its first row is the original on older years) |
| US500 noise band, refined | 12 | [2026-12-24_US500_NoiseBand_v2.json](results/runs/2026-12-24_US500_NoiseBand_v2.json) (one of its rows is the original on older years) |
| Bitcoin Mondays, refined | 10 | [2026-12-24_BTC_MONDAYS_v2.json](results/runs/2026-12-24_BTC_MONDAYS_v2.json) (its first two rows were already run in the niche tests) |
| Pattern ideas: month end 6, Tokyo 3, oil 6 | 15 | [results/runs/](results/runs/) `2026-12-24_US500BOND_MONTHEND_v1`, `2026-12-24_USDJPY_TOKYOFIX_v1`, `2026-12-24_USOIL_WEEKDAYS_v1` |
| Tokyo payday dollars, refined | 3 | [2026-12-24_USDJPY_TOKYOFIX_v2.json](results/runs/2026-12-24_USDJPY_TOKYOFIX_v2.json) (its first row repeats the original) |
| Gold round: trend 7, Asia hours 2, London breakout 3, into the weekend 2, Western hours 2 | 16 | [results/runs/](results/runs/) `2026-12-24_XAU_*` (20 rows, 4 of them repeat settings from the niche tests) |
| Bitcoin bot's rules on other markets: 21 groups, 21 similar versions | 42 | [2026-12-25_MULTI_TRANSFER_v1.json](results/runs/2026-12-25_MULTI_TRANSFER_v1.json) (one row per group, not per market) |
| Search round 1: seven ideas | 26 | [results/runs/](results/runs/) `2026-12-25_*_SEARCH1*` (one file per idea) |
| Search round 2: four ideas | 16 | [results/runs/](results/runs/) `2026-12-25_*_SEARCH2*` (one file per idea) |
| Raw materials currency idea, refined | 12 | [2026-12-25_FX_RAWMATERIALS_v2.json](results/runs/2026-12-25_FX_RAWMATERIALS_v2.json) |
| **Total** | **576** | |

**Counted apart:** 3 stock-picker versions (Test 1, 2026-12-23), 14 bot, hold or cash choosers ([2026-12-25](results/2026-12-25_BTC_Chooser_v1.md)), 18 hold-Bitcoin-in-uptrends versions
([2026-12-23](results/2026-12-23_BTC_HoldSwitch_v1.md)), 24 versions of 3x Nasdaq above its average
([2026-12-23](results/2026-12-23_Nasdaq3x_Trend_v1.md)), 6 versions of trend following across many markets
([2026-12-23](results/2026-12-23_MultiMarketTrend_v1.md)), 4 of the stock trend
([2026-12-23](results/2026-12-23_StockTrend_v1.md)), 0 passed, and 10 teams and funding-fee versions
([round 3](results/2026-12-25_Search_Round3.md)), 1 passed its check, and 957 teams in [round 4](results/2026-12-25_Search_Round4.md), 3 of 7 locked ones passed, 7,176 in [round 5](results/2026-12-25_Search_Round5.md) and 14,352 in [round 6](results/2026-12-25_Search_Round6.md), none passed, and 99,302 in [round 7](results/2026-12-25_Search_Round7.md), 0 of 5 locked ones passed, and 1,008 in [round 8](results/2026-12-25_Search_Round8.md), 0 of 1 passed, and 41 in [round 9](results/2026-12-25_Search_Round9.md) 24 versions in [round 10](results/2026-12-25_Search_Round10.md) and 24 versions in [round 11](results/2026-12-25_Search_Round11.md), none locked, and 21 versions in [round 12](results/2026-12-25_Search_Round12.md), 1 of 1 passed as a partner, and 8 teams in [round 13](results/2026-12-25_Search_Round13.md), 2 passed on years already seen, and 21 versions in [round 14](results/2026-12-25_Search_Round14.md), 0 of 1 passed, and 18 versions in [round 15](results/2026-12-25_Search_Round15.md), 0 of 1 passed, and 18 versions in [round 16](results/2026-12-25_Search_Round16.md), none locked, and 18 versions in [round 17](results/2026-12-25_Search_Round17.md), none locked, 18 versions in [round 18](results/2026-12-25_Search_Round18.md), none locked, 15 versions in [round 19](results/2026-12-25_Search_Round19.md), none locked, and 18 versions in [round 20](results/2026-12-25_Search_Round20.md), none locked, and 18 versions in [round 21](results/2026-12-25_Search_Round21.md), none locked, and 15 versions in [round 22](results/2026-12-25_Search_Round22.md), one locked, and it missed, and 9 versions in [round 23](results/2026-12-25_Search_Round23.md), none locked, and 12 versions in [round 24](results/2026-12-25_Search_Round24.md), one locked, and it missed, and 12 versions in [round 25](results/2026-12-25_Search_Round25.md), none locked, and 15 versions in [round 26](results/2026-12-25_Search_Round26.md), none locked, and 12 versions in [round 27](results/2026-12-25_Search_Round27.md), none locked, and 15 versions in [round 28](results/2026-12-25_Search_Round28.md), three locked, and all three missed, and 12 versions in [round 29](results/2026-12-25_Search_Round29.md), two locked, and both missed, and 27 versions in [round 30](results/2026-12-26_Search_Round30.md), none locked, and 15 versions in [round 31](results/2026-12-26_Search_Round31.md), none locked, and 12 versions in [round 32](results/2026-12-26_Search_Round32.md), none locked, and 15 versions in [round 33](results/2026-12-26_Search_Round33.md), none locked, and 1 versions in [round 34](results/2026-12-26_Search_Round34.md), none locked, and 20 versions in [round 35](results/2026-12-26_Search_Round35.md), none locked, and 15 versions in [round 36](results/2026-12-26_Search_Round36.md), none locked, and 12 versions in [round 37](results/2026-12-26_Search_Round37.md), none locked, and 12 versions in [round 38](results/2026-12-26_Search_Round38.md), none locked, and 12 versions in [round 39](results/2026-12-26_Search_Round39.md), one locked, and it missed, and 12 versions in [round 40](results/2026-12-26_Search_Round40.md), none locked, and 12 versions in [round 41](results/2026-12-26_Search_Round41.md), none locked, and 12 versions in [round 42](results/2026-12-26_Search_Round42.md), one locked, and it missed, and 5 versions in [round 43](results/2026-12-26_Search_Round43.md), none locked, and 15 versions in [round 44](results/2026-12-26_Search_Round44.md), none locked, and 1 version in the [January check](results/2026-12-26_January_funds.md), missed. They compare whole accounts, not trades, so they are not in `results/runs/`.

**VPIN study (2026-12-23):** 0 tries. It measured the size of moves, not trades ([report](results/2026-12-23_BTC_VPIN_feasibility.md)). Running its plan would add 4.

**285 vs 286 (count up to 2026-12-15):** the niche report said 134 settings and 286 tries, but its own table adds up to 133, and so do the
results files (18+18+18+12+12+12+12+12+1+6+12). 285 is right; the report line is corrected in this PR.

---

## 6. What waits on whom

**Rudolph**
1. Keep MT5 running and the PC awake (sleep set to Never), so the bot can manage its trailing stop.
2. Glance at the Experts tab daily; report any `ERROR`, `FAIL` or `KILL` line.
3. Send the MT5 trades log for the Monday check-in.
4. Open a second Exness demo account for the ETH bot and install a second MT5 in its own folder.

**Claude**
1. Fix compile errors Rudolph sends.
2. Compare the MT5 trades log with the backtest every Monday (demo running since 2026-12-22). With the same log, run
   `python backtests/demo_calm_labels.py --mt5-log <trades csv>` and commit `results/demo_calm_labels.json`: it notes whether each trade opened
   in a calm, middle or wild market. Information only, since 25 Dec: the bot never sees it, and it plays no part in the step 9 grade.
3. Carry on with the search until there are 5 to 10 good teams ([workflow](docs/strategy-search.md)); 4 so far ([round 4](results/2026-12-25_Search_Round4.md)).
   Focus on teams that lean less on the Bitcoin bot, on any platform; next are players from other sources.

**Also open:** [PR 1](https://github.com/rudolphkritzinger/tradingbot1.0/pull/1) (US500 data check and loader, a research PR) has been open since 2026-12-14.
