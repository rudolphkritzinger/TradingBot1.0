"""Stock trend v1: buy small and mid-size US stocks at 252-day highs, sell on a wide trailing stop.

Plan and pass bar, fixed first: results/plans/2026-12-23_StockTrend_v1_plan.md

Usage: python research/stock_picker/stock_trend_v1.py prepare ALPACA_DIR CACHE.npz      (about 2.5 minutes, no results)
       python research/stock_picker/stock_trend_v1.py check   CACHE.npz                 (signal counts and self-test only)
       python research/stock_picker/stock_trend_v1.py run     CACHE.npz OUT.json
"""
import json
import sys
import numpy as np
import pandas as pd
from numba import njit

SLOTS, SHARE, START, FEE = 25, 0.04, 25_000.0, 0.35
DRAWS, SEED = 1000, 20261223
FIRST, LAST = np.datetime64("2017-01-01"), np.datetime64("2025-12-31")
ATR_DAYS, HIGH_DAYS, QUIET_DAYS, STOP_RANGES = 42, 252, 60, 10


def prepare(folder, out):
    from panel import build
    from picker_test1 import is_stock
    b, info, days = build(folder)
    assert b.date.max() <= pd.Timestamp(LAST), "2026 is locked"
    iwm = b[b.company == b[b.ticker == "IWM"].company.iloc[-1]].set_index("date")
    iwm = (iwm.close * iwm["cum"]).reindex(days).ffill().values
    keep = [c for c, r in info.iterrows() if is_stock(r.ticker, r["name"])]
    b = b[b.company.isin(keep)].reset_index(drop=True)
    co = b.company
    roll = lambda s, n, how: getattr(s.groupby(co).rolling(n), how)().reset_index(level=0, drop=True).sort_index()
    o, h, l, c = (b[k] * b.scum for k in ("open", "high", "low", "close"))       # splits removed, for signals and stops
    prev = c.groupby(co).shift()
    atr = roll(np.maximum(h, prev) - np.minimum(l, prev), ATR_DAYS, "mean") / c
    turnover = roll(b.close * b.volume, ATR_DAYS, "median")
    high = (c >= roll(c, HIGH_DAYS, "max")) & (b.close >= 5)
    recent = roll(high.astype(float), QUIET_DAYS, "max").groupby(co).shift().fillna(0) > 0
    names = np.sort(b.company.unique())
    row, col = np.searchsorted(days, b.date.values), np.searchsorted(names, b.company.values)
    shape = (len(names), len(days))
    def grid(v, dtype=np.float32, empty=np.nan):
        g = np.full(shape, empty, dtype)
        g[col, row] = v
        return g
    taken = set()
    for kind, field in (("cash_merger", "acquiree_symbol"), ("stock_merger", "acquiree_symbol"), ("stock_and_cash_merger", "acquiree_symbol")):
        a = pd.read_parquet(f"{folder}/actions_{kind}.parquet").dropna(subset=[field])
        taken |= {(t, pd.Timestamp(d)) for t, d in zip(a[field], a.effective_date)}
    by_ticker = {}
    for t, d in taken:
        by_ticker.setdefault(t, []).append(d)
    i = info.loc[names]
    takeover = np.array([any(abs((d - z).days) <= 30 for d in by_ticker.get(t, [])) for t, z in zip(i.ticker, i.z)])
    np.savez(out, days=days, o=grid(o), h=grid(h), l=grid(l), c=grid(c), atr=grid(atr), turnover=grid(turnover), raw=grid(b.close),
             tr_o=grid(b.open * b["cum"], np.float64), tr_c=grid(b.close * b["cum"], np.float64), new_high=grid(high & ~recent, bool, False),
             iwm=iwm, ticker=np.array(list(i.ticker), "U"), name=np.array(list(i["name"]), "U"), takeover=takeover)


@njit(cache=True)
def follow(o, h, l, c, atr, day, entry):
    """One trade in one stock: buy at the open of `entry` after a signal at the close of `day`.
    Returns (last day, how): 0 sold at that open, 1 broker stop hit that day, 2 stopped trading, 3 still open at the end."""
    top = c[day]
    first = stop = top * (1 - atr[day]) ** STOP_RANGES
    sell, seen = False, entry
    for t in range(entry, len(c)):
        if np.isnan(c[t]):
            continue
        if sell:
            return t, 0, first
        seen = t
        if l[t] <= first:
            return t, 1, first
        top = max(top, c[t])
        if atr[t] == atr[t]:
            stop = max(stop, top * (1 - atr[t]) ** STOP_RANGES)
        sell = c[t] < stop
    return seen, (3 if seen == len(c) - 1 else 2), first


