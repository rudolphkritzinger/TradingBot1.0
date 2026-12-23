"""Trend following across many markets v1: 2 market lists x 3 published signals, 2000-2023.

Plan (frozen before the first run): results/plans/2026-12-23_MultiMarketTrend_v1_plan.md
Data: git clone --depth 1 https://github.com/robcarver17/pysystemtrade   (commit bbf5cf82)
Run:  python research/multi_market/trend_v1.py --data <pysystemtrade>/data/futures [--check]
      --check only tests the data and the engine; it prints no strategy result.
Positions are in "account fraction per 1.0 of price": P&L of a day = position x price change.
"""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "results" / "2026-12-23_MultiMarketTrend_v1.json"
GROUPS = {
    "metals": ["GOLD", "SILVER", "COPPER", "PLAT"],
    "energy": ["CRUDE_W", "GAS_US"],
    "indices": ["SP500", "NASDAQ", "DAX", "FTSE100", "HANG", "NIKKEI"],
    "currencies": ["EUR", "GBP", "JPY", "AUD", "CAD", "CHF"],
    "bonds": ["US10", "BUND", "GILT"],
    "crops": ["CORN", "WHEAT", "SOYBEAN", "SUGAR11", "COFFEE", "COTTON2", "LIVECOW"],
}
W = [m for g in GROUPS.values() for m in g]
X = [m for g in ("metals", "energy", "indices", "currencies") for m in GROUPS[g]]
LISTS = {"X": X, "W": W}
GROUP_OF = {m: g for g, ms in GROUPS.items() for m in ms}
START, END, DATA_END = "2000-01-01", "2023-12-31", "2023-12-31"
RISK, WARMUP, YEAR = 0.0025, 260, 252
CFD_RATE = 0.025


def load(folder, m, end=DATA_END):
    """Last price of each weekday: joined (adj), as traded (px), and whether the contract changed (roll)."""
    folder = Path(folder)
    a = pd.read_csv(folder / "adjusted_prices_csv" / f"{m}.csv", parse_dates=["DATETIME"]).set_index("DATETIME")["price"]
    r = pd.read_csv(folder / "multiple_prices_csv" / f"{m}.csv", parse_dates=["DATETIME"]).set_index("DATETIME")
    r = r[["PRICE", "PRICE_CONTRACT"]].dropna()
    a = a.dropna()
    d = pd.DataFrame({
        "adj": a.groupby(a.index.normalize()).last(),
        "px": r.PRICE.groupby(r.index.normalize()).last(),
        "con": r.PRICE_CONTRACT.groupby(r.index.normalize()).last(),
    }).dropna()
    d = d[(d.index.dayofweek < 5) & (d.index <= end)]
    d["sig"] = d.adj.diff().ewm(span=40, min_periods=40).std()
    d["roll"] = d.con.ne(d.con.shift()) & d.con.shift().notna()
    return d


def signals(d, kind):
    """What each close says, using that close and earlier ones only."""
    p = d.adj
    if kind == "M":
        s = sum(np.sign(p - p.shift(n)) for n in (21, 63, 252)) / 3
        # the week's last trading day, known from the calendar: next row falls in another week
        wk = p.index.to_period("W")
        last = np.append(wk[1:] != wk[:-1], False)
        return s.to_numpy(), last
    n = 50 if kind == "F" else 100
    if kind == "F":
        fast, slow = p.rolling(50).mean(), p.rolling(100).mean()
    else:
        fast, slow = p, p.rolling(200).mean()
    hi, lo = p >= p.rolling(n).max(), p <= p.rolling(n).min()
    return np.where(hi & (fast > slow), 1, np.where(lo & (fast < slow), -1, 0)), None


def simulate(d, kind):
    """Position held after each close, and which trade it belongs to. Decided at close i, traded at close i+1."""
    p, sg = d.adj.to_numpy(), d.sig.to_numpy()
    sig, weekly = signals(d, kind)
    k = 4 if kind == "F" else 8
    unit = 8 if kind == "S" else 4          # full position: `unit` daily moves = RISK
    n = len(p)
    want = np.zeros(n)                      # position wanted at close i, held from close i+1
    tid = np.zeros(n, dtype=int)
    side, stop, best, size, score, t, quiet = 0, 0.0, 0.0, 0.0, 0.0, 0, -1
    for i in range(WARMUP, n):
        if side:
            best = max(best, p[i]) if side > 0 else min(best, p[i])
            lvl = best - side * k * sg[i]
            stop = max(stop, lvl) if side > 0 else min(stop, lvl)   # only ever tightens
            if (p[i] - stop) * side < 0:
                side, size, score = 0, 0.0, 0.0
                quiet = i + 20
                if kind != "M":
                    want[i] = 0.0
                    continue
        if kind == "M":
            if weekly[i] and i > quiet and sig[i] != 0 and sig[i] != score:
                new = 1 if sig[i] > 0 else -1
                if new != side:
                    side, best, stop, t = new, p[i], p[i] - new * k * sg[i], t + 1
                score = sig[i]
                size = abs(score) * RISK / (unit * sg[i])
        elif side == 0 and sig[i] != 0:
            side, best, t = int(sig[i]), p[i], t + 1
            stop, size = p[i] - side * k * sg[i], RISK / (unit * sg[i])
        want[i] = side * size
        tid[i] = t if side else 0
    pos = np.append(0.0, want[:-1])
    return pd.DataFrame({"pos": pos, "trade": np.append(0, tid[:-1])}, index=d.index)


