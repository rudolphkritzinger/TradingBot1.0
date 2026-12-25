"""Search round 10: each month hold the strongest funds from one wide list. Plan: results/plans/2026-12-25_Search_Round10_plan.md

Plain English: at each month end, take the 100 most traded US funds of that moment (sectors, countries, gold, bonds, styles), rank them by how much they rose, and hold the strongest
few. A fund that rose less than cash is not bought, so its share stays in cash. Funds that later closed are in the list as far as the data allows.

Usage:  data first: python backtests/fund_data.py, long_data.py, team_data.py
        python backtests/fund_round10.py --funds /tmp/funds --long /tmp/long --data /tmp/s1 --coins /tmp/coins --exness /mnt/project-files --test | --search | --luck 0 40 | --check
"""
from __future__ import annotations

import argparse
import itertools
import json
from pathlib import Path

import numpy as np
import pandas as pd

import option_round9 as O
import team_round3 as T

RESULTS = Path(__file__).resolve().parents[1] / "results"
PLAN = "results/plans/2026-12-25_Search_Round10_plan.md"
FOUND, CHECKED = RESULTS / "2026-12-25_Search_Round10_practice.json", RESULTS / "2026-12-25_Search_Round10_check.json"
OLD, NEW = ("2006-03-31", "2015-12-31"), ("2015-12-31", "2025-12-31")
BACK, COUNT, WEIGHT = ("3", "6", "12", "all"), (3, 5, 10), ("equal", "calm")
VERSIONS = list(itertools.product(BACK, COUNT, WEIGHT))
MONTH, WIDE, ALIKE, COST, FLOOR = 21, 100, .95, .001, .05 / 252 ** .5     # days in a month; size of the list; "same thing" limit; cost per side; least daily swing used for weights


def neighbours(v):
    """Versions one step away: look-back 3-6-12 months with 'all' next to each, 3-5-10 funds, the other weighting."""
    b, n, w = v
    near = {"3": ("6", "all"), "6": ("3", "12", "all"), "12": ("6", "all"), "all": ("3", "6", "12")}[b]
    i = COUNT.index(n)
    return [(x, n, w) for x in near] + [(b, COUNT[j], w) for j in (i - 1, i + 1) if 0 <= j < 3] + [(b, n, WEIGHT[1 - WEIGHT.index(w)])]


