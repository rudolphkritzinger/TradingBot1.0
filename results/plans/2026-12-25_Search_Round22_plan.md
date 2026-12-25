# Plan: search round 22, two prices for the same thing

Written 25 December 2026, before any result was seen. Script: `backtests/twin_round22.py`, data `backtests/twin_data.py`, judging of round 12. Every number here is Claude's choice unless it links to a source.

## In plain words
Some things are worth the same but trade in two places. A digital dollar should be worth a dollar. Alphabet has two kinds of shares that own the same company. When fear or a large order pushes the two prices apart, we buy the cheap one, sell the dear one where we can, and wait for them to meet. This doesn't care where Bitcoin or the stock market goes.

## The four players

| Player | What it does | Main setting | Two neighbours |
|---|---|---|---|
| Digital dollars below one dollar | buys any digital dollar on Binance that trades below one Tether dollar, sells within 0.2% of it | 0.5% below | 0.3%; 1.0% |
| Wrapped coins below their usual price | buys coins that stand for Bitcoin (WBTC), ETH (BETH, WBETH) or gold (PAXG) when they are cheap against the real thing, compared with their middle price of 30 days, and hedges with the real thing | 0.5% below | 0.3%; 1.0% |
| The same coin on two futures markets | Binance has one futures market paid in dollars and one paid in coins, each with its own fee. Sells where buyers pay the higher fee, owns the other, until the difference is gone | 10% a year apart over the past week | 5%; 20% |
| Two kinds of shares of one company | buys the cheap kind and sells the dear kind, for up to 40 sessions | 2.0 usual swings from the 60-day middle | 1.5; 2.5 |

That is 12 versions.

- **Lists:** every coin that Binance listed as one dollar and that has enough trade, dead ones included (TerraUSD fell to almost nothing in May 2022). 50 coins with two futures markets. 36 pairs of shares, written down from memory before any price was scored.
- **Decide, then trade:** always one hour (coins) or one close (futures and shares) later than the decision.
- **Hard limits:** at most a third of the money in one digital dollar or wrapped coin, sold when it has lost 10%. At most a fifth in one futures or share pair. At most $3 on each side per $1 of account.
- **Must trade enough:** $25,000 in a usual hour for coins (1 Bitcoin or 10 ETH for the wrapped ones), $2 million a day for each kind of share.
- **Costs per dollar traded:** coins 0.10%, the hedge 0.05%, each future 0.07%, each share 0.10%, and 1% a year for borrowed shares. Interest that the money would have earned as cash is taken off.

## Prices
- **Search:** 2017 to 2022. Digital dollars start in 2018, wrapped coins and futures pairs in late 2020. Risk is measured from a team's first trading day.
- **One check, only for a locked team:** 2023 to 2025.
- **Fees before July 2022** are not in Binance's files. I work them out with Binance's formula from five-minute prices. For July to December 2022, where both exist, the middle miss is 0.0017% a day. The largest misses are on the days FTX failed.
- **2026 stays locked.**

## Pass bar
Teams of 1 to 4 players that earn alone at double costs. At most 3 stars and 2 partners are locked.
- **Star:** at a 20% worst drop, 1.1 times holding the better of Bitcoin and the Nasdaq, 10% a year or more, ahead at double costs, half the neighbours ahead, ahead in 80% of reshuffled histories, and a gain for the risk of at least 0.70.
- **Partner:** gain for the risk 1.0, at double costs 0.7, middle neighbour 0.8, 0.30 or less with Bitcoin and with the Nasdaq, **and at least 5% a year above cash** within the $3 limit. The last line is new, because a very steady idea that earns 1% a year is of no use to us.

**The check, once:**
- Star: 1.1 times holding, ahead at double costs, ahead in 90% of reshuffled histories, every year positive.
- Partner: gain for the risk 0.7, at double costs 0.5, 0.30 or less with Bitcoin and the Bitcoin bot, makes the bot better, all years but one positive.
- A star counts towards the 5 to 10 teams only if it also beats the Bitcoin bot by 1.1 times at the same worst drop and moves with it at 0.60 or less.

**Luck:** the same search is repeated 40 times with players that earn nothing.

## Traps
- **"The same thing" can stop being the same.** TerraUSD was a dollar until it wasn't. The past holds few such deaths, so a steady line here looks safer than it is.
- **Memory:** I know TerraUSD died, that USDC recovered in 2023 and that staked ETH closed its gap. The list and limits are mechanical to keep that out, but not fully.
- **Closing prices are not offers.** In a panic the price you see may be gone an hour later, and the spread is wide.
- **Coin-paid futures** need coins as a deposit, which must be hedged too. That cost is not counted.
- **Platform:** Binance or a similar exchange for three players; South African access to coin-paid futures is not checked. A stock broker for the fourth.
- **At 10 to 100 times the size:** wrapped coins and small digital dollars break first, because they trade too little.
