# Search round 51: a bot that improves on a strong fund. Holding it more cleverly failed, the Bitcoin bot beside it passed

26 December 2026. Rudolph's idea. Plan: [round 51](plans/2026-12-26_Search_Round51_plan.md) · scripts `backtests/better_fund_round51.py`, `research/better_fund_details.py` · numbers: [part A, 1966 to 2012](2026-12-26_Search_Round51_practice.json), [part A, the check](2026-12-26_Search_Round51_check.json), [part B](2026-12-26_Search_Round51_bot_beside.json), [examples](2026-12-26_Search_Round51_bot_beside_examples.json)

## In plain words
Can we turn 40% into 50%? **Yes on old prices, by adding a second earner next to the fund, not by timing the fund.** The Nasdaq fund made 33.0% a year in 2023 to 2025, and 45.4% with the Bitcoin bot trading beside it. The worst drop stayed about the same. Stepping out of the fund in bad times helped until 2012 and hurt afterwards.

## Part B: the Nasdaq fund with the Bitcoin bot beside it. Passed, on years already seen
The whole account stays in the fund. The bot trades beside it and risks 0.43% of the account per trade. That size was set on 2013 to March 2018 and never changed.

| Plain result a year, worst drop | Fund alone | Fund + bot | Plain Bitcoin instead of the bot |
|---|---|---|---|
| 2013 to March 2018 | 21.1%, 16.1% | **43.2%**, 14.5% | 37.9%, 16.5% |
| March 2018 to 2022 | 11.7%, 35.0% | **21.1%**, 34.5% | 14.6%, 40.7% |
| 2023 to 2025 | 33.0%, 22.8% | **45.4%**, 23.5% | 39.6%, 24.3% |

| At the same 20% worst drop | Fund alone | Fund + bot | Times the fund (needed 1.25) | Double costs | Bot at a third / equal size | Ahead in reshuffled histories (80%) |
|---|---|---|---|---|---|---|
| 2013 to March 2018 | 26.7% | 64.0% | **2.40** | 61.1% | 50.6% / 113.6% | 100% |
| March 2018 to 2022 | 6.2% | 11.1% | **1.79** | 10.4% | 9.5% / 15.7% | 99% |
| 2023 to 2025 | 21.9% | 29.9% | **1.36** | 28.9% | 27.3% / 37.1% | 93% |

**Every line of the plan is met.** It beat the fund in all 13 years, but in 2022 only by 0.4 points: -32.1% against -32.5%.

### What it doesn't do
- **It doesn't soften a crash.** The fund's own falls stay. In March 2018 to 2022 the worst drop was 34.5%.
- **The bot alone is still better for its risk:** 42.1% a year at a 20% worst drop in 2023 to 2025, against 29.7% together. So this is a better way to own a fund and not a fifth team.
- **The extra shrinks:** from 22 points a year in 2013 to 2018, to 9, to 12.
- **No unseen years were left.** The bot's rules were never picked on 2013 to March 2018, but everything after that was seen. If the bot's edge isn't real, the extra is gone.

### Examples, picked with hindsight, so they prove nothing
| Plain result a year in 2023 to 2025 | Fund alone | Fund + bot |
|---|---|---|
| Chip fund (SMH) | 53.3% | 67.7% |
| AI fund (AIQ) | 36.6% | 49.3% |
| Robots and AI fund (BOTZ) | 21.3% | 32.6% |

BOTZ lost 2.7% a year in March 2018 to 2022, with a worst drop of 55.5%. Hot themes can do that.

## Part A: hold the strong funds more cleverly. One locked, and it missed its check
Growth a year above cash, at the same 20% worst drop:

| | 1966 to 2012 | Check: 2013 to 2025 |
|---|---|---|
| Just hold the five strongest | 1.0% | **3.7%** |
| Brake (only above the 200-day average) | 1.5% | **2.4%** |
| Beats the same moves at random times | 98% | 39% |

- The brake helps in long crashes. Since 2013 the falls were short, so it sold low and bought back higher. [Round 8](2026-12-25_Search_Round8.md) found the same for other groups.
- Holding more in calm times added nothing: 1.06 times the fund on the old years, and less than the fund from 1989 on.
- **Picking last years' best funds wasn't great either.** The five strongest earned 0.47 for their risk in 2013 to 2025.

## What was checked
- Hiding the future changes nothing, for all 9 versions of part A.
- The bot's results for 2013 to March 2018 come close to the earlier exam (about $10,770 from $100 against $10,074, because days are added up a little differently here).
- A plain day-by-day recalculation of part B gives 43.1%, 21.1% and 45.1%. The small differences come from how the cash rate is handled.
- **Luck, part A: 3 of 40** searches with random timing locked something.

## What it means
**Part A: Drop.** 2013 to 2025 is now used for the yearly strongest funds. **Part B: Potential,** and it joins the [paper race](../docs/paper-race.md) on 1 January as the seventh runner. Still four teams.

**What a build would need:** a broker account that holds the fund and allows the bot's margin, or two accounts topped up from each other. The project's rules ask for a hard stop on everything, and a fund that is never sold has none. That choice is Rudolph's before any build.
