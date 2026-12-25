# Plan: search round 9, selling insurance with a limited loss

Written 25 December 2026, before any result was seen. Scripts: `backtests/option_round9.py`, data `backtests/option_data.py`.
Rudolph: "Test as many theories as necessary till you find something", on any platform, without leaning heavily on the Bitcoin bot. There are 4 teams so far.

## In plain words
Investors pay for insurance against a fall in the stock market, and often pay too much. We play the insurance company. To avoid ruin, we always buy a cheaper, further-away insurance ourselves. So the most a position can lose is known on the day we open it. That is a hard stop that a price jump can't break.

## The eight players
All use options on SPY, the biggest S&P 500 fund. New positions open once a week at the close and run out by themselves. The numbers are how likely the option is to pay out, roughly.

| Player | Rule |
|---|---|
| Sell a month of insurance | Sell a put that pays out about 25% of the time, buy one that pays out about 10% of the time, 30 days |
| The same, only when fear is dear | Only when the VIX is 15% or more above the market's own ups and downs of the past 20 days |
| The same, only after a fall | Only when SPY fell more than 2% in 5 days |
| Sell a week of insurance | The same with 7 days |
| Sell insurance on both sides | The first player, plus the mirror image above the price |
| Sell near, own far insurance | Sell a 30-day put (35%), own the 60-day put with the same strike |
| A year's call instead of the fund | Each month buy a one-year call (70%), sell it after half a year. The loss stops at the price paid |
| Call spreads in an uptrend | Above the 200-day average: buy a 30-day call (50%), sell a further one (25%) |

Each has two other settings (24 versions in all). Those only test the neighbourhood; they can't be picked.

**Costs:** sell at the bid, buy at the ask, plus $0.65 per contract. Double costs: the full gap twice, and $1.30.

## Size
One position may lose at most **2.5% of the account**, Rudolph's highest normal risk. About four monthly positions overlap, so a crash can hit four at once.

## Split
2010 to 2019 picks. 2020 to 2025 checks once: it has the 2020 crash, the 2022 fall and the shocks of August 2024 and April 2025. Nobody here has scored option prices before, so both stretches are fresh. How markets did is public knowledge.

## Pass bar on old prices, teams of 1 to 3 players
| | Group 1: a team by itself | Group 2: a partner for the bot |
|---|---|---|
| Must | grow 1.1 times holding SPY and the Nasdaq fund at the same worst drop (20% at most), and 10% a year | earn at least 1.0 for the risk taken (gain divided by swings, a year) |
| Double costs | still ahead of holding | at least 0.7 |
| Neighbours | half or more ahead of holding | middle one at least 0.8 |
| Luck | ahead in 80% of 1,000 reshuffled histories | moves with stocks at 0.60 or less |

At most 3 of group 1 and 2 of group 2 are locked, no two moving together above 0.80. Then 40 searches with players that earn nothing.

## One check on 2020 to 2025
- **Group 1:** 1.1 times holding at the same drop, ahead at double costs, 90% of reshuffled histories, a profit in 5 of 6 years. It counts towards the 5 to 10 teams only if it also grows 1.1 times the Bitcoin bot at the same drop, and moves with it at 0.60 or less.
- **Group 2:** at least 0.7 for the risk taken (0.5 at double costs), 0.60 or less with stocks, 0.30 or less with the bot, a profit in 5 of 6 years, and half bot, half partner pays better for the risk than the bot alone. **It does not count towards the 5 to 10**; it can join the next team search.

Any miss is a miss.

## Data check, done before this plan
Two free sources that agree: on 2019 their middle prices differ by 2.5 cents in the middle case. 13 days are missing in 2010 and 2011 and 16 in 2025. Early on, only about half the days have a 30-day option.

## Platform
Interactive Brokers offers US options and [accepts South Africans](https://sashares.co.za/interactive-brokers-review/). Not confirmed: permission for spreads. Not possible on Exness or MT5.

## Traps
- **Many small wins, a few full losses.** Ten quiet years can hide the one that matters.
- Real SPY options can be exercised early, above all around dividends. That is not in the test.
- Closing prices only. Within the day it can look much worse.
- One SPY spread can lose several hundred dollars, so 2.5% needs an account of some $20,000 or more. That is an estimate.
- At 10 to 100 times the size, SPY options are deep enough; the far, cheap ones would suffer first.
- 2026 stays locked.