@njit(cache=True)
def all_trades(o, h, l, c, atr, tr_o, tr_c, ok):
    """Follow every (stock, signal day) in `ok`. Exit value is in total-return prices, comparable with tr_o on the entry day."""
    n = 0
    for i in range(ok.shape[0]):
        for d in range(ok.shape[1] - 1):
            n += ok[i, d] and c[i, d + 1] == c[i, d + 1]
    stock, day, end, how = np.zeros(n, np.int32), np.zeros(n, np.int32), np.zeros(n, np.int32), np.zeros(n, np.int8)
    value, first_stop, k = np.zeros(n), np.zeros(n), 0
    for d in range(ok.shape[1] - 1):                    # ordered by day, so each day's trades sit together
        for i in range(ok.shape[0]):
            if ok[i, d] and c[i, d + 1] == c[i, d + 1]:
                t, w, first = follow(o[i], h[i], l[i], c[i], atr[i], d, d + 1)
                scale = tr_c[i, t] / c[i, t]
                value[k] = tr_o[i, t] if w == 0 else min(first, o[i, t]) * scale if w == 1 else tr_c[i, t]
                stock[k], day[k], end[k], how[k], first_stop[k] = i, d, t, w, 1 - first / c[i, d]
                k += 1
    return stock, day, end, how, value, first_stop


def side_cost(turnover):
    return np.select([turnover < 5e6, turnover < 2e7, turnover < 1e8], [0.010, 0.007, 0.005], 0.003) / 2


@njit(cache=True)
def portfolio(seed, pool_n, pool_start, sig_n, stock, end, how, buy, value, side, mark, fee, d0, d1):
    """One account. On each day with signals, draw candidates by lot from that day's pool and fill the free places.
    pool = the signals themselves (real versions) or that day's whole list (random portfolios)."""
    np.random.seed(seed)
    cash, equity = START, START
    held, shares = np.full(SLOTS, -1), np.zeros(SLOTS)
    curve, paid = np.zeros(d1 - d0), np.zeros(SLOTS)
    log_trade, log_pnl, log_size, m = np.zeros(20000, np.int64), np.zeros(20000), np.zeros(20000), 0
    for t in range(d0, d1):
        for step in range(2):                            # step 0: sales at the open, then buys; step 1: stops and delistings
            for s in range(SLOTS):
                k = held[s]
                if k >= 0 and end[k] == t and ((how[k] == 0) == (step == 0)) and how[k] != 3:
                    got = shares[s] * value[k] * (1 - side[k]) - fee
                    cash += got
                    log_trade[m], log_pnl[m], log_size[m] = k, got - paid[s], paid[s]
                    m += 1
                    held[s] = -1
            if step == 0 and t > d0 - 1 and sig_n[t - 1] > 0:
                n, a, want = pool_n[t - 1], pool_start[t - 1], sig_n[t - 1]
                idx = np.arange(a, a + n)
                for j in range(min(want, n)):            # partial shuffle: `want` candidates without repeats
                    r = j + np.random.randint(0, n - j)
                    idx[j], idx[r] = idx[r], idx[j]
                    k, free, twice = idx[j], -1, False
                    for s in range(SLOTS):
                        if held[s] < 0:
                            free = s
                        elif stock[held[s]] == stock[k]:
                            twice = True
                    if free < 0:
                        break
                    size = min(SHARE * equity, cash)
                    if twice or size < 0.5 * SHARE * equity:
                        continue
                    shares[free] = (size - fee) / (buy[k] * (1 + side[k]))
                    cash -= size
                    held[free], paid[free] = k, size
        equity = cash
        for s in range(SLOTS):
            if held[s] >= 0:
                equity += shares[s] * mark[stock[held[s]], t]
        curve[t - d0] = equity
    for s in range(SLOTS):
        if held[s] >= 0:
            log_trade[m], log_pnl[m], log_size[m] = held[s], shares[s] * mark[stock[held[s]], d1 - 1] - paid[s], paid[s]
            m += 1
    return curve, log_trade[:m], log_pnl[:m], log_size[:m]


class Data:
    def __init__(self, path):
        z = np.load(path)
        for k in z.files:
            setattr(self, k, z[k])
        self.d0 = int(np.searchsorted(self.days, FIRST))
        self.years = self.days.astype("datetime64[Y]").astype(int) + 1970
        self.mark = pd.DataFrame(self.tr_c.T).ffill().values.T
        inside = (self.raw >= 5) & (np.arange(len(self.days)) >= self.d0 - 1) & ~np.isnan(self.atr)
        history = np.cumsum(~np.isnan(self.c), axis=1) >= HIGH_DAYS
        self.small = inside & history & (self.turnover >= 2e6) & (self.turnover < 1e8)
        self.large = inside & history & (self.turnover >= 1e8)
        ranks = pd.DataFrame(np.where(self.small, self.atr, np.nan)).rank(pct=True).values
        self.calm = self.small & (ranks <= 0.8)
        up = self.iwm > pd.Series(self.iwm).rolling(200).mean().values
        self.versions = {"A": self.small, "B": self.small & up, "C": self.calm, "L": self.large}

    def trades(self, ok):
        stock, day, end, how, value, first = all_trades(self.o, self.h, self.l, self.c, self.atr, self.tr_o, self.tr_c, ok)
        n = np.bincount(day, minlength=len(self.days))
        return {"stock": stock, "day": day, "end": end, "how": how, "value": value, "first": first, "buy": self.tr_o[stock, day + 1],
                "side": side_cost(self.turnover[stock, day]), "n": n, "start": np.r_[0, np.cumsum(n)[:-1]]}


