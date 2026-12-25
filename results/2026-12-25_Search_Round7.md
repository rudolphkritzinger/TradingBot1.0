# Search round 7: five teams looked great on old prices, and all five missed the check

25 December 2026. [Plan](plans/2026-12-25_Search_Round7_plan.md) · script `backtests/team_round7.py` · numbers: [old prices](2026-12-25_Search_Round7_practice.json), [check](2026-12-25_Search_Round7_check.json) · extra look: `research/team_round7_details.py`

## In plain words
Eight new players joined the audition. In practice they lifted many teams far above our first team. In the real match, the star newcomer earned nothing, and every team fell behind the Bitcoin bot, or leaned too much on the ETH bot.

## Result
99,302 teams on July 2018 to 2022, 65,478 of them without a coin bot. Five were locked, and each took its one check on 2023 to 2025. **None passed.** Growth a year at the same 20% worst drop:

| Team | Old prices | 2023 to 2025 | Without its coin bot, 2023 to 2025 |
|---|---|---|---|
| 1. ETH bot, month-end bonds, other coins' fees, coins in uptrends, near against far fear, S&P 500 around month end | 79.2% | **27.0%** | 16.0% |
| 2. ETH bot, index dips, other coins' fees, strongest sectors, near against far fear, S&P 500 around month end | 69.2% | **38.2%** | 9.3% |
| 3. ETH bot, other coins' fees, coins in uptrends, strongest sectors, near against far fear, takeover fund | 52.2% | **35.7%** | 12.9% (drop 10.2%) |
| 4. ETH bot, gold trend, index dips, Bitcoin and ETH fees, near against far fear, S&P 500 around month end | 54.6% | **51.4%** | 21.1% (drop 14.2%) |
| 5. Bitcoin bot, coins in uptrends, strongest sectors, near against far fear, S&P 500 around month end | 74.3% | **28.8%** | 11.1% |
| *Bitcoin bot alone* | *32.5%* | *42.1%* | |
| *Holding Bitcoin* | *7.9%* (best of Bitcoin and Nasdaq) | *42.2%* | |
| *First team* | *44.6%* | *83.9%* | |

- **Team 4 came closest.** It beat the bot and holding, also at double costs and half fees, and made money every year. It missed three lines: 72% of reshuffled histories (needed 90%), 0.81 with the ETH bot (limit 0.60), and behind holding without the ETH bot. Most of its gain came in 2025 (+124%).
- All five made money in every year.
- With the size fixed beforehand, the five made 24.7% to 49.0% a year, with worst drops of 12.2% to 27.2%.

## Why they fell back
Gain a year per unit of size, above cash:

| Player | Old prices | 2023 to 2025 |
|---|---|---|
| Near against far fear | +14.9% | **-0.8%** |
| S&P 500 around month end | +4.6% | **+0.3%** |
| Other coins' fees | +12.0% | +5.4% |
| Coins in uptrends | +57.6% | +35.3% |
| Bitcoin bot | +4.7% | +5.3% |

Near against far fear was in all five teams. Much of its gain on old prices came in 2020, the year of the crash: +46.5% in a separate calculation.

## The new players on their own (July 2018 to 2022, above the cash rate)
| Player | Total | At double costs |
|---|---|---|
| Near against far fear | +89.3% | +89.1% |
| Near against far oil | +23.1% | +20.4% |
| S&P 500 around month end | +21.0% | +19.7% |
| S&P 500, less when wild | +20.4% | +20.2% |
| Professional trend funds | +5.0% | +4.9% |
| Takeover fund | +0.9% | +0.9% |
| Twin funds | +0.9% | +0.0% |
| Strong against weak countries | -5.6% | -6.2%, so left out |

## What this says about the search itself
Rounds 6 and 7 gave six teams under the rules on leaning less, and **0 of 6 passed**. Trying many thousands of mixes on the same four and a half years mostly finds what happened to work in those years.
The luck count (0 of 40 searches locked a team) did not warn us, for the second time. It shows that the teams were really good on old prices, not that they stay good. **More mixes on this window are unlikely to help. More years are.**

## What was checked
- Hiding the future changes nothing in any player's past.
- A separate calculation of near against far fear gave +76.7% (with sizes left to drift during the month), and of the month end +22.0%.
- 2026 was not used. The check years stay closed for the players no locked team used: near against far oil, twin funds, less when wild, countries and trend funds.

## Next
Round 8: teams with no coins at all, on much longer history, 2008 included. The Bitcoin bot can't be the yardstick there, because it has no prices that old.
