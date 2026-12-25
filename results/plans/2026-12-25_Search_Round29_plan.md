# Plan: search round 29, own Bitcoin going by what its owners do

Written 25 December 2026, before any result was seen. Script: `backtests/chain_round29.py`. Every number here is Claude's choice unless it links to a source.

## In plain words
Every Bitcoin payment is written in a public book. Nobody can see names, but everybody can see whether old coins start moving, whether more people use the network, whether miners switch machines on or off, and whether big wallets fill up. With shares you never get to see this. We own Bitcoin when these records look healthy and hold cash when they don't. The price itself isn't used, so this is a different kind of idea from the Bitcoin bot, which follows the price.

## The four players

| Player | Owns Bitcoin while | Main setting | Two neighbours |
|---|---|---|---|
| Old hands sit still | the share of coins that moved in the last month is not among the highest quarter of its own past | past 730 days | 365; 1,095 |
| More users | the number of addresses in use, averaged over 30 days, is above its longer average | 365 days | 180; 730 |
| Miners add machines | the network's computing power, averaged over 30 days, is above its 60-day average | 30 against 60 | 20 against 40; 45 against 90 |
| Big wallets fill up | wallets with 100 to 10,000 coins hold a larger share than some time ago | 90 days ago | 45; 180 |

That is 12 versions. A team owns Bitcoin for the share of its players that say yes. Nothing is ever sold short.

- **Decided on Sunday,** from records up to Saturday, traded at Monday's midnight close (UTC).
- **Costs, worked out before building on it:** 0.10% for every purchase or sale. The players trade 0 to 8 times a year, so costs stay under 1% a year.
- **No hard stop yet.** A bot built on this would need one, and a daily loss cap and a kill switch. This round only asks whether the idea is worth that.

## Prices and records
- **Search on two separate stretches:** January 2013 to March 2018, and April 2018 to 2022. A team must pass on both, as every coin idea must since [round 23](../2026-12-25_Search_Round23.md).
- **One check, only for a locked team:** 2023 to 2025. Other Bitcoin ideas were scored there, but none that uses these records ([price ledger](../../docs/price-ledger.md)).
- **2026 stays locked.** The files contain 2026, and the script drops it while reading.
- Prices are Bitstamp's. The records come from one public dataset, and I compared its number of users with a second one: on 11 days compared they agree within 5%.

## Pass bar, on both stretches
Teams of 1 to 4 players, at most 3 locked. At a 20% worst drop:
- growth at least 1.1 times holding Bitcoin, and at least 10% a year,
- gain for the risk 0.70 or more,
- ahead of holding at double costs,
- at least half the neighbours ahead of holding,
- **better timing than luck:** beats 80% of 1,000 copies of itself with the buying and selling moved to other dates,
- ahead of holding in 80% of reshuffled histories.

**The check, once:** the first three lines, better timing than 90% of the copies, and a profit in every year.
**To count towards the 5 to 10 teams,** it must also grow 1.1 times as fast as the Bitcoin bot at the same worst drop, and move with it at 0.60 or less.

**Luck:** the same search is repeated 40 times with players whose dates are moved by chance.

## Traps
- **Few decisions:** at 1 to 5 trades a year, ten years hold only a few dozen. That proves little, whatever the numbers say.
- **I know this history.** These records are famous because they looked right at past tops and bottoms.
- **Owning Bitcoin most of the time** makes any player look good in 2013 to 2017. The line on luck is there for that.
- **The world changed:** since 2024 funds hold many coins in a few wallets, and people trade without touching the network. So users and wallets may mean less now.
- **Records can be corrected later.** I can't check how they looked on each day.
- **At 10 to 100 times the size:** no problem. Bitcoin is large, and we'd trade a few times a year.