class Funds:
    def __init__(self, a, span, hide=None):
        """Prices up to the end of the span; the check chains the 2015 snapshot (needed for the first look-back) to the prices from 2016."""
        end = hide or span[1]
        c, m = pd.read_pickle(a.funds / "old_close.pkl"), pd.read_pickle(a.funds / "old_money.pkl")
        r = c.pct_change(fill_method=None)
        r, m = r["2004-06":], m["2004-06":]
        if span[1] > "2016":
            n, q = pd.read_pickle(a.funds / "new_close.pkl"), pd.read_pickle(a.funds / "new_money.pkl")
            s = n.pct_change(fill_method=None)
            s.iloc[0] = r.reindex(s.index[:1]).iloc[0].reindex(s.columns)      # the first day of 2016 comes from the snapshot
            r = pd.concat([r[(r.index >= "2014-06") & (r.index < s.index[0])], s])
            m = pd.concat([m[(m.index >= "2014-06") & (m.index < q.index[0])], q])
        r, m = r[:end], m[:end]
        ok = r.SPY.notna()
        r, m = r[ok], m[ok]
        cash = pd.read_pickle(a.long / "market.pkl").RF
        self.cash = cash.reindex(r.index).ffill().to_numpy()
        self.names, self.index, self.R = list(r.columns), r.index, r.to_numpy()
        self.days = r.index.to_numpy().astype("datetime64[D]").astype(int)
        self.start = int(np.searchsorted(r.index, pd.Timestamp(span[0])))
        money = m.reindex(columns=r.columns).rolling(126, min_periods=100).median().to_numpy()
        mon = r.index.month.to_numpy()
        ends = [i for i in np.flatnonzero(mon[1:] != mon[:-1]) if i >= self.start]       # the last day of a month is only known once the next one starts: signals trade a day later
        L = np.log1p(np.nan_to_num(self.R))
        S, C = np.cumsum(L, axis=0), np.cumsum(np.log1p(self.cash))
        self.month = []
        for i in ends:
            seen = np.isfinite(self.R[i - 251:i + 1]).sum(axis=0) >= 245
            q = np.where(seen & np.isfinite(self.R[i]), money[i], np.nan)
            top = np.argsort(-np.nan_to_num(q, nan=-1))[:WIDE]
            top = top[np.nan_to_num(q[top], nan=-1) > 0]
            up = {str(k): np.expm1(S[i, top] - S[i - k * MONTH, top]) - np.expm1(C[i] - C[i - k * MONTH]) for k in (3, 6, 12)}
            up["all"] = (up["3"] + up["6"] + up["12"]) / 3
            Y = np.nan_to_num(self.R[i - 251:i + 1][:, top])
            self.month.append((i, top, up, np.nan_to_num(np.corrcoef(Y.T)), Y[-63:].std(axis=0)))

    def picks(self, how, rng=None):
        """Per month: day, chosen funds, their weights (the rest is cash). With rng: the order is random, the rest stays the same."""
        back, count, weight = how
        for i, top, up, same, vol in self.month:
            s = up[back]
            order = np.argsort(-s) if rng is None else rng.permutation(len(top))
            got = []
            for j in order:
                if s[j] > 0 and all(same[j, k] <= ALIKE for k in got):
                    got.append(j)
                    if len(got) == count:
                        break
            w = np.ones(len(got)) if weight == "equal" else 1 / np.maximum(vol[got], FLOOR)
            yield i, top[got], w / w.sum() * len(got) / count if len(got) else w

    def line(self, how, times=1, rng=None):
        """Daily result above cash of the whole account (size 1), bought at the close one day after the month end. Also the monthly picks."""
        P, x, hold, val, idle, log = list(self.picks(how, rng)), np.zeros(len(self.R)), np.array([], int), np.array([]), 1.0, []
        for n, (i, f, w) in enumerate(P):
            d = i + 1                                                    # the trading day; the old holding still earns that day
            stop = P[n + 1][0] + 1 if n + 1 < len(P) else len(self.R) - 1
            now = dict(zip(hold, val / (val.sum() + idle)))
            turn = sum(abs(w[f == k].sum() - now.get(k, 0)) for k in set(f) | set(now))
            G = np.cumprod(1 + np.nan_to_num(self.R[d + 1:stop + 1][:, f]), axis=0) * w
            Z = np.cumprod(1 + self.cash[d + 1:stop + 1]) * (1 - w.sum())
            tot = np.r_[1, G.sum(axis=1) + Z]
            x[d + 1:stop + 1] = tot[1:] / tot[:-1] - 1 - self.cash[d + 1:stop + 1]
            x[d] -= turn * COST * times
            if len(G):
                hold, val, idle = f, G[-1], Z[-1]
            log.append((str(self.index[i].date()), [self.names[k] for k in f], round(turn, 2)))
        return x[self.start + 1:], log

    def holding(self):
        return {n: pd.Series(self.R[self.start + 1:, self.names.index(n)] - self.cash[self.start + 1:]) for n in ("SPY", "QQQ")}

    @property
    def live(self):
        return self.days[self.start + 1:]


def size(x):
    return lambda k: min(k, 2.0) * x


def score(F, H, rng=None):
    L = {v: F.line(v, 1, rng)[0] for v in VERSIONS} if rng is None else {v: F.line(v, 1, np.random.default_rng(rng))[0] for v in VERSIONS}
    L2 = {v: F.line(v, 2, None if rng is None else np.random.default_rng(rng))[0] for v in VERSIONS}
    rows, days = {}, F.live
    for v in VERSIONS:
        x, g, d, k = O.fit(size(L[v]), days)
        _, g2, d2, _ = O.fit(size(L2[v]), days)
        rows[v] = dict(growth=g, drop=d, size=min(k, 2.0), hold=O.at_drop(H, days, d), double=g2, double_hold=O.at_drop(H, days, d2), risk_pay=O.pay(x), double_pay=O.pay(L2[v]), with_stocks=float(np.corrcoef(x, H["SPY"])[0, 1]), plain=O.grow(L[v], days)[0], plain_drop=O.grow(L[v], days)[1])
    for v, z in rows.items():
        n = [rows[u] for u in neighbours(v)]
        z["near"], z["near_pay"] = float(np.mean([u["growth"] > u["hold"] for u in n])), float(np.median([u["risk_pay"] for u in n]))
        z["good"] = bool(z["growth"] >= 1.1 * z["hold"] and z["growth"] >= 10 and z["double"] > z["double_hold"] and z["near"] >= .5)
        z["partner"] = bool(z["risk_pay"] >= 1 and z["double_pay"] >= .7 and z["near_pay"] >= .8 and z["with_stocks"] <= .6)
    return L, rows


