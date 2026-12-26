# Plan, search round 62: sell insurance just before big news

26 December 2026, written before any result. 2 players, 3 settings each, 3 teams.

**In plain words:** umbrellas cost most when everybody expects rain. Before a decision of the US central bank or the monthly jobs report, people pay extra for insurance on shares. We sell it at the close before the news, and buy it back at the close after.

**Why it could last:** the buyers aren't wrong. They want to sleep through the news, and pay for that.

**How it differs from round 9.** That round sold insurance all the time and mostly earned the ordinary risk of owning shares. This one is in for a single day, only when the date itself makes insurance dear, and it is sold on both sides, so the direction of the market matters little.

**Rules.** Options on the S&P 500 fund (SPY), the first ones that end on or after the news day, at most 9 days later. Sell a put and a call near the price. Buy a put and a call further away that fix the most we can lose, picked by their 10% chance of paying out (5% and 15% as neighbours).
- **fed:** scheduled decisions of the US central bank, about 8 a year.
- **jobs:** the monthly jobs report, by my own rule of the first Friday of the month, about 12 a year. The real date sometimes differs.

**Costs.** Real closing prices: sold at the offered price, bought back at the asked price, and $0.65 a contract. Doubled in the double test.

**Old prices:** February 2010 to 2014 and 2015 to 2019, judged as one stretch with neither half poor (`judge_together` in `backtests/two_stretch.py`): gain for the risk 0.70, 0.50 at double costs, 0.35 when bought back one day late, at most 0.30 like the market, 60% good years, and better than 95% of copies that do the same on days without such news. At most two locked. Luck count of 40 searches.

**One check on 2020 to 2025** if something is locked: 0.70, 0.50 at double costs, 0.35 late, 60% good years, at most 0.30 like the market and the Bitcoin bot, and the bot must do better with it beside it. Any miss means Drop.

**Traps, written down first**
- In the first years few options ended soon after the news, so some dates are skipped.
- The options of 2010 to 2019 were used in rounds 9 and 59, for other rules.
- About 20 trades a year is little. One very bad day can take back a year.
- The dates of the meetings come from a file that also holds the market's reaction. The program reads only the dates.
- 2026 stays closed.

Run: `python backtests/news_insurance_round62.py --search`, then `--luck 0 40`
