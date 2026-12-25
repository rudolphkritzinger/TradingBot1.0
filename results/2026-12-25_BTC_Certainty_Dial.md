# When is it safe to turn the BTC bot's risk up to 5%?

Run 2026-12-25. [Plan](plans/2026-12-25_BTC_Certainty_Dial_plan.md), written first, with two additions, each committed before its own runs. Scripts: `backtests/btc_certainty_dial.py`, then `backtests/btc_certainty_ladder.py`.
Numbers: [signals](2026-12-25_BTC_Certainty_Dial.json), [bet ladders](2026-12-25_BTC_Certainty_Ladder.json). 2026 prices not used. No strategy setting changes, so the tries count stays 480. This is 20 signals and 198 bet ladders on top of it.

**In plain words:** we checked 20 "weather reports" to see which one tells good trades from bad ones. Calm markets are good and wild markets are bad, on Bitcoin and on 15 of 16 other coins.
But even in calm weather the bot loses about 2 trades out of 3. So 5% is not proven safe yet. The clearest win is the opposite move: bet much less when the market is wild.

**Status:** research only. The demo bot is unchanged. By the bar set in advance, **none of the 20 signals passed**. Calm markets came closest: they beat 89% of luck on Bitcoin, and 95% was needed.

**Update, same day:** the 2026 check in section 5 ran once and missed ([check](2026-12-25_Calm_2026_check.md)). The idea is dropped.

"R" = the amount risked on one trade. "Weak edge" = the bot as good as in 2026, not as good as its backtest.

## 1. The answer on 5%
Each row: normal trades 2.5%, trades shrink to fit 3x the account unless noted, 10,000 random three-year runs, no daily cap or kill switch.

| Bet per trade | Growth a year, weak edge | Runs that halve | Bad-luck drop (1 in 20) | Growth a year, backtest edge | If calm means nothing: growth / runs that halve | Passes the four safety rules |
|---|---|---|---|---|---|---|
| 2.5% on every trade | 11.5% | 16.7% | 58.9% | 46.8% | - | yes |
| 2.5%, but 0.5% in the wildest third | 17.5% | 7.0% | 52.1% | 50.0% | 9.7% / 10.0% | yes |
| 3% calmest third, 2.5%, 0.5% wild | 19.4% | 12.9% | 57.0% | 56.2% | 9.7% / 17.5% | yes |
| 4% calmest tenth, 2.5%, 0.5% wild | 22.3% | 15.6% | 58.5% | 61.9% | 9.4% / 21.9% | yes |
| **5% calmest tenth, 2.5%, 0.5% wild** | 23.9% | 22.8% | 62.5% | 66.6% | 8.4% / 32.8% | yes |
| 5% calmest third, 2.5%, 0.5% wild | 20.0% | 48.1% | 72.8% | 69.9% | - | no |
| 5% calmest tenth, 2.5%, 0.5% wild, today's 3x rule | 4.1% | 30.9% | 66.6% | 29.5% | - | no |
| 5% on every trade, no size limit | 11.4% | 86.4% | 84.9% | 83.0% | - | no |

- **5% on every trade is never safe.** Making the winners six times bigger still didn't fix it. The problem is the win rate: 35.1% of trades win. A flat 5% would need about 41% with the backtest's
  average result, or 52% with the weak edge. (A simple coin-toss account.)
- **5% in only the calmest tenth can pass, on two conditions:** the bet drops to 0.5% or less in wild markets, and the calm effect is real. If calm means nothing, 1 run in 3 loses half the account.
- **Today's 3x rule spoils it.** Calm markets have tight stops, so 5% there makes huge trades. The bot refuses 32 of the 92 calmest trades at 5%. Shrinking them to fit works; refusing them doesn't.
- **36 versions with a 5% step were tried in the last round: 4 pass the safety rules, 0 stay safe if calm means nothing.** All 36 versions in the round before failed.

