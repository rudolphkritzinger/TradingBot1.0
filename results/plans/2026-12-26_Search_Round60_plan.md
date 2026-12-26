# Plan, search round 60: companies that buy their own shares

26 December 2026, written before any result. 3 players, 3 settings each, 7 teams.

**In plain words:** US companies are among the biggest buyers of US shares, because they buy back their own. Around the end of each quarter most of them pause until their results are out. It's like a town whose biggest shopper goes on holiday four times a year. We own more when the shopper is there, and less when they are away.

**Why it could last:** company lawyers set the pause to stay clear of insider trading. It is a rule, not a mistake.

**What we trade.** The S&P 500 with dividends. Exposure goes up in the open weeks and down in the closed weeks, and is zero on average, so a rising market alone earns nothing.
- **open:** in from trading day 22 of a quarter (17, 27) until 10 trading days before its end.
- **restart:** in only for the first 15 days (10, 20) after day 22, when buying starts again.
- **pause:** a bet against the market from 10 trading days before a quarter's end until trading day 10 (5, 15) of the next.

These dates are my own rough average for all companies, not a list of real pauses. I have no such list.

**Costs.** 0.02% per dollar traded. All days are known from the calendar, so nothing looks ahead.

**Old prices:** 1995 to 2004 and 2005 to 2014, judged as one stretch with neither half poor (`judge_together` in `backtests/two_stretch.py`): gain for the risk 0.70, 0.50 at double costs, 0.35 one day late, at most 0.30 like the market, 60% good years, better than 95% of copies whose weeks are moved within the quarter. At most two locked. Luck count of 40 searches.

**One check on 2015 to 2025** if something is locked: 0.70, 0.50 at double costs, 0.35 late, 60% good years, at most 0.30 like the market and the Bitcoin bot, and the bot must do better with it beside it. Any miss means Drop.

**Traps, written down first**
- The S&P 500 of all these years was seen before, for other rules. This calendar was not.
- Results season itself moves shares, so a good score may have another cause than the buying.
- Calendar rules have mostly faded (rounds 24, 30, 39). This one is judged no more softly for having a nice story.
- 2026 stays closed.

Run: `python backtests/buyback_round60.py --search`, then `--luck 0 40`
