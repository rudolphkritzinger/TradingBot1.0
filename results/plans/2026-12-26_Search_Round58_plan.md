# Plan, search round 58: be on the other side of owners who must sell or pay

26 December 2026, written before any result. 3 players, 3 settings each, 7 teams.

**In plain words:** some shops may not sell a dented tin, so they give it away cheaply, although the food inside is fine. Some big owners of bonds have the same kind of rule. We own the dented tins, and bet against ordinary tins, so only the discount is left.

**Players, each a US fund against ordinary funds:**
- **fallen:** company bonds that lost their good grade (ANGL). Many insurers and funds must then sell them. Against ordinary risky company bonds (HYG) and US government bonds (IEF).
- **homes:** US home loans (MBB). Home owners may repay early whenever that suits them, and pay a little extra interest for that right. Against government bonds (SHY, IEF).
- **swaps:** company bonds that can be swapped for shares (CWB). Companies sell that right to get a lower interest rate. Against shares (SPY) and risky bonds (HYG).

**Why it could last:** the seller follows a rule, or pays for something useful. Neither does it by mistake.

**Rule.** Always in. At each month's last close the hedge is set from the past 250 days of five-day moves (125 and 500 as neighbours). Sizes between 0 and 1.5 dollars per dollar.

**Costs.** 0.05% per dollar traded, 0.5% a year above the cash rate for the money borrowed to buy, and a yearly fee for selling short: 0.75% for HYG, 0.25% for the rest. All doubled in the double test. These are assumptions, not quotes.

**Old prices:** September 2012 to 2015 and 2016 to 2019, judged as one stretch with neither half poor (`judge_together` in `backtests/two_stretch.py`). Gain for the risk at least 0.81, 0.50 at double costs, 0.35 one day late, moves at most 0.30 like the S&P 500, 60% good years, better than 95% of copies that buy or sell by a coin toss each quarter. At most two teams locked. A luck count of 40 searches is shown.

**One check on 2020 to 2025** if something is locked: 0.70, 0.50 at double costs, 0.35 late, 60% good years, at most 0.30 like the market and like the Bitcoin bot, and the bot must do better with it beside it. Any miss means Drop.

**Traps, written down first**
- ANGL traded only about $50,000 to $70,000 a day in 2012 to 2014. Its closing price can be old, which makes its risk look smaller than it was.
- The old prices of ANGL held wrong closes in 2013, one of them 49% too high. A close more than 4% off both the day before and the day after is left out. I found and set this from the prices, before seeing any result.
- These three funds still exist. Funds of the same kind that closed are not here.
- People already wrote that fallen bonds did well, so the idea itself is not blind.
- The gain is small, so it needs borrowed money. In March 2020 this kind of bet can lose a lot in days, and that is inside the check years.
- 2026 stays closed.

Run: `python backtests/forced_round58.py --search`, then `--luck 0 40`