## 2. What tells certain from uncertain
Sorted by how well each held up on the 16 other coins (6,765 trades). "Beats luck" = better than the same dial moved to random trades.

| Signal | "Certain" when | Bitcoin: average trade, certain / uncertain | Beats luck | 16 coins: certain / uncertain | Beats luck | Coins better, of 16 | Tests passed |
|---|---|---|---|---|---|---|---|
| Wildness (14-day range) | calm | +0.55R / -0.05R | 89% | +0.27R / -0.10R | 100% | 15 | BDEF |
| Wildness rising or falling | falling | +0.75R / +0.23R | 75% | +0.24R / -0.02R | 100% | 13 | DEF |
| Unsteady daily range | steady | +0.56R / +0.36R | 94% | +0.21R / -0.00R | 100% | 11 | DEF |
| Coins moving together | loosely | +0.59R / -0.03R | 80% | +0.15R / -0.04R | 100% | 13 | DEF |
| Width of the 20-bar box | narrow | +0.41R / +0.66R | 81% | +0.18R / -0.04R | 100% | 12 | DE |
| Losing streak | long | +0.32R / +0.54R | 76% | +0.18R / +0.03R | 100% | 12 | D |
| Volume | low | +0.53R / +0.19R | 58% | +0.20R / +0.02R | 99% | 9 | F |
| Last 10 trades | poor | +0.62R / -0.06R | 91% | +0.19R / +0.06R | 94% | 10 | EF |
| Coins trending the same way | few | +1.40R / +0.23R | 99% | +0.24R / +0.09R | 76% | 5 | ABEF |
| ETH trending the same way | no | +0.76R / +0.21R | 100% | +0.12R / +0.09R | 78% | 8 | ABEF |
| Days since the last trade | few | +0.13R / +0.36R | 82% | +0.08R / +0.07R | 76% | 7 | E |
| Drop from the peak | deep | +0.93R / -0.19R | 100% | +0.12R / +0.05R | 69% | 8 | ABEF |
| Distance from the one-year high | near | +0.17R / +0.15R | 66% | +0.13R / +0.10R | 56% | 5 | - |
| Distance from the 200-bar average | close | -0.54R / +0.28R | 96% | +0.14R / +0.13R | 34% | 6 | AEF |
| Distance from the 200-day average | close | +0.28R / +0.27R | 81% | +0.10R / +0.14R | 46% | 8 | - |
| Weekend or weekday | weekday | +0.36R / +0.39R | 33% | +0.10R / +0.18R | 22% | 6 | - |
| Straightness of the last 30 days | sideways | +0.51R / +0.04R | 82% | +0.06R / +0.15R | 9% | 3 | BF |
| Size of the last bar | big | +0.45R / +0.09R | 74% | +0.05R / +0.16R | 3% | 3 | F |
| Buy or sell | buy | +0.59R / +0.12R | 88% | +0.12R / +0.11R | 14% | 1 | EF |
| Last 30 days' move | small | +0.01R / +0.15R | 70% | -0.12R / +0.14R | 3% | 3 | F |

- **The signals that looked best on Bitcoin were flukes.** Betting more after a deep drop, or when few coins agree, beat 99% of luck on Bitcoin and did nothing on the other coins.
- **Calm passed four of six tests** (both halves of the years, the coins, the neighbours, the account) and missed the two luck tests on Bitcoin. Its Bitcoin gap is large (+0.55R against -0.05R),
  but 427 trades are few: a gap under about 0.82R could easily be missed.