def spread_moves(folder, data):
    """Cost per side in daily moves: the larger of 2% and 3x the measured spread cost over the last year."""
    sp = pd.read_csv(Path(folder) / "csvconfig" / "spreadcosts.csv").set_index("Instrument").SpreadCost
    return {m: max(0.02, 3 * float(sp[m]) / float(d.sig.iloc[-252:].mean())) for m, d in data.items()}


def market_pnl(d, s, c):
    """Daily P&L before costs, trading cost at 1x, CFD financing. A trade's closing cost stays with that trade."""
    held = s.pos.shift().fillna(0)
    gross = held * d.adj.diff().fillna(0)
    turn = (s.pos - held).abs() + 2 * np.minimum(held.abs(), s.pos.abs()) * (d.roll & (held * s.pos > 0))
    cost = turn * c * d.sig.fillna(0)
    days = d.index.to_series().diff().dt.days.fillna(0)
    fin = held.abs() * d.px.shift().fillna(0) * CFD_RATE * days / 365
    return pd.DataFrame({"gross": gross, "cost": cost, "fin": fin})


def trades(d, s, c):
    """Profit per trade, in R (1R = 0.25% of the account), costs included."""
    pos, tr = s.pos.to_numpy(), s.trade.to_numpy()
    adj, sg, roll = d.adj.to_numpy(), d.sig.fillna(0).to_numpy(), d.roll.to_numpy()
    out = {}
    for i in np.flatnonzero((pos != 0) | (np.append(0, pos[:-1]) != 0)):
        if i == 0:
            continue
        a, b = pos[i - 1], pos[i]
        ta, tb = tr[i - 1], tr[i]
        if a:
            e = out.setdefault(ta, [d.index[i - 1], None, np.sign(a), 0.0])
            e[1] = d.index[i]
            e[3] += a * (adj[i] - adj[i - 1])
        if ta == tb:
            out[ta][3] -= (abs(b - a) + 2 * min(abs(a), abs(b)) * roll[i]) * c * sg[i]
        else:
            if a:
                out[ta][3] -= abs(a) * c * sg[i]
            if b:
                out.setdefault(tb, [d.index[i], d.index[i], np.sign(b), 0.0])[3] -= abs(b) * c * sg[i]
    return [(a, b, int(x), r / RISK) for a, b, x, r in out.values() if b >= pd.Timestamp(START)]


def sharpe(r):
    return float(r.mean() / r.std() * np.sqrt(YEAR)) if r.std() > 0 else 0.0


def curve(r, lam=1.0):
    e = np.cumprod(1 + lam * np.asarray(r))
    peak = np.maximum.accumulate(np.append(1.0, e))[1:]
    return e, float((1 - e / peak).max())


def at_drop(r, target=0.12):
    """Yearly growth when the size is scaled so the worst drop equals `target`."""
    lo, hi = 0.0, 200.0
    r = np.asarray(r)
    hi = min(hi, 0.5 / abs(r.min()))
    for _ in range(50):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if curve(r, mid)[1] < target else (lo, mid)
    e, _ = curve(r, lo)
    return lo, (float(e[-1] ** (YEAR / len(r)) - 1) if e[-1] > 0 else -1.0)


def random_dates(data, pos, cost, names, days, real, runs=1000, seed=20261223):
    """Share of runs, same positions slid to a random date, that the real Sharpe ratio beats."""
    rng = np.random.default_rng(seed)
    shifts = rng.uniform(0.05, 0.95, runs)
    parts = []
    for m in names:
        d = data[m].reindex(days)
        ok = np.flatnonzero(d.adj.notna().to_numpy() & (days >= data[m].index[WARMUP]))
        dd = data[m].loc[days[ok]]
        prev = data[m].sig.shift().loc[dd.index].to_numpy()
        z = data[m].adj.diff().loc[dd.index].to_numpy() / prev
        w = pos[m].shift().loc[dd.index].to_numpy() * prev
        parts.append((ok, z, w, cost[m].loc[dd.index].to_numpy()))
    res = np.empty(runs)
    for j, f in enumerate(shifts):
        tot = np.zeros(len(days))
        for ok, z, w, c in parts:
            s = int(f * len(ok))
            tot[ok] += np.roll(w, s) * z - np.roll(c, s)
        res[j] = sharpe(tot)
    return float((res < real).mean() * 100), float(np.median(res)), float(np.percentile(res, 95))


