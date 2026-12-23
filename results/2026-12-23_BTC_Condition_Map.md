# When does the Bitcoin trend bot win and lose? (2026-12-23)

**The bot does not lose because a market looks sideways when it enters. It earns most of its money there. Its weak spot is wild markets.**
A study of trades we already have, not a new test. Tries stay 388. 2026 not used. Script: `research/btc_condition_map.py`.
Trades: setting `n20_k4_sma200` in [`runs/2026-12-15_BTC_TRENDH4_v1b.json`](runs/2026-12-15_BTC_TRENDH4_v1b.json).

"R" = the amount risked on one trade. "PF" = money won divided by money lost.

## 1. The market at the moment of entry (what a bot could know)
| Market at entry | Share of days | Trades | PF | Total | 2018-21 PF | 2022-25 PF |
|---|---|---|---|---|---|---|
| Sideways | 52% | 259 | 1.82 | +119.4R | 2.13 | 1.57 |
| Trending | 48% | 165 | 1.31 | +30.0R | 1.40 | 1.24 |
| Quiet | 57% | 265 | 1.95 | +143.6R | 2.26 | 1.74 |
| Wild | 43% | 159 | 1.06 | +5.8R | 1.28 | 0.84 |

| Combined | Share of days | Trades | PF | Total |
|---|---|---|---|---|
| Sideways + quiet | 31% | 166 | 2.21 | +109.5R |
| Trending + quiet | 27% | 99 | 1.55 | +34.2R |
| Sideways + wild | 21% | 93 | 1.18 | +10.0R |
| Trending + wild | 22% | 66 | 0.88 | -4.1R |

- A gap in average result as big as quiet against wild appears by luck about 4% of the time. For sideways against trending it is about 32%, so
  that one may be nothing.
- **Why:** big trends start from calm, flat markets. By the time a market looks trending, part of the move is gone.

## 2. The same months, labelled afterwards (what a chart shows in hindsight)
| Calendar months | Months | Bot's total | Losing months |
|---|---|---|---|
| Straightest third | 32 | +172.4R | 3 |
| Middle third | 31 | +16.9R | 15 |
| Most sideways third | 31 | -40.0R | 23 |

So Rudolph's observation is right: the bot does lose in sideways months. But we only know a month was sideways when it is over. The trendiness known at
the start of a month did not point to more of the same (correlation -0.27; 1 = always the same, 0 = no link, below 0 = tends to reverse).
The bot had 41 losing months out of 94, -89.3R together.

## 3. Did any older test earn when the bot lost?
Best setting (100+ trades) of each older test. All of them failed the fixed bar. Add-up of their trades in the bot's losing months:

| Older test | Its PF | In the bot's losing months | PF at double costs |
|---|---|---|---|
| Gold Asia drift | 1.15 | +29.4R | 1.03 |
| Gold trend | 1.07 | +24.0R | 0.93 |
| Gold London breakout | 1.05 | +17.9R | 0.95 |
| US500 noise momentum (2024-25 only) | 1.35 | +9.1R | 1.20 |
| Turn of month | 1.21 | +5.0R | 1.07 |
| BTC Monday, weekend momentum, 24 h | 1.29 | +1.9R | 1.14 |
| US500 gap fade, 5 days (2024-25 only) | 1.42 | +1.0R | 1.25 |
| Index dip-buy | 1.19 | -10.7R | 1.09 |

None is a ready defender. The gold tests helped most, but they barely make money and lose their edge at double costs. Monday momentum and the gap fade added almost nothing.

## What this means
1. **Don't switch the trend bot off when the market looks sideways.** That would have skipped +119.4R of its +149.3R.
2. A defender should earn in months that turn out sideways, or in wild markets where the bot earns almost nothing.
3. Skipping wild markets in the trend bot looks tempting, but it was found on these same prices. It is a note for later, not a change to the demo bot.

## Limits
- Labels were fixed before looking: 30-day efficiency ratio (net move / sum of daily moves) and 14-day ATR in %, each against its own
  middle value of the previous 365 days. Other definitions could give other answers. 3 early trades have no label.
- A few giant trades carry the result. Without its 5 best trades the sideways group has PF 1.34, quiet 1.41 and wild 0.63.
- Quiet markets give a tight stop, so the same price move counts as more R.
- Early 2018 labels rest on little history (at least 30 days).