def account(d, t, sig_n, seed, mult=1.0, cut=None):
    value = t["value"] if cut is None else np.where((t["how"] == 2) & ~d.takeover[t["stock"]], t["value"] * (1 - cut), t["value"])
    return portfolio(seed, t["n"], t["start"], sig_n, t["stock"], t["end"], t["how"], t["buy"], value, t["side"] * mult, d.mark, FEE * mult,
                     d.d0, len(d.days))


def drop(curve):
    return float((1 - curve / np.maximum.accumulate(np.maximum(curve, curve[0]))).max())


def by_year(curve, years, start):
    last = pd.Series(curve).groupby(years).last()
    return last, last.div(last.shift().fillna(start)) - 1


def measure(curve, pnl, years):
    last, ret = by_year(curve, years, START)
    gain = last - last.shift().fillna(START)
    total = gain.sum()
    return {"total": curve[-1] / START - 1, "pf": pnl[pnl > 0].sum() / max(-pnl[pnl < 0].sum(), 1e-9), "trades": len(pnl), "drop": drop(np.r_[START, curve]),
            "good_years": int((ret > 0).sum()), "best_year_share": gain.max() / total if total > 0 else np.inf, "years": ret.values}


def many(d, t, sig_n, mult=1.0, cut=None, draws=DRAWS):
    return pd.DataFrame([measure((r := account(d, t, sig_n, SEED % 10**6 + i, mult, cut))[0], r[2], d.years[d.d0:]) for i in range(draws)])


def shrink(curve, limit=0.12):
    """Yearly growth when the account holds just enough of the strategy for a worst drop of `limit`, the rest in cash."""
    r, lo, hi = np.diff(curve) / curve[:-1], 0.0, 1.0
    for _ in range(40):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if drop(np.cumprod(1 + mid * r)) < limit else (lo, mid)
    return float(np.prod(1 + lo * r) ** (252 / len(r)) - 1), lo


def self_test(d, t, sig_n):
    """Repeat one account in plain Python with dictionaries and compare; follow 300 trades again with pandas."""
    k = np.random.default_rng(1).choice(len(t["stock"]), 300, replace=False)
    for j in k:
        i, day = t["stock"][j], t["day"][j]
        x = pd.DataFrame({"o": d.o[i], "l": d.l[i], "c": d.c[i], "a": d.atr[i]}).iloc[day:].dropna(subset=["c"]).astype(float)
        top = x.c.cummax()
        line = (top * (1 - x.a) ** STOP_RANGES).cummax().ffill()
        first = line.iloc[0]
        x = x.iloc[1:]
        hit = x.index[x.l <= first]
        below = x.index[x.c < line.iloc[1:]]
        after = x.index[x.index > below[0]] if len(below) else []
        options = [(hit[0], 1)] if len(hit) else []
        options += [(after[0], 0)] if len(after) else []
        want = min(options, key=lambda q: (q[0], q[1])) if options else (x.index[-1], 3 if x.index[-1] == len(d.days) - 1 else 2)
        assert want == (t["end"][j], t["how"][j]), (d.ticker[i], d.days[day], want, t["end"][j], t["how"][j])
    curve, trades, pnl, size = account(d, t, sig_n, 5)
    assert abs(curve[-1] - START - pnl.sum()) < 0.01, "profit of the trades does not add up to the account"
    # rebuild the account's value from the trade log alone
    n = len(d.days) - d.d0
    value = np.full(n, START)
    for k, p, s in zip(trades, pnl, size):
        a, z = t["day"][k] + 1 - d.d0, min(t["end"][k] - d.d0, n - 1)
        units = (s - FEE) / (t["buy"][k] * (1 + t["side"][k]))
        path = units * d.mark[t["stock"][k], a + d.d0:z + d.d0 + 1] - s
        if t["how"][k] != 3:
            path[-1] = p
            value[z:] += p
            path = path[:-1]
        value[a:a + len(path)] += path
    assert np.abs(value / curve - 1).max() < 1e-6, "account curve does not match its trade log"
    held = np.zeros(n + 1)
    np.add.at(held, t["day"][trades] + 1 - d.d0, 1)
    np.add.at(held, np.where(t["how"][trades] == 3, n, np.minimum(t["end"][trades] - d.d0 + (t["how"][trades] != 0), n)), -1)
    assert np.cumsum(held).max() <= SLOTS, "more than 25 places used"
    print(f"self-test passed: 300 trades repeated in pandas, one account of {len(pnl)} trades rebuilt from its log")


