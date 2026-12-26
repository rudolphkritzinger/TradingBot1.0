"""One check that Rudolph agreed to: own all small US closed-end funds from mid-December to the end of January. Plan: results/plans/2026-12-26_January_funds_plan.md

Prices, hedge and costs come from search round 31. The rule is fixed: no settings to choose.

Usage:  python backtests/closed_january.py --data /tmp/cef --bot /tmp/s1/bot_1.npz --test | --old | --check
"""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

import closed_round31 as R

G = R.G
CHECKED = G.RESULTS / "2026-12-26_January_funds_check.json"
OLD_FILE = G.RESULTS / "2026-12-26_January_funds_practice.json"
PARTS = (15, 10, 5)                                                    # weekdays left in December, one third of the money each time


class January(R.Boxes):
    def wanted(self, player, n):
        """Equal money in every fund that can be bought. n is the month in which we start; 12 is the rule, the others only show if the season matters."""
        everything = super().wanted("all", 0)
        return everything if player == "all" else everything.mul(self.share(n), axis=0)

    def share(self, m):
        d = self.days
        left = np.array([np.busday_count(x.date(), (x + pd.offsets.MonthEnd(0)).date()) + 1 for x in d])
        s = sum((left <= k).astype(float) for k in PARTS) / len(PARTS)
        s = np.where(d.month == m, s, 0.0)
        return pd.Series(np.where((d.month == m % 12 + 1) & (d.day < 29), 1.0, s), d)


def look(M, bot=None):
    x, turn = M.line("rule", 12)
    x2, late, always, sp = M.line("rule", 12, 2)[0], M.line("rule", 12, 1, 3)[0], M.line("all", 0)[0], M.r.SP500.fillna(0).iloc[M.lo:]
    yr = G.years(x)
    months = {m: G.pay(M.line("rule", m)[0]) for m in range(1, 13)}
    winter = 100 * x.groupby(x.index.year + (x.index.month > 6)).sum()
    r = dict(pay=G.pay(x), pay_double=G.pay(x2), late=G.pay(late), always=G.pay(always), growth=G.fit(x)[0], size=G.fit(x)[2], double=G.fit(x2)[0], hold=G.fit(sp)[0], hold_pay=G.pay(sp), with_sp=float(np.corrcoef(x, sp)[0, 1]),
             good_years=100 * float(np.mean([v > 0 for v in yr.values()])), years=yr, winters=winter.round(2).to_dict(), months=months, months_beaten=sum(months[12] > months[m] for m in range(1, 12)), traded_a_year=turn)
    if bot is not None:
        b = bot.reindex(x.index).ffill().pct_change().fillna(0)["2018-07-01":]
        y = x["2018-07-01":]
        r.update(with_bot=float(np.corrcoef(b, y)[0, 1]), bot_pay=G.pay(b), both_pay=G.pay(b / b.std() + y / y.std()))
    return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", type=Path, required=True)
    ap.add_argument("--bot", type=Path, required=True)
    for k in ("test", "old", "check"):
        ap.add_argument(f"--{k}", action="store_true")
    a = ap.parse_args()
    if a.test:                                                         # shows no results
        S, H = January(a.data, G.OLD), January(a.data, G.OLD, "2012-12-20")
        x, y = S.line("rule", 12)[0], H.line("rule", 12)[0]
        print("hiding the future changes the past by at most %.1e" % float((x.reindex(y.index) - y).abs().max()))
        w = S.wanted("rule", 12).fillna(0)
        t = w.sum(axis=1)["2012-12-01":"2013-02-10"]
        print("money at work:", t[t.diff().fillna(0) != 0].round(2).to_dict(), "funds:", int((w.loc["2013-01-10"] > 0).sum()))
    if a.old:
        r = look(January(a.data, G.OLD))
        OLD_FILE.write_text(json.dumps(dict(years=" to ".join(G.OLD), row=r), indent=1, default=float) + "\n")
        print(G.short(r) if False else r)
    if a.check:
        if CHECKED.exists():
            raise SystemExit("The kept-aside years were already opened. No second look.")
        z = np.load(a.bot)
        b = pd.Series(z["v"], z["d"]).groupby(level=0).last()
        b.index = pd.to_datetime(b.index, unit="D")
        r = look(January(a.data, G.NEW), b)
        r["checks"] = {k: bool(v) for k, v in dict(pay=r["pay"] >= .7, double=r["pay_double"] >= .5, late=r["late"] >= .35, own_way=max(r["with_sp"], r["with_bot"]) <= .3, helps_the_bot=r["both_pay"] > r["bot_pay"],
                                                 years=r["good_years"] >= 60, beats_always=r["pay"] > r["always"], season=r["months_beaten"] >= 9).items()}
        r["star_checks"] = {k: bool(v) for k, v in dict(growth=r["growth"] >= 1.1 * r["hold"], double=r["double"] > r["hold"]).items()}
        r["passed"] = all(r["checks"].values())
        CHECKED.write_text(json.dumps(dict(years=" to ".join(G.NEW), opened="2026-12-26", row=r), indent=1, default=float) + "\n")
        print("PASS" if r["passed"] else "miss", r)


if __name__ == "__main__":
    main()
