# Plan: search round 11, buy some US stocks and sell others short

Written 25 December 2026, before any result was seen. Scripts: `backtests/stock_round11.py`, data `backtests/stock_data.py`.
Rudolph wants teams that don't lean on the Bitcoin bot. There are 4 teams so far, and rounds 8 to 10 showed that ideas which own the stock market in another form lose to holding it.

## In plain words
We bet on differences instead of direction. We buy about 50 stocks and bet against about 50 others with the same amount of money. If the whole market falls, the losses on one side are roughly paid by the other. We only earn if we picked the right side.

## The eight players
The list is the 500 most traded US companies at each month end, with a price above $5. Each player buys the best tenth and sells the worst tenth.

| Player | Reason it might work | Rule |
|---|---|---|
| A week's losers against winners | People sell in a hurry and overdo it | Past 5 days, held 5 days |
| The same, without big news or volume | A fall without news is more likely to be haste | Leaves out stocks with a big day in those 5 days |
| A month's losers against winners | The same, slower and cheaper | Past 21 days, held about 4 weeks |
| Ride big news for weeks | People react too slowly to earnings and other news | A day 3 times wilder than usual on twice the volume; follow it for 40 days |
| Calm against wild stocks | People overpay for lottery tickets | Ups and downs of 126 days |
| Strong against weak | Slow reaction to company progress | Rise over a year, without the last month |
| Near against far from the year's high | People hesitate to buy at a high | Distance to the 252-day high |
| No jumps against big jumps | People chase stocks that just jumped | Biggest single day in 21 days |

Each has two other settings (24 versions in all) that only test the neighbourhood and can't be picked. The slower players swap a quarter of their stocks each week.

## How it is counted
- Decide at the close, trade at the next open. What is left of the market's own move is hedged with SPY, using only the past 63 days.
- **Costs:** 0.05% of every dollar traded, plus 0.5% a year for borrowing the stocks sold short. The double-cost test doubles both. That fits our [spread check](../2026-12-23_SmallMid_cost_check.md): stocks trading over $100M a day cost a median 0.11% for a full round trip at 10:30 in 2025. The first minutes of the day are wider, and the borrowing cost is an assumption.
- Everything is above the cash rate. At most $2 on each side for every $1 in the account.
- Teams of 1 to 4 players, equal risk, set monthly.

## Split
2017 to 2020 picks (2016 is needed to warm up). 2021 to 2025 checks once.

**Not all fresh:** the stock picker, the stock trend test and the calm-against-wild fund used some of these years, so strong stocks and calm stocks have been seen in another form. Nobody here has scored these eight players.

## Pass bar on old prices
| | Group 1: by itself | Group 2: a partner for the bot |
|---|---|---|
| Must | grow 1.1 times holding SPY and the Nasdaq fund at the same worst drop (20% at most), and 10% a year | earn at least 1.0 for the risk taken (gain divided by swings, a year) |
| Double costs | still ahead of holding | at least 0.7 |
| Neighbours | half or more ahead of holding | middle one at least 0.8 |
| Other | ahead in 80% of 1,000 reshuffled histories | moves with stocks at 0.30 or less, up or down |

The partner limit on moving with stocks is stricter than in round 10 (0.60), because these teams are meant to be independent. At most 3 of group 1 and 2 of group 2 are locked, no two moving together above 0.80. Then 40 searches with players that earn nothing.

## One check on 2021 to 2025
- **Group 1:** 1.1 times holding at the same drop, ahead at double costs, 90% of reshuffled histories, a profit in 4 of 5 years. It counts towards the 5 to 10 teams only if it also grows 1.1 times the Bitcoin bot at the same drop and moves with it at 0.60 or less.
- **Group 2:** at least 0.7 for the risk taken (0.5 at double costs), 0.30 or less with stocks and with the bot, a profit in 4 of 5 years, and half bot, half partner pays better for the risk than the bot alone. It does not count towards the 5 to 10; it can join the next team search.

Any miss is a miss.

## Traps
- **Only four years to pick on.** That is short, and 2020 was extreme.
- **Betting against a stock can lose more than 100%.** In January 2021, GameStop rose more than tenfold in weeks. Spreading over 50 stocks limits that, but there is no hard stop in this test. A bot would need one.
- Some stocks can't be borrowed, or cost far more than 0.5% a year, above all the wild ones. That flatters "calm against wild" and "no jumps".
- Stock lists contain errors. Spin-offs, wrong splits and reused tickers were repaired from lists and by hand; two failed banks (SVB and Signature) are booked as a 99% loss.
- The opening price is not always the price you get.
- About 100 positions a day need a stock broker with an automatic interface, such as Interactive Brokers, and a five-figure account or bigger. Short selling permission for South Africans is not confirmed.
- At 10 to 100 times the size, the fast players suffer first, because their own trades move the opening price.
- 2026 stays locked.
