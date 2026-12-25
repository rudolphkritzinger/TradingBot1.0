"""Search round 25: what producers, big funds and small traders hold in futures. Plan: results/plans/2026-12-25_Search_Round25_plan.md

Plain English: every week the US regulator publishes who owns and who has sold each future. We compare each market with its own past and own or sell it for weeks at a time.
Prices and judging come from round 14, with the bar of round 21.

Usage:  git clone --depth 1 https://github.com/robcarver17/pysystemtrade   (commit bbf5cf8)
        reports: Hugging Face, Arimancy/cftc-cot-weekly, cot_panel_long.parquet, revision bd3c6ea5
        python backtests/holders_round25.py --futures <pysystemtrade>/data/futures --reports cot_panel_long.parquet --bot /tmp/s1/bot_1.npz --test | --search | --luck 0 40 | --check
"""
import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

import futures_round14 as G

# our future: the regulator's codes, older ones first
CODES = dict(SUGAR11="080732", SOYOIL="007601", COCOA="073732", COTTON2="033661", SOYMEAL="026603", LIVECOW="057642", CORN="002601 002602", WHEAT="001601 001602", LEANHOG="054641 054642", FEEDCOW="061641", SOYBEAN="005601 005602",
             REDWHEAT="001611 001612", COFFEE="083731", OJ="040701", SILVER="084691", PLAT="076651", GOLD="088691", PALLAD="075651", COPPER="085692", HEATOIL="022651", GASOILINE="111652 111659", CRUDE_W="067651", GAS_US="023651",
             CAD="090741", CHF="092741", GBP="096742", JPY="097741", AUD="232741", EUR="099741", MXP="095741", NZD="112741", BRE="102741", ZAR="122741", US2="042601", US5="044601", US10="043602", US20="020601", FED="045601", SP500="138741", NASDAQ="209741")
START = dict(EUR="1999-01-01")                                        # the older numbers under this code belong to another currency
NAMES = list(CODES)
YEARS3 = (156, 104, 260)                                              # weekly reports to compare with
G.PLAN = "results/plans/2026-12-25_Search_Round25_plan.md"
G.FOUND, G.CHECKED = G.RESULTS / "2026-12-25_Search_Round25_practice.json", G.RESULTS / "2026-12-25_Search_Round25_check.json"
G.RAW, G.MONEY = NAMES, []
G.PLAYERS = dict(makers=("with the producers when they hold unusually much", NAMES, YEARS3), small=("against the small traders when they hold unusually much", NAMES, YEARS3), funds=("with the big funds when they are moving in", NAMES, (13, 6, 26)),
                 insure=("paid for taking over the producers' risk", NAMES, (52, 26, 104)))
G.TOP = 3.0
G.STAR, G.PARTNER, G.CHECK = .7, (1.0, .7, .8), (.7, .5)
RISK, FLOOR, MOST, SHARE = .10 / G.YEAR ** .5, .33, 1.0, 6            # a day's usual swing; vol never below a third of its 5-year middle; dollars per market per dollar of account; full positions that make up that swing
HIGH, HOME = .8, .5                                                   # unusually much: more than in 80% of the reports compared with; kept until back in the middle
REPORTS = Path(sys.argv[sys.argv.index("--reports") + 1]) if "--reports" in sys.argv else None


def reports(end):
    """Net share of all contracts (owned minus sold) per group, market and report date."""
    p = pd.read_parquet(REPORTS, columns=["report_date", "cftc_contract_market_code", "trader_category", "pct_of_oi_long", "pct_of_oi_short"], filters=[("report_family", "==", "legacy"), ("report_basis", "==", "futures_only")])
    p["day"] = pd.to_datetime(p.report_date)
    who = {c: m for m, v in CODES.items() for c in v.split()}
    p = p[p.cftc_contract_market_code.isin(list(who)) & (p.day <= end)]
    p = p.assign(market=p.cftc_contract_market_code.map(who), net=p.pct_of_oi_long - p.pct_of_oi_short, group=p.trader_category.astype(str))
    p = p[p.day >= p.market.map(START).fillna("1980-01-01").astype("datetime64[ns]")]
    return p.sort_values(["day", "cftc_contract_market_code"]).drop_duplicates(["group", "market", "day"], keep="last").pivot(index="day", columns=["group", "market"], values="net")