- Five of the six signals that passed on the coins describe the same thing: a quiet, narrow, steady market. The sixth is a long losing streak, but on Bitcoin it pointed the other way.
- One study of crypto trends found the same: [5.46% a week in calm periods against 2.27% in wild ones](https://www.cambridge.org/core/services/aop-cambridge-core/content/view/S0022109024000747). It ranks coins against each other, so it is related, not identical.

## 3. Does the effect fade gradually? Yes, mostly
1 = calmest tenth of the past year, 10 = wildest. Trades in brackets.

| Tenth | Bitcoin | 16 coins | Coins 2018-21 | Coins 2022-25 |
|---|---|---|---|---|
| 1 | +0.96R (92) | +0.45R (1,247) | +0.69R | +0.31R |
| 2 | +0.23R (49) | +0.15R (820) | +0.19R | +0.11R |
| 3 | +0.31R (54) | +0.13R (720) | +0.22R | +0.05R |
| 4 | +0.29R (30) | +0.03R (675) | +0.12R | -0.04R |
| 5 | +0.33R (33) | +0.02R (587) | +0.06R | -0.02R |
| 6 | +0.58R (27) | +0.12R (510) | +0.39R | -0.10R |
| 7 | +0.07R (43) | +0.07R (535) | +0.38R | -0.17R |
| 8 | +0.20R (35) | -0.12R (520) | +0.20R | -0.35R |
| 9 | -0.28R (30) | -0.03R (483) | +0.28R | -0.31R |
| 10 | +0.02R (30) | -0.13R (582) | -0.09R | -0.16R |

- **Calm trades don't win much more often on Bitcoin** (35.1% against 32.4%). They win bigger. That is why the losing streaks stay, and why 5% stays dangerous.
- A separate check from the raw prices, with its own code (`research/btc_calm_recheck.py`), found the same 208 calm and 102 wild trades.
- Without its five best trades, the calm third averages +0.18R (overnight fee included) and the wild third -0.34R. So a few big trends carry much of the calm result.

## 4. Other ideas tried
| Account brake, at the same bad-luck drop as a flat 2% | Growth, weak edge | Growth, backtest edge |
|---|---|---|
| Flat 2% | 10.0% | 37.8% |
| half size below -10% | 6.8% | 34.5% |
| half size below -20% | 5.2% | 37.0% |
| half size below -30% | 7.0% | 45.1% |
| 1.5x at a new peak | 9.1% | 36.8% |
| 1.5x below -10% (extra) | 11.5% | 35.0% |
| 1.5x below -20% (extra) | 10.2% | 32.1% |
| 1.5x below -30% (extra) | 9.6% | 33.3% |

- **Halving the bet after losses didn't help.** The account climbs back more slowly, for the same drop.
- **Betting more after losses is a trap.** One version gained 1.5 points on the weak edge and lost 2.8 on the backtest edge. That is how grid bots start. It wasn't in the plan, and I don't suggest it.
- **Picking the best signal blind each year** beat flat betting in 4 of 5 years and so passed its own test. But it picked two signals that failed on the other coins, so I don't trust it.
- **One calm score** (five calm signals averaged) beat 99.6% of luck on Bitcoin. It was put together after seeing the coins, so it is a lead, not proof.

## 5. What to do with it
1. **Test calm on prices nobody has sorted this way:** 2026, on the 15 other coins still trading (EOS is gone), once. Bar: calm trades beat wild ones, better than 90% of luck, on 10 or more coins. This needs Rudolph's yes.
2. If it passes, draft a "calm dial" for the demo: normal bet unchanged, a fifth of it in wild markets. That is the part that also holds up if calm means less than it seems.
3. 5% in the calmest tenth comes after that, and only if demo trades show the same gap.

## Limits
- **Safe here means "at most 1 run in 4 loses half the account".** Many people would call that unsafe.
- 67 of the 162 ladders in the last round passed all four checks. They are variations on one finding, not 67 proofs.
- The coins move together and their costs are assumed. Bitcoin's calm trades were already known to be better ([condition map](2026-12-23_BTC_Condition_Map.md)), so Bitcoin is not fresh evidence.
- The weak edge shrinks all winners equally, so it keeps the calm effect. The "calm means nothing" column covers the opposite case.
- Prices that jump past the stop hurt most on the biggest trades, which are the calm ones. The 3x size limit has to stay.
- **At 10 to 100 times the size,** the calm trades hit slippage first, because they are the largest.