def check(folder):
    data = {m: load(folder, m) for m in W}
    print("market      first       joins       days  roll/yr  biggest daily moves (in normal daily moves)")
    for m, d in data.items():
        z = (d.adj.diff() / d.sig.shift())["2000":]
        top = z.abs().nlargest(3)
        rev = [round(float(z.shift(-1)[i]), 1) for i in top.index]
        yrs = max(1, (d.index[-1] - max(d.index[0], pd.Timestamp("2000"))).days / 365)
        jump = (d.adj.diff() - d.px.diff()).where(~d.roll).abs()["2000":] / d.sig
        print(f"{m:9s} {d.index[0].date()}  {d.index[WARMUP].date()}  {len(d):6d} {d.roll['2000':].sum()/yrs:6.1f}   "
              + ", ".join(f"{i.date()} {z[i]:+.1f} then {r:+.1f}" for i, r in zip(top.index, rev))
              + f"   joined-vs-traded gaps outside rolls: {(jump > 0.5).sum()}")
    print("cost per side, daily moves:", {k: round(v, 3) for k, v in spread_moves(folder, data).items()})
    # no look-ahead: cutting the prices in mid-2012 must not change anything before that
    for m in ("GOLD", "CRUDE_W", "JPY"):
        short = load(folder, m, "2012-06-29")
        for k in "FSM":
            a, b = simulate(data[m], k), simulate(short, k)
            assert np.allclose(a.pos.loc[:short.index[-1]].iloc[:-6], b.pos.iloc[:-6]), (m, k)
    # made-up prices: a steady climb must pay, a coin-flip walk must not
    rng = np.random.default_rng(1)
    idx = pd.bdate_range("1990-01-01", periods=6000)
    for k in "FSM":
        out = []
        for drift in (0.15, 0.0):
            tot = []
            for _ in range(6):
                q = pd.Series(1000 + np.cumsum(rng.normal(drift, 1, 6000)), idx)
                d = pd.DataFrame({"adj": q, "px": q, "roll": False})
                d["sig"] = q.diff().ewm(span=40, min_periods=40).std()
                tot.append(sharpe(market_pnl(d, simulate(d, k), 0.0).gross))
            out.append(round(float(np.mean(tot)), 2))
        print("made-up prices", k, "Sharpe with drift / without:", out)
        assert out[0] > 0.7 and abs(out[1]) < 0.3
    # adding up trades must equal adding up days
    for m in ("GOLD", "SP500"):
        for k in "FSM":
            s = simulate(data[m], k)
            q = market_pnl(data[m], s, 0.03)
            t = sum(x[3] for x in _all_trades(data[m], s, 0.03)) * RISK
            assert abs(t - (q.gross - q.cost).sum()) < 1e-9, (m, k, t)
    print("engine checks passed")


def _all_trades(d, s, c):
    global START
    keep, START = START, "1900-01-01"
    try:
        return trades(d, s, c)
    finally:
        START = keep