def check(d):
    for v, ok in d.versions.items():
        s = ok & d.new_high
        a = d.atr[s]
        spac = np.array(["acquisition" in x.lower() for x in d.name])[np.nonzero(s)[0]]
        y = np.bincount(d.years[np.nonzero(s)[1]])[2017:]
        print(v, "signals", s.sum(), "by year", y.tolist(), f"shells by name {spac.mean():.1%}, ATR under 0.5% {np.mean(a < 0.005):.1%}")
    s = d.small & d.new_high
    self_test(d, d.trades(s), s.sum(axis=0))


def run(d, out):
    years = d.years[d.d0:]
    iwm = d.iwm[d.d0:] / d.iwm[d.d0 - 1] * START
    res = {"iwm": {"total": iwm[-1] / START - 1, "drop": drop(np.r_[START, iwm]), "years": by_year(iwm, years, START)[1].round(4).to_dict()}, "versions": {}}
    for v, ok in d.versions.items():
        real, pool = d.trades(ok & d.new_high), d.trades(ok)
        sig_n = real["n"]
        r, two, cut = many(d, real, sig_n), many(d, real, sig_n, 2.0), many(d, real, sig_n, cut=0.3)
        rnd = many(d, pool, sig_n)
        m = r[["total", "pf", "trades", "drop", "good_years", "best_year_share"]].median()
        mid = int((r.total - m.total).abs().idxmin())
        curve, trades, pnl, size = account(d, real, sig_n, SEED % 10**6 + mid)
        hold = real["end"][trades] - real["day"][trades]
        top = np.sort(pnl)[::-1]
        growth, part = shrink(np.r_[START, curve])
        checks = {"profit factor 1.2+, 150+ trades": m.pf >= 1.2 and m.trades >= 150, "beats IWM": m.total > res["iwm"]["total"],
                  "beats 95% of random": m.total > rnd.total.quantile(0.95), "drop no deeper than IWM": m["drop"] <= res["iwm"]["drop"],
                  "6 of 9 years, no year over half": m.good_years >= 6 and m.best_year_share <= 0.5,
                  "beats IWM at double costs": two.total.median() > res["iwm"]["total"]}
        gross = real["value"] / real["buy"] - 1
        res["versions"][v] = {
            "signals": int(sig_n.sum()), "median": m.to_dict(), "p25": r.total.quantile(.25), "p05": r.total.quantile(.05), "p75": r.total.quantile(.75),
            "double_costs": two.total.median(), "dead_cut_30": cut.total.median(), "share_beating_iwm": (r.total > res["iwm"]["total"]).mean(),
            "random": {q: rnd.total.quantile(p) for q, p in (("p05", .05), ("median", .5), ("p95", .95))}, "random_drop": rnd["drop"].median(), "random_pf": rnd.pf.median(),
            "random_beaten": (rnd.total < m.total).mean(), "years": dict(zip(range(2017, 2026), np.median(np.stack(r.years), axis=0).round(4).tolist())),
            "all_signals": {"mean_gross": gross.mean(), "median_gross": np.median(gross), "winners": (gross > 0).mean(), "best": gross.max(),
                            "mean_first_stop": real["first"].mean(), "random_mean_gross": (pool["value"] / pool["buy"] - 1).mean(),
                            "how": np.bincount(real["how"], minlength=4).tolist()},
            "middle_draw": {"median_hold_days": float(np.median(hold)), "winners": float((pnl > 0).mean()),
                            "top7pct_share_of_profit": float(top[:max(1, round(.07 * len(top)))].sum() / pnl.sum()), "shrunk_growth": growth, "shrunk_part": part,
                            "curve": curve[::5].round(0).tolist()},
            "checks": {k: bool(x) for k, x in checks.items()}, "pass": bool(all(checks.values()))}
        print(v, json.dumps({k: x for k, x in res["versions"][v].items() if k != "middle_draw"}, default=float), {k: x for k, x in res["versions"][v]["middle_draw"].items() if k != "curve"}, flush=True)
    json.dump(res, open(out, "w"), indent=1, default=float)
    print(res["iwm"])


if __name__ == "__main__":
    if sys.argv[1] == "prepare":
        prepare(*sys.argv[2:4])
    elif sys.argv[1] == "check":
        check(Data(sys.argv[2]))
    else:
        run(Data(sys.argv[2]), sys.argv[3])
