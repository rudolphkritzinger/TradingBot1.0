# Plan: search round 55, a volume knob for the teams

Written 26 December 2026, before any result was seen. Rudolph: "Go ahead with the volume knob test" (26 December). Script: `backtests/knob_round55.py`.

**In plain words:** we never bench a player. Once a month we turn each one's volume a little: down if it has been wilder than usual, up if it has done well lately.

## What it is compared with
The teams already have a slow knob: every month each player gets an equal share of the **risk**, measured over the past year. That is the version in the paper race, so the new knob has to beat it. Fixed shares that never change are shown beside it.

## The three knobs, never below half and never above one and a half times the normal share
| Knob | Rule, set on the first of the month from results up to the day before | Main | Neighbours |
|---|---|---|---|
| Less when wild | the usual swing of the past year divided by the swing of the last days | 60 days | 30, 120 |
| More when doing well | 1 plus a quarter of the gain for the risk of the last days | 180 days | 90, 365 |
| Both | the two multiplied | 60 and 180 | 30 and 90, 120 and 365 |

Six teams: first team + helper, A, B + helper, C, no coin bot, and C without fees. Three knobs, nine settings.

## Bar
In **both** stretches, July 2020 to 2022 and 2023 to 2025, for the middle team of the six:
- at least 1.1 times the growth at the same 20% worst drop;
- better in at least five of the six teams;
- ahead at both neighbours and at double costs (every change of size costs money);
- ahead in 80% of reshuffled histories;
- better than 95% of the same knob turned at random times.

## What a pass means
**All these years were seen before.** A pass earns a place in the paper race, nothing more. 2026 stays closed.

## Traps
- The six teams share players, so six good results are not six proofs.
- A knob based on wildness may turn down just before a big day. That is where the bots earn their money.
- 180 days hold few trades of a bot, so "doing well lately" is mostly luck for them.