def choose(L, rows, H, days):
    kept = []
    for group, order, most in (("good", "growth", 3), ("partner", "risk_pay", 2)):
        n = 0
        for v in sorted((v for v in rows if rows[v][group]), key=lambda v: -rows[v][order]):
            if n == most or any(np.corrcoef(L[v], L[u])[0, 1] > .8 for u, _, _ in kept):
                continue
            z = dict(rows[v])
            if group == "good":
                z["reshuffled"] = O.reshuffled(size(L[v]), H, days)
                if z["reshuffled"] < 80:
                    continue
            kept.append((v, group, z))
            n += 1
    return kept


def label(v):
    return f"{v[0]} months, {v[1]} funds, {v[2]}"


def search(a):
    F = Funds(a, OLD)
    H = F.holding()
    L, rows = score(F, H)
    for v, z in rows.items():
        print(f"{label(v):28s}", O.show(z))
    print("holding at 20% drop:", {k: round(O.fit(O.held(x), F.live)[1], 1) for k, x in H.items()}, "as is:", {k: [round(y, 1) for y in O.grow(x.to_numpy(), F.live)] for k, x in H.items()}, "gain for the risk:", {k: round(O.pay(x), 2) for k, x in H.items()})
    got = choose(L, rows, H, F.live)
    print("ahead of holding", sum(z["growth"] > z["hold"] for z in rows.values()), "; over the bar", sum(z["good"] for z in rows.values()), "; partners", sum(z["partner"] for z in rows.values()))
    for v, g, z in got:
        print("LOCKED", g, label(v), O.show(z))
    log = F.line(("all", 5, "equal"))[1]
    FOUND.write_text(json.dumps(dict(plan=PLAN, years="2006 to 2015", holding={k: dict(growth=O.fit(O.held(x), F.live)[1], risk_pay=O.pay(x)) for k, x in H.items()}, versions={label(v): z for v, z in rows.items()},
                                     locked=[dict(z, version=list(v), group=g, name=label(v)) for v, g, z in got], example_picks=log[::6]), indent=1) + "\n")