def known(day):
    """The first session on which a report may be used: the Monday after its usual Friday. Before 1993 reports came out later, so 17 days."""
    return day + pd.Timedelta(days=6 if day >= pd.Timestamp("1993-01-01") else 17)


class Holders(G.Markets):
    def __init__(self, folder, span, hide=None):
        super().__init__(folder, span, hide)
        v = self.r[NAMES].rolling(120, min_periods=60).std()
        self.vol = v.clip(lower=FLOOR * v.rolling(1250, min_periods=60).median())
        self.net = reports(self.days[-1])

    def wanted(self, player, n):
        """+1, 0 or -1 per market and report."""
        N = self.net[{"funds": "noncommercial", "small": "nonreportable"}.get(player, "commercial")].reindex(columns=NAMES)
        out = pd.DataFrame(0.0, N.index, NAMES)
        for m in NAMES:
            x = N[m].dropna()
            if not len(x):
                continue
            if player == "insure":                                    # the producers have sold on average: someone must own, and is paid for it
                s = -np.sign(x.rolling(n, min_periods=n).mean().fillna(0))
            else:
                y, k = (x.diff(n), YEARS3[0]) if player == "funds" else (x, n)
                q = y.rolling(k, min_periods=int(k * .8)).rank(pct=True).to_numpy()
                s, now = np.zeros(len(q)), 0
                for i, v in enumerate(q):
                    if not np.isfinite(v) or now * (v - HOME) <= 0:
                        now = 0
                    if v > HIGH:
                        now = 1
                    elif v < 1 - HIGH:
                        now = -1
                    s[i] = now
                s = pd.Series(-s if player == "small" else s, x.index)
            out[m] = s.reindex(N.index).ffill().fillna(0)
            out.loc[out.index > x.index[-1] + pd.Timedelta(days=45), m] = 0.0     # the reports on this future stopped
        return out

    def held(self, player, n):
        w = self.wanted(player, n)
        w.index = [known(d) for d in w.index]
        w = w[~w.index.duplicated(keep="last")].reindex(self.days.union(w.index)).ffill().reindex(self.days).fillna(0)
        w = w.where(self.live[NAMES] & (self.vol > 0), 0)
        change = (w != w.shift()) | (pd.Series(self.days.month, self.days).diff() != 0).to_numpy()[:, None]
        size = (RISK / self.vol / SHARE).clip(upper=MOST).where(change).ffill()        # resized when the wish changes and once a month
        return (w * size).fillna(0).shift(2).fillna(0)                # decided at one close, traded at the next, earning from the day after

    def line(self, player, n, times=1):
        h = self.held(player, n)
        trade = h.diff().abs().fillna(0) + 2 * self.roll[NAMES] * h.abs()
        x = (h * self.r[NAMES].fillna(0)).sum(axis=1) - (trade * self.cost[NAMES].fillna(0)).sum(axis=1) * times
        return x.iloc[self.lo:], float(trade.iloc[self.lo:].sum(axis=1).mean() * G.YEAR)


G.Markets = Holders

if __name__ == "__main__":
    if "--test" in sys.argv:                                          # hides the future; shows no results
        folder = Path(sys.argv[sys.argv.index("--futures") + 1])
        S, H = Holders(folder, G.OLD), Holders(folder, G.OLD, "2005-06-30")
        for p in G.PLAYERS:
            n = G.PLAYERS[p][2][0]
            x, y, h = S.line(p, n)[0], H.line(p, n)[0], S.held(p, n).iloc[S.lo:]
            print(p, "hiding the future changes the past by at most %.1e" % float((x.reindex(y.index) - y).abs().max()), "; markets held at once %.1f" % float((h != 0).sum(axis=1).mean()), "; owned minus sold %.1f" % float(np.sign(h).sum(axis=1).mean()), "; largest day %.3f" % x.abs().max())
        c = S.net["commercial"].reindex(columns=NAMES)
        print("markets with reports, by year:", c.notna().groupby(c.index.year).any().sum(axis=1).to_dict())
        print("no reports:", [m for m in NAMES if c[m].notna().sum() == 0])
    else:
        keep = argparse.ArgumentParser.parse_args

        def parse(self, args=None, namespace=None):                   # round 14's own options do not know --reports
            i = sys.argv.index("--reports")
            return keep(self, sys.argv[1:i] + sys.argv[i + 2:], namespace)

        argparse.ArgumentParser.parse_args = parse
        G.main()
