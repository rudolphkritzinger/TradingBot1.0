# Scorecard of the search itself

Started 26 December 2026 on Rudolph's request: score the way we look for teams, change it when it keeps finding nothing, and let the score show if the change helped.

**In plain words:** imagine looking for coins on a beach with a metal detector. Finding nothing can mean there are no coins, or that the detector is bad, or that we search the wrong beach. This page tells the three apart.

## The four scores
| Score | Question | How it's measured | Start, rounds 1 to 46 |
|---|---|---|---|
| **1. What's left** | Does a good old score survive on years it never saw? | Score on the check divided by score on old prices, middle round | **39%** (likely 23% to 55%); rounds 16 to 46 only: **29%** |
| **2. How close** | How near do locked teams come to the bar? | Share of the bar reached on the check, middle round, at most 100% | **56%**; rounds 16 to 46: **45%** |
| **3. How many places** | Do we search new beaches, or the same one? | Different sources of return tried | **35** in 46 rounds |
| **4. The detector** | Would we notice a real edge, and are we fooled when there is none? | Whole rounds on made-up prices with a hidden edge, or with none | see below |

Also counted: 32 teams took a first check on unseen years, and 5 passed. All five come from rounds 3, 4 and 12. Since round 16 it's 0 of 13. Numbers: [scorecard](../results/2026-12-26_Search_Scorecard.json), script `backtests/search_score.py`.

## The detector on made-up prices
`backtests/search_trial.py`, numbers for the start in [this file](../results/2026-12-26_Search_Trial.json). Each trial is a full round by today's lines for a helper: five ideas, teams, two old stretches, one check. "Gain for the risk" is a year's average profit divided by its usual swing. Our Bitcoin bot had about 1.2 in 2023 to 2025.