def check(a):
    if CHECKED.exists():
        raise SystemExit("The kept-aside years were already opened. No second look.")
    locked = json.loads(FOUND.read_text())["locked"]
    if not locked:
        raise SystemExit("Nothing was locked, so 2016 to 2025 stays closed.")
    F, rows = Funds(a, NEW), []
    H, days = F.holding(), F.live
    bd = pd.RangeIndex(T.day("2018-03-23"), T.day(T.END))
    b = (1 + T.bot(a, bd, 1)[0]).cumprod().reindex(days).pct_change()
    late = np.flatnonzero(days >= T.day("2018-07-01"))
    for q in locked:
        v = tuple(q["version"])
        x, x2 = F.line(v)[0], F.line(v, 2)[0]
        y, g, d, _ = O.fit(size(x), days)
        _, g2, d2, _ = O.fit(size(x2), days)
        yr = pd.Series(np.log1p(y), F.index[F.start + 1:].year).groupby(level=0).sum()
        years = {int(k): round(100 * float(np.expm1(u)), 1) for k, u in yr.items()}
        w, bb = x[late], b.to_numpy()[late]
        _, lg, ld, _ = O.fit(size(w), days[late])
        bg, c = O.fit(lambda k: min(k, 10.0) * bb, days[late], max(ld, .01))[1], float(np.corrcoef(w, bb)[0, 1])
        both = pd.Series(w / w.std() + bb / bb.std())
        out = dict(growth=g, drop=d, hold=O.at_drop(H, days, d), double=g2, double_hold=O.at_drop(H, days, d2), risk_pay=O.pay(x), double_pay=O.pay(x2), with_stocks=float(np.corrcoef(x, H["SPY"])[0, 1]), plain=O.grow(x, days)[0], plain_drop=O.grow(x, days)[1],
                   since_july_2018=lg, bot_at_same_drop=bg, with_bot=c, bot_risk_pay=O.pay(bb), half_bot_half_this_pay=O.pay(both), years=years)
        if q["group"] == "good":
            out["reshuffled"] = O.reshuffled(size(x), H, days)
            ok = dict(better_than_holding=g >= 1.1 * out["hold"], double_costs=g2 > out["double_hold"], reshuffled=out["reshuffled"] >= 90, years=sum(u > 0 for u in years.values()) >= 8)
        else:
            ok = dict(risk_pay=out["risk_pay"] >= .7, double_costs=out["double_pay"] >= .5, own_way=out["with_stocks"] <= .6 and c <= .3, helps_the_bot=out["half_bot_half_this_pay"] > out["bot_risk_pay"], years=sum(u > 0 for u in years.values()) >= 8)
        ok = {k: bool(u) for k, u in ok.items()}
        win = all(ok.values())
        rows.append(dict(out, name=q["name"], version=q["version"], group=q["group"], checks=ok, passed=win, counts=bool(q["group"] == "good" and win and lg >= 1.1 * bg and c <= .6)))
        print("PASS" if win else "miss", q["name"], O.show(rows[-1]))
    print("holding at 20% drop:", {k: round(O.fit(O.held(x), days)[1], 1) for k, x in H.items()})
    CHECKED.write_text(json.dumps(dict(years="2016 to 2025", opened="2026-12-25", rows=rows, holding={k: dict(growth=O.fit(O.held(x), days)[1], risk_pay=O.pay(x)) for k, x in H.items()}), indent=1) + "\n")


def luck(a, seeds):
    """The same search, but the order of the funds is drawn at random. Everything else (list, cash rule, costs) stays."""
    F = Funds(a, OLD)
    H = F.holding()
    for s in seeds:
        L, rows = score(F, H, 1000 + s)
        got = choose(L, rows, H, F.live)
        print("luck seed", s, "over the bar", sum(z["good"] for z in rows.values()), "partners", sum(z["partner"] for z in rows.values()), "locked", *(sum(g == k for _, g, _ in got) for k in ("good", "partner")), flush=True)


def test(a):
    """Hides the future and checks the past does not change; redoes one version with plain loops; shows no results."""
    F, G = Funds(a, OLD), Funds(a, OLD, "2010-06-15")
    n = len(G.live)
    for v in (("3", 3, "equal"), ("all", 5, "calm"), ("12", 10, "equal")):
        x, y = F.line(v)[0], G.line(v)[0]
        assert np.allclose(x[:n], y), f"{v} changes when the future is hidden"
    v, w, x = ("6", 5, "equal"), {}, []
    plan = {i + 1: dict(zip(f, q)) for i, f, q in F.picks(v)}
    for d in range(F.start + 1, len(F.R)):
        grown = {k: q * (1 + np.nan_to_num(F.R[d, k])) for k, q in w.items()}
        tot = sum(grown.values()) + (1 - sum(w.values())) * (1 + F.cash[d])
        w, r = {k: q / tot for k, q in grown.items()}, tot - 1 - F.cash[d]
        if d in plan:
            r -= COST * sum(abs(plan[d].get(k, 0) - w.get(k, 0)) for k in set(w) | set(plan[d]))
            w = plan[d]
        x.append(r)
    assert np.allclose(x, F.line(v)[0], atol=1e-12), "the plain loop gives another result"
    print("tests passed; funds in the list per month:", min(len(m[1]) for m in F.month), "to", max(len(m[1]) for m in F.month), "; months:", len(F.month))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    for k in ("funds", "long", "data", "coins", "exness"):
        ap.add_argument(f"--{k}", type=Path, required=True)
    for k in ("test", "search", "check"):
        ap.add_argument(f"--{k}", action="store_true")
    ap.add_argument("--luck", type=int, nargs=2)
    a = ap.parse_args()
    if a.test:
        test(a)
    if a.search:
        search(a)
    if a.luck:
        luck(a, range(*a.luck))
    if a.check:
        check(a)