def run(folder):
    data = {m: load(folder, m) for m in W}
    cm = spread_moves(folder, data)
    days = pd.DatetimeIndex(sorted(set().union(*[d.loc[START:END].index for d in data.values()])))
    out = {"data_commit": "bbf5cf823e16be1cca27493a94099eb8cf33f6e7", "period": [START, END],
           "cost_per_side_daily_moves": {k: round(v, 4) for k, v in cm.items()}, "versions": {}}
    daily = {}
    for kind in "FSM":
        pos, cost, pnl, tr = {}, {}, {}, {}
        for m, d in data.items():
            s = simulate(d, kind)
            q = market_pnl(d, s, cm[m])
            pos[m], cost[m] = s.pos, q.cost
            pnl[m] = q.reindex(days).fillna(0)
            tr[m] = trades(d, s, cm[m])
        for ln, names in LISTS.items():
            g = sum(pnl[m].gross for m in names)
            c = sum(pnl[m].cost for m in names)
            f = sum(pnl[m].fin for m in names)
            r = g - c
            ts = [(m,) + t for m in names for t in tr[m]]
            R = np.array([t[4] for t in ts])
            lam, cagr = at_drop(r)
            yrs = r.groupby(r.index.year).sum()
            mk = {m: float((pnl[m].gross - pnl[m].cost).sum()) for m in names}
            tot = float(r.sum())
            grp = {}
            loo = {}
            for gn in GROUPS:
                inn = [m for m in names if GROUP_OF[m] == gn]
                if inn:
                    rg = sum(pnl[m].gross - pnl[m].cost for m in inn)
                    grp[gn] = {"sharpe": sharpe(rg), "share": float(rg.sum()) / tot}
                    loo[gn] = sharpe(r - rg)
            beats, med, p95 = random_dates(data, pos, cost, names, days, sharpe(r))
            late = slice("2012-01-01", None)
            r2 = g - 2 * c
            openpos = sum((pos[m].reindex(days).ffill() != 0).astype(int) for m in names)
            pf = float(R[R > 0].sum() / -R[R < 0].sum())
            v = {
                "trades": len(R), "pf": pf, "win": float((R > 0).mean() * 100), "avg_r": float(R.mean()),
                "sharpe": sharpe(r), "sharpe_2000_2011": sharpe(r[:"2011-12-31"]), "sharpe_2012_2023": sharpe(r[late]),
                "sharpe_before_costs": sharpe(g), "sharpe_double": sharpe(r2), "sharpe_double_2012_2023": sharpe(r2[late]),
                "sharpe_cfd": sharpe(r - f), "sharpe_cfd_2012_2023": sharpe((r - f)[late]),
                "own_size_year": float(curve(r)[0][-1] ** (YEAR / len(r)) - 1), "own_size_drop": curve(r)[1],
                "scale_to_12": lam, "year_at_12": cagr, "year_at_12_cfd": at_drop(r - f)[1],
                "year_at_12_2012_2023": at_drop(r[late])[1],
                "beats_random": beats, "random_median": med, "random_p95": p95,
                "years": {int(y): float(x) for y, x in yrs.items()}, "good_years": int((yrs > 0).sum()),
                "top_year_share": float(yrs.max() / tot), "markets": mk, "top_market_share": max(mk.values()) / tot,
                "groups": grp, "leave_out": loo, "open_median": float(openpos.median()), "open_max": int(openpos.max()),
                "long_r": float(R[[t[3] > 0 for t in ts]].sum()), "short_r": float(R[[t[3] < 0 for t in ts]].sum()),
                "top5pct_share": float(np.sort(R)[::-1][:max(1, len(R) // 20)].sum() / R.sum()),
            }
            v["bar"] = {
                "1 profit factor": v["pf"] >= 1.2 and v["trades"] >= 150,
                "2 worth the risk": v["year_at_12"] >= 0.04,
                "3 still alive": v["sharpe"] >= 0.5 and v["sharpe_2012_2023"] >= 0.3,
                "4 not luck": beats > 95,
                "5 spread out": tot > 0 and v["good_years"] >= 15 and v["top_year_share"] <= 1 / 3 and v["top_market_share"] <= 1 / 3,
                "6 double costs": v["sharpe_double"] >= 0.4 and v["sharpe_double_2012_2023"] > 0,
                "7 no single group": min(loo.values()) >= 0.3,
            }
            v["pass"] = all(v["bar"].values())
            key = f"{ln}-{kind}"
            out["versions"][key] = v
            daily[key] = r
            print(f"{key} n={v['trades']} PF={pf:.2f} SR={v['sharpe']:.2f} ({v['sharpe_2000_2011']:.2f}/{v['sharpe_2012_2023']:.2f}) "
                  f"gross={v['sharpe_before_costs']:.2f} 2x={v['sharpe_double']:.2f} cfd={v['sharpe_cfd']:.2f} @12%={cagr*100:.1f}% "
                  f"rnd={beats:.1f}% yrs={v['good_years']}/24 open={v['open_median']:.0f}/{v['open_max']} "
                  f"loo={min(loo.values()):.2f} fails={[k for k, x in v['bar'].items() if not x]}")
    # how it moves together with stocks and with the BTC bot (weekly)
    sp = data["SP500"]
    spr = (sp.adj.diff() / sp.px.shift()).reindex(days).fillna(0)
    out["sp500_excess_sharpe"] = sharpe(spr)
    b = json.loads((ROOT / "results/runs/2026-12-15_BTC_TRENDH4_v1b.json").read_text())
    bt = next(v for v in b["variations"] if v["id"] == "n20_k4_sma200")["trades"]
    for key, r in daily.items():
        wk = r.resample("W").sum()
        out["versions"][key]["corr_sp500"] = float(wk.corr(spr.resample("W").sum()))
        out["versions"][key]["corr_btc_bot"] = float(btc_weekly(bt).corr(wk))
    OUT.write_text(json.dumps(out, indent=1))
    pd.DataFrame(daily).to_csv("/tmp/mmt_daily.csv")
    print("wrote", OUT)


def btc_weekly(bt):
    """BTC bot's R per week, booked on each trade's date in the results file: [date, side, minutes, R, exit]."""
    r = pd.Series([x[3] for x in bt], pd.to_datetime([x[0] for x in bt]))
    return r.resample("W").sum().loc[:"2023-12-31"]


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True, help="pysystemtrade/data/futures folder")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    check(a.data) if a.check else run(a.data)
