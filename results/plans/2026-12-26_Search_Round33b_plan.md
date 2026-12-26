# Plan: search round 33, part 2: the one refining round for the preferred share rebound

Written 26 December 2026, after the [first pass](../2026-12-26_Search_Round33_practice.json) and before any result of this part. Script: `backtests/preferred_round33.py --refined`. The rest of the [first plan](2026-12-26_Search_Round33_plan.md) stays as it is.

## Why it gets one
Rebound buys papers that fell behind the ten that move most like them. After costs it scored 0.56 for its risk in 2017 to 2020 and 1.07 in 2012 to 2016, and it kept most of that with every trade one more day late. It earned in both stretches in all but one year. It still misses the helper line of 1.0 in the search years.

## What changes, and why

| Change | Reason |
|---|---|
| Money by calmness: a paper that swings twice as much gets half the money | With equal money, a few wild papers decide the result. That is risk we aren't paid for |
| The three windows (10, 21 and 42 days) are averaged | So I don't pick a lucky one, and it should trade less than the shortest window |

One player, three versions: buy the fifth that fell behind most (main), the tenth, or the third.

## Pass bar
The same as in the first plan. **Any miss means Drop.** The first pass has 12 versions, so this makes 15.

## Trap
I have now seen both old stretches, so 2012 to 2016 is no longer an independent hurdle. Only 2021 to 2025, still unopened, can show whether it is real.