| Hidden in the prices | Short history: 5 years, then 3 (coins) | 10 years, then 7 | 20 years, then 14 |
|---|---|---|---|
| Nothing hidden (how often we're fooled) | 1% | 0% | 0% |
| Small edge, 0.5 | 6% | 2% | 0% |
| Edge just under our bot, 1.0 | 28% | 36% | 42% |
| Strong edge, 1.5 | 68% | 88% | 96% |
| Edge of 1.0 that fades to 0.4 in the check | 15% | 11% | 6% |

## What the start says
1. **We are rarely fooled.** The strict lines do their job.
2. **We overlook a lot.** A real, lasting edge about as good as our bot is still missed more often than not on short coin history.
3. **Edges fade.** Most locked teams still made money on the check (28 of 32), but kept only a third to a half of their score. That is the biggest loss, and a looser bar would not repair it.

## Rules for changing the search
- **The bar never moves.** The one check on unseen years, the 2026 rule and the paper race stay as they are. A change may only touch where we look and how we choose on old prices.
- **One change at a time,** written here with its reason before it is used.
- **Every change goes through the made-up prices first.** It must find at least 5 points more real edges (1,000 trials, so about 3 points either way is chance) and be fooled in no more than 2% of the trials.
- **Review after every 8 rounds,** first after round 54, or sooner if three locked teams in a row miss. The real scores 1 and 2 are then set beside the start.
- **When is a change of the real score too small to mean anything?** As long as the new score lies inside the likely range above. Eight rounds give only about three checks, so scores 1 and 2 will move slowly. That's why the made-up prices come first.
- **If two changes in a row don't help,** the honest answer may be that free price data holds few lasting edges. Then I say so, and we look at other data or other costs instead.

## Traps
- The score is fair only if it uses unseen years. A better score on old prices counts for nothing here.
- Rounds 3 and 4 passed partly because some members were chosen with 2023 to 2025 already in view, so the start is a little too friendly.
- Tuning the search to the made-up prices can fool us too: real edges fade, jump and hide in other ways.

## Log of changes
| Date | Change | Made-up prices | Real scores since |
|---|---|---|---|
| 26 December 2026 | Start | see above | see above |
| 26 December 2026, from round 47 on | **Old years are judged as one long stretch** | finds more, see below | early review after round 51, see below |
| 26 December 2026, from round 52 on | **Start from something that already works, and add to it** | can't be tested there | review after round 54, see below: two good mixes, on seen years only; nothing more by round 62 |
| 26 December 2026, from round 63 on | **Ask who pays and what it costs before writing a program** | can't be tested there | review after round 70 |

## Change 1: judge the old years together
**Before:** an idea had to clear the full line in each of two short old stretches by itself. **Now:** the two are judged as one long stretch, with only a floor under each half.

**In plain words:** we used to ask a pupil for a high mark in both halves of the year. Even a good pupil has a weak half now and then. Now we look at the mark for the whole year, and neither half may be a fail.

| Hidden in the prices | Short history (coins) | 10 years, then 7 | 20 years, then 14 |
|---|---|---|---|
| Nothing hidden: fooled | 1% → **2%** | 0% → **0%** | 0% → **0%** |
| Small edge, 0.5 | 6% → **8%** | 2% → **8%** | 0% → **4%** |
| Almost our bot, 1.0 | 28% → **37%** | 36% → **63%** | 42% → **78%** |
| Strong, 1.5 | 68% → **78%** | 88% → **97%** | 96% → **100%** |
| 1.0 that fades to 0.4 | 15% → **18%** | 11% → **18%** | 6% → **12%** |

Before → after, 1,000 rounds each (short history: 6,000 extra rounds with nothing hidden gave 1.4% fooled).

- **Exact lines** (`TOGETHER` in `backtests/two_stretch.py`): gain for the risk at least 0.7, and at least 2.2 divided by the root of the number of years; at least 0.3 in each half; 0.5 at double costs; 0.35 when late; neighbours at least 80% as good; 60% good years; better than 95% of random copies; at most two teams locked instead of three.
- **What it costs:** with nothing hidden, more teams reach the check (about 11% of the rounds instead of 7% on short history), so unseen years get used up faster.
- **What it doesn't do:** the check on unseen years is exactly as strict as before. Old rounds are not judged again.
- **It doesn't cure fading edges.** It passes more of them too. That is the subject for change 2.
- I tried four versions of this change on the made-up prices. The first two found more, but were fooled too often on short history (3% to 4%), and a third with 2.0 instead of 2.2 stood at about the 2% limit.

## Early review after round 51: three locked teams in a row missed
| Locked in | Score on old years | Score on the check | What was left | Share of the bar reached |
|---|---|---|---|---|
| Round 47, a mix that predicts nothing | 1.52 | 1.24 | 81% | 79% |
| Round 49, shares and bonds that warn each other | 0.72 | 0.01 | 2% | 2% |
| Round 51, a brake on strong funds | 0.40 | 0.38 | 96% | 59% |
| **Middle** (start: 39% and 56%) | | | **81%** | **59%** |

Scores are gain for the risk. The share is growth against 1.1 times holding, or gain for the risk against 0.7 ([47](../results/2026-12-26_Search_Round47_check.json), [49](../results/2026-12-26_Search_Round49_check.json), [51](../results/2026-12-26_Search_Round51_check.json)).

- **Three rounds are too few to say that change 1 helped or hurt.** The middle is a bit better than the start, but one round can move it a lot.
- Rounds 47 and 51 used a softer line of their own on old years. Both only spent unseen years. That stops.
- **0 of 3 passed.** Together with rounds 16 to 46 that makes 0 of 16 since round 16.

## Change 2: start from something that already works
**Before:** nearly every round looked for a brand-new source of return. **Now:** at least one of every two rounds starts from something that already held up (the Bitcoin bot, the ETH bot, the funding fees, or a fund people hold anyway) and asks what can stand beside it.

**In plain words:** instead of looking for a new star player each week, build the team around the players who already score.

**Why:** all teams that passed so far were built this way, and so was part B of round 51. The brand-new ideas passed once in 46 rounds.

**The danger:** everything then leans on the same bot. So each such round must show the result without the bot too, and it counts to the 5 to 10 teams only within the limits on leaning that already exist. The made-up prices can't test this change, because it is about where we look. The real scores have to.

## Review after round 54
| | Start, rounds 1 to 46 | Rounds 47 to 54 |
|---|---|---|
| First checks on unseen years | 32 teams, 5 passed | 3 teams, **0 passed** |
| What was left of the old score, middle round | 39% | 81% |
| Share of the bar reached, middle round | 56% | 59% |
| New sources of return tried | 35 | 6 more: a mix that predicts nothing, miner shares, markets that warn each other, big investors' lists, timing a good fund, theme funds |

**Verdict: no proof yet that the changes helped.** 59% against 56% is far too small to mean anything, and 81% rests on three rounds.

- **Change 1** (old years judged together) stays. It finds more hidden edges on made-up prices, and nothing real speaks against it.
- **Change 2** (start from what works) gave the only two good results of these eight rounds: the fund with the bot ([51](../results/2026-12-26_Search_Round51.md)) and the fund with four earners ([53](../results/2026-12-26_Search_Round53.md)). But both were scored on years already seen, so they don't count in the scores above. The paper race has to decide.
- **The bottleneck has moved.** For the earners that work, no unseen old years are left. More mixes of them would only look good. New prices are now the scarce thing, and they come one day at a time.
- **So the next rounds** may not remix the same four earners again. A round that starts from something that works must add an earner that is new to it.
- Next review after round 62.

## Review after round 62
| | Start, rounds 1 to 46 | Rounds 47 to 54 | Rounds 55 to 62 |
|---|---|---|---|
| First checks on unseen years | 32 teams, 5 passed | 3 teams, 0 passed | **none: nothing got that far** |
| What was left of the old score, middle round | 39% | 81% | no new number |
| Share of the bar reached, middle round | 56% | 59% | no new number |

**Verdict: the search isn't getting better.** Both changes have now had their chance, and neither has brought a team that passed on unseen years.

- **Change 1** (old years judged together) finds more hidden edges on made-up prices. In 16 real rounds it hasn't led to a pass. It stays, because nothing speaks against it.
- **Change 2** (start from what works) gave two good mixes, in rounds 51 and 53, on years already seen. In rounds 55, 57, 59 and 61 it gave nothing.
- **The rule above now applies:** if two changes in a row don't help, say so and look at other data or other costs. Free price data for well-known markets seems to hold few lasting edges that survive costs. This can't be proven, because the detector still misses more than half of the edges about as good as our bot on short history.
- **What is good about it:** no unseen years were spent in rounds 55 to 62, and we weren't fooled.

## Change 3, from round 63 on: ask who pays and what it costs before writing a program
**Before:** an idea needed a reason to work, and its costs came out in the test. **Now** an idea only becomes a round if all three hold, written in its plan:
1. **Somebody has to pay us, and can't easily stop:** they are forced, or they buy comfort, and the gain isn't already in a public calendar or price list.
2. **The costs are looked up first** and are at most a third of the gain a trade is expected to bring.
3. **It is a market or a kind of data we haven't used,** not another look at the same prices.

**In plain words:** before digging a hole, check that somebody buried something there, and that the spade costs less than the treasure.

**What it can't do:** it can't be tried on made-up prices, because it is about where we look. It doesn't touch the pass bar. It will mean fewer rounds a day. Judged after round 70 on the same scores.

## Tried and not used: give the later years more weight
**The idea:** edges fade, so trust the second half of the old years more. Three versions, tested on 26 December 2026 on made-up prices, with a new case in which an edge shrinks slowly from 1.5 to 0 (700 to 1,500 rounds each, half of that for medium history):

| Short history | Lasting edge found | Fading edge still passes | Fooled |
|---|---|---|---|
| As it is now (change 1) | **37%** | 14% | 1.5% |
| Later half counts double | 33% | 12% | 1.2% |
| Later half must reach the full line | 34% | 12% | 1.3% |
| Later half at least 60% of the first | 32% | 12% | 1.3% |

Every version threw out about as many good edges as fading ones, and medium history showed the same. **So none is used.** From a few years of prices, a fading edge and an unlucky second half look the same. The answer to fading has to come from where we look: ideas with somebody who has to keep paying, and history that ends close to today.
