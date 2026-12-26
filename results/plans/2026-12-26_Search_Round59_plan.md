# Plan, search round 59: a floor under a stock fund

26 December 2026, written before any result. 3 players, 3 settings each, 7 teams.

**In plain words:** we keep the fund and buy fire insurance for it. The insurance costs money every year, and pays when the market falls a lot. The question is if the smaller falls are worth the bill.

**Why now.** Rudolph's rule says every design needs a hard stop. A fund that is never sold has none, and in round 53 it carried our best result. Insurance could be that stop.

**The fund.** The S&P 500 fund (SPY), because its option prices are the ones we have. The Nasdaq fund would need its own.

**Players.** Each holds the fund all the time. At a month's end it buys options with about 90 days to run, holds them for 60 days, sells them and buys new ones:
- **floor:** an option that pays when the fund falls below a line. The line is picked by its chance of paying out: 20% (10% and 30% as neighbours).
- **paid:** the same, but the bill is partly paid by giving away the gains above another line, with the same chance.
- **part:** a closer line (30%; 25% and 40%), but the insurance stops paying at a far line (10%). Cheaper, and with **no real floor**.

**Prices and costs.** Real closing prices. We buy at the asked price, sell at the offered price, and pay $0.65 a contract. Doubled in the double test.

**Old prices:** February 2010 to 2014 and 2015 to 2019, judged as one stretch with neither half poor (`judge_together` in `backtests/two_stretch.py`). At the same 20% worst drop it must grow at least 1.1 times as fast as the fund alone and at least 10% a year, stay ahead at double costs, score 0.7 for its risk, and hold up one day late and at the neighbours. It must beat 95% of copies whose insurance results are moved to other quarters. At most two locked. Luck count of 40 searches.

**One check on 2020 to 2025** if something is locked: 1.1 times the growth of the fund at the same worst drop, ahead at double costs, 60% good years, better than 90% of random copies, 0.35 one day late. Any miss means Drop. These option prices are unseen; the fund itself was seen.

**What a pass means.** A better way to hold a fund, with a hard floor if it is "floor" or "paid". It is not a fifth team. The next step would be the earners of round 53 beside it, on paper.

**Traps, written down first**
- 2010 to 2019 had no fall over 20%, so insurance looks expensive there. That is the honest test: a rule that needs a crash in the test period would be luck.
- Closing prices of options can be wide of what one gets during the day.
- One contract covers 100 shares, so this needs an account of tens of thousands of dollars, at a stock broker.
- 2026 stays closed.

Run: `python backtests/floor_round59.py --search`, then `--luck 0 40`
