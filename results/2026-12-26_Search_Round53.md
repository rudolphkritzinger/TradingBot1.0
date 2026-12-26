# Search round 53: more earners beside the Nasdaq fund and the bot. Passed on years already seen, joins the paper race

26 December 2026. Plan: [round 53](plans/2026-12-26_Search_Round53_plan.md) · script `backtests/beside_round53.py` · numbers: [all versions](2026-12-26_Search_Round53.json) · second calculation and single years: `research/beside_round53_details.py`

## In plain words
The Nasdaq fund stays, and more earners run beside it: your Bitcoin bot, the ETH bot, funding fees and the new-coins helper. Together they earned much more than the fund with only the Bitcoin bot, with about the same worst drop. **It isn't proof:** we picked these earners because they did well in these same years.

## The full mix in plain money, interest and dividends included
| | July 2020 to 2022 | Worst drop | 2023 to 2025 | Worst drop |
|---|---|---|---|---|
| Nasdaq fund alone | 3.7% a year | 35.0% | 32.9% a year | 22.8% |
| Fund + Bitcoin bot (round 51) | 8.7% | 34.5% | 45.1% | 23.5% |
| Fund + ETH bot, fees, helper, **without the Bitcoin bot** | 31.0% | 34.6% | 58.2% | 22.1% |
| **Fund + all four** | **37.1%** | 34.5% | **72.3%** | 21.7% |

## Every version, growth a year above cash at the same 20% worst drop
| Added | To fund + bot, 2020 to 2022 | 2023 to 2025 | To the fund alone, 2020 to 2022 | 2023 to 2025 |
|---|---|---|---|---|
| Nothing | 5.2% | 30.3% | 2.5% | 22.5% |
| ETH bot | 10.1% | 39.6% | 7.3% | 31.6% |
| Funding fees | 10.7% | 35.2% | 7.8% | 26.8% |
| New-coins helper | 8.5% | 38.5%, **missed:** ahead in 79% of reshuffles, 80% needed | 5.8% | 28.1% |
| All three | 19.5% | 56.3% | 16.4% | 43.8% |
| *Bitcoin bot alone, same drop* | *17.8%* | *42.1%* | | |

Seven of eight versions met every line of the plan. The full mix was ahead of fund + bot in 100% and 97% of reshuffled histories, and stayed ahead at double costs, with half the fees and at both neighbouring sizes.

## Why this isn't a fifth team yet
- **All years were seen.** The ETH bot, the fees and the helper were chosen earlier because they did well up to 2025. A pass was likely, as the plan said.
- **The old years hang on 2021.** In that year the fees alone added 16.5% of the account. In 2022 they added 0.7%, and the mix still lost 31% above cash, because the fund is never sold.
- **2025 was the weakest year:** the helper lost 4.3% and the Bitcoin bot added 2.6%.
- It moves with the Bitcoin bot at 0.26 and 0.48 (limit 0.60) and beat the bot at the same drop by 1.10 and 1.34 times. So it would fit the numbers for a team, if new prices agree.

## Before anything could be built
- **It doesn't fit in one account.** The fund needs a stock broker. The bots, fees and helper need a crypto exchange or Exness. Money would have to sit in two or three places, and the test assumes it can be moved between them every day.
- **Borrowing:** the fund takes the whole account, so the coins for the fees (half the account) are bought with borrowed money. I charged 1% a year above cash, which is a guess. Whether brokers and exchanges allow all of it at once is not tested.
- **No hard stop:** a fund that is never sold breaks the project's own rule. Rudolph has to decide on that first.
- **At 10 to 100 times the size,** the new-coins helper would hurt first, because small coins are thinly traded.

## Paper race
**"Nasdaq fund + four"** joins as the eighth runner, locked today before any price of the race exists: [lock file](2026-12-26_Paper_race_lock_mix.json). It has to beat the simpler fund + bot for its risk. With no real edge in the additions it would still pass 38% of the time, so one year says only a little.

Rehearsed on freshly downloaded prices for 2023 to 2025, it matches: +112% in 2023, +77% in 2024 and +44% in 2025, interest included.
