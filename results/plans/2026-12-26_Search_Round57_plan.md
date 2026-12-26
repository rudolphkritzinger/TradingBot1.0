# Plan, search round 57: ETH that pays a reward inside the funding-fee trade

26 December 2026, written before any result. 2 versions, 1 main one.

**In plain words:** our fee player is like a landlord who owns a flat and collects rent. This time the flat also has a solar panel that earns a little by itself. The trade is the same, with a second income.

**The trade.** The fee player owns BTC and ETH and bets against their futures in equal amounts, so the price hardly matters, and collects the funding fee. We replace the plain ETH by staked ETH from Binance, which earns a reward for helping to run the network. The rest of the player stays the same.

**Why it could last.** The network must keep paying people who lock up their ETH, or it stops being safe. That is a rule of the network, not a pattern in old prices.

**Versions:** all of the ETH staked (main), half of it staked.

**Prices.** Binance's staked ETH against plain ETH, by the hour, `backtests/stake_data.py`:
- until May 2023: BETH, where the reward was paid out beside it and is not in the price. We assume 3.5% a year, which is a guess and not data. We also show the result with no reward at all.
- from 1 June 2023: WBETH, where the reward is inside the price. No assumption needed.

**Costs.** The usual costs of the fee player, plus 0.1% extra for going in, for the switch in 2023 and for going out. Also tested at double costs, and with prices taken 12 hours earlier.

**Bar, all of it, in both February 2021 to 2022 and 2023 to 24 December 2025:**
1. The fee player's income a year is at least 1.1 times the income with plain ETH, at normal and double costs.
2. Its gain for the risk is at least as good as with plain ETH, at normal and double costs. A staked coin that loses its peg on one day counts fully here.
3. In all four fixed teams that hold this player (first team + helper, team A, team C, no coin bot), growth at the same 20% worst drop doesn't fall.

**What a pass means.** Only that this version may join the paper race as a better version of an old player. It is not a fifth team. The funding fees of these years were seen before, the staked prices were not.

**Traps, written down first**
- The guess of 3.5% decides most of the first stretch, so read the line without a reward beside it.
- The daily close hides what happens within the day. On a crash day the staked coin can fall far below plain ETH for some hours, and an exchange may then sell us out. The lowest hours are printed for that reason.
- It adds a danger that price history can't show: the staking service itself can fail.
- 2026 stays closed.

Run: `python backtests/stake_round57.py --out /tmp/replay --stake /tmp/stake --run`
