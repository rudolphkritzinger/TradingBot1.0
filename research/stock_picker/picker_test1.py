"""Test 1 (plan v2): does the Qullamaggie-style picker beat random stocks from the same list?

Usage: python research/stock_picker/picker_test1.py ALPACA_DIR OUT_JSON [--check]
--check stops before any picker return is calculated and only reports the data.

Every month-end: build the tradable list, pick up to 20 stocks from closes up to that day, buy at the next day's open,
hold to the open after the next month-end. A stock that stops trading counts at its last traded price.
"""
import json, re, sys
import numpy as np
import pandas as pd
from panel import build, NOT_STOCK, DEAD_FUNDS

SLOTS, N_RANDOM, SEED = 20, 1000, 20261223
FIRST_MONTH, LAST_DAY = "2016-06", pd.Timestamp("2025-12-31")
WINDOWS = (21, 63, 126)


def is_stock(ticker, name):
    if NOT_STOCK.search(name or "") or (not name and ticker in DEAD_FUNDS):
        return False
    if "." in ticker:
        return bool(re.fullmatch(r"[A-Z]+\.[A-C]", ticker))
    return not re.fullmatch(r"[A-Z]{4}[WURP]", ticker)


def features(b):
    g = b.groupby("company")
    b["c"] = b.close * b["cum"]                       # total return price
    for w in WINDOWS:
        b[f"m{w}"] = b.c / g.c.shift(w) - 1
    b["dollar"], b["range"] = b.close * b.volume, b.high / b.low - 1
    r = g[["dollar", "range"]].rolling(20).mean().reset_index(level=0, drop=True)
    b["dv20"], b["adr"] = r["dollar"], r["range"]
    return b


def cost(dv, price):
    """Round trip: 0.3% at $50M+ a day, rising (on a log scale) to 0.5% at $5M, plus $0.005 a share each way."""
    x = np.clip(np.log(50e6 / dv) / np.log(10), 0, 1)
    return 0.003 + 0.002 * x + 0.01 / price


def setup_state(h):
    c, v = h.sc.values, h.sv.values
    ma = lambda n, k=0: c[len(c) - n - k:len(c) - k].mean()
    m10, m20, m50 = ma(10), ma(20), ma(50)
    adr = (h.high / h.low - 1).values[-20:].mean()
    span = h.sh.values[-10:].max() / h.sl.values[-10:].min() - 1
    return (c[-1] > m10 > m20 > m50 and m10 > ma(10, 5) and m20 > ma(20, 5) and m50 > ma(50, 5)
            and c[-1] / m10 - 1 <= adr and span <= 2.5 * adr and v[-5:].mean() < v[-50:].mean())


def clean_score(h):
    """Eight equal features, 12.5 points each; a feature with several parts gives an equal share per part met."""
    o, hi, lo, c, v = (h[k].values for k in ("so", "sh", "sl", "sc", "sv"))
    parts = []
    y, x = np.log(c[-63:]), np.arange(63)
    parts.append([np.corrcoef(x, y)[0, 1] ** 2 >= 0.80 and np.polyfit(x, y, 1)[0] > 0])
    parts.append([abs(c[-1] - c[-21]) / max(np.abs(np.diff(c[-21:])).sum(), 1e-9) >= 0.35])
    s = pd.Series(c); m10, m20 = s.rolling(10).mean().values, s.rolling(20).mean().values
    parts.append([(c[-40:] > m20[-40:]).mean() >= 0.85, (c[-20:] < m10[-20:]).sum() <= 3])
    w = c[-63:]
    parts.append([(np.maximum.accumulate(w) - w).max() <= 0.35 * (w.max() - w.min())])
    n = len(c)
    lows = [i for i in range(n - 20, n - 2) if lo[i] < min(lo[i - 2:i].min(), lo[i + 1:i + 3].min())]
    parts.append([len(lows) >= 2 and all(lo[a] < lo[z] for a, z in zip(lows, lows[1:]))])
    drops, start = [], n - 20
    for i in lows:
        drops.append(1 - lo[i] / hi[start:i + 1].max()); start = i
    pc = np.r_[c[0], c[:-1]]
    tr = np.maximum(hi, pc) - np.minimum(lo, pc)
    parts.append([len(drops) >= 2 and all(a > z for a, z in zip(drops, drops[1:])), tr[-10:].mean() / tr[-50:].mean() <= 0.7])
    up = c > pc; dn = c < pc
    vu, vd = v[-50:][up[-50:]], v[-50:][dn[-50:]]
    parts.append([len(vu) > 0 and len(vd) > 0 and vu.mean() >= 1.2 * vd.mean(), v[-5:].mean() < 0.7 * v[-50:].mean()])
    adr = (hi / lo - 1)[-20:].mean(); r = (c / pc - 1)[-20:]; gap = (o / pc - 1)[-20:]
    close_pos = ((c - lo) / np.maximum(hi - lo, 1e-9))[-20:]
    parts.append([not ((r < -2 * adr) & (v[-20:] > v[-50:].mean())).any(), not (gap < -adr).any(), (close_pos < 0.25).sum() <= 4])
    return sum(12.5 * np.mean(p) for p in parts)


def holdings_return(b, start, stop, companies):
    """Open on `start` to open on `stop` (or the last close before it), total return. NaN if it never traded in between."""
    d = b[(b.date >= start) & (b.date <= stop) & b.company.isin(companies)]
    g = d.groupby("company")
    first, last = g.first(), g.last()
    buy = (first.open * first["cum"]).where(first.date - start <= pd.Timedelta(days=7))
    final = stop == LAST_DAY
    sell = np.where((last.date == stop) & (not final), last.open, last.close) * last["cum"]
    return (sell / buy - 1).reindex(companies)


def stats(r, dates):
    eq = np.cumprod(1 + r); peak = np.maximum.accumulate(np.r_[1, eq])[1:]
    y = pd.Series(1 + r, index=pd.DatetimeIndex(dates).year).groupby(level=0).prod() - 1
    return {"total": eq[-1] - 1, "per_year": eq[-1] ** (12 / len(r)) - 1, "worst_drop": (1 - eq / peak).max(),
            "years": {int(k): float(x) for k, x in y.items()}}


def main():
    folder, out, check = sys.argv[1], sys.argv[2], "--check" in sys.argv
    b, info, days = build(folder)
    assert b.date.max() <= LAST_DAY, "2026 is locked"
    info["stock"] = [is_stock(t, n) for t, n in zip(info.ticker, info.name)]
    b = features(b)
    ends = pd.Series(days, index=pd.PeriodIndex(days, freq="M")).groupby(level=0).last()
    ends = ends[(ends.index >= FIRST_MONTH) & (ends.index < "2025-12")]
    day_after = {d: days[i + 1] for i, d in enumerate(days[:-1])}
    stock_ids = info.index[info.stock]
    snap = b[b.date.isin(ends.values) & b.company.isin(stock_ids)].set_index("date")
    months = []
    for i, d in enumerate(ends.values):
        s = snap.loc[d].set_index("company")
        start = pd.Timestamp(day_after[d])
        stop = pd.Timestamp(day_after[ends.values[i + 1]]) if i + 1 < len(ends) else LAST_DAY
        ok = (s.close >= 3) & (s.dv20 >= 5e6) & (s.adr >= 0.035)
        tr = s[ok].copy()
        rank = pd.DataFrame({w: s[f"m{w}"].rank(pct=True) for w in WINDOWS})
        tr["score"] = (rank > 0.98).sum(axis=1).reindex(tr.index)
        tr["avg_rank"] = rank.fillna(0).mean(axis=1).reindex(tr.index)
        months.append((pd.Timestamp(d), start, stop, tr, len(s)))
    size = pd.DataFrame({"date": [m[0] for m in months], "all": [m[4] for m in months], "tradable": [len(m[3]) for m in months],
                         "qualify": [(m[3].score > 0).sum() for m in months]})
    print(size.groupby(size.date.dt.year)[["all", "tradable", "qualify"]].agg(["min", "mean"]).round(0).to_string())
    ids = pd.Index(sorted(set().union(*[m[3].index for m in months])))
    print(len(ids), "companies were ever tradable;", int((info.name[ids] == "").sum()), "have no name in Alpaca's list")
    held = b[b.company.isin(ids)].copy()
    if check:
        rep = b.attrs["repairs"]; rep = rep[rep.ticker.isin(set(info.ticker[ids]))]
        rep.to_csv(out + ".repairs.csv", index=False)
        held["jump"] = held.c / held.groupby("company").c.shift() - 1
        j = held[(held.jump > 2) | (held.jump < -0.7)]
        j = j.merge(info[["tickers", "name"]], left_on="company", right_index=True)
        print(len(j), "one-day moves above +200% or below -70%"); print(j[["date", "ticker", "jump", "close", "volume", "name"]].to_string())
        info.loc[ids].assign(noname=lambda x: x.name == "").to_csv(out + ".tradable.csv")
        return
    for k, src in (("so", "open"), ("sh", "high"), ("sl", "low"), ("sc", "close")):
        held[k] = held[src] * held.scum
    held["sv"] = held.volume / held.scum
    hist = {k: g.reset_index(drop=True) for k, g in held.groupby("company")}
    rng = np.random.default_rng(SEED)
    names, rows = ["A", "B", "C"], []
    rand = {v: np.zeros((len(months), N_RANDOM)) for v in names}
    picks_log = []
    for i, (d, start, stop, tr, _) in enumerate(months):
        ret = holdings_return(held, start, stop, tr.index)
        net = (ret - cost(tr.dv20, tr.close)).where(ret.notna(), 0.0)
        q = tr[tr.score > 0].sort_values(["score", "avg_rank"], ascending=False)
        rest, clean = [], []
        for k in q.index:
            h = hist[k]; h = h[h.date <= d].iloc[-130:]
            if len(h) >= 110 and setup_state(h):
                rest.append(k)
                if clean_score(h) >= 70:
                    clean.append(k)
        chosen = {"A": list(q.index[:SLOTS]), "B": rest[:SLOTS], "C": clean[:SLOTS]}
        row = {"date": str(d.date()), "list": net.mean(), "list_gross": ret.fillna(0).mean()}
        arr = net.values
        for v in names:
            n = len(chosen[v]); row[v], row[f"n_{v}"] = net[chosen[v]].sum() / SLOTS, n
            if n:
                pick = np.argpartition(rng.random((N_RANDOM, len(arr))), n - 1, axis=1)[:, :n]
                rand[v][i] = arr[pick].sum(axis=1) / SLOTS
            picks_log += [(str(d.date()), v, info.ticker[k], float(net[k])) for k in chosen[v]]
        rows.append(row)
    m = pd.DataFrame(rows)
    res = {"months": len(m), "list": stats(m.list.values, m.date), "versions": {}}
    for t in ("IWM", "QQQ"):
        k = b[(b.ticker == t)].company.iloc[-1]; x = b[b.company == k]
        res[t] = stats(np.array([holdings_return(x, a, z, [k]).iloc[0] for _, a, z, _, _ in months]), m.date)
    hold_year = pd.to_datetime([x[1] for x in months]).year
    for v in names:
        st, lead = stats(m[v].values, m.date), (m[v] - m.list).values
        total_r = np.prod(1 + rand[v], axis=0) - 1
        by_pick = pd.Series(1 + m[v].values).groupby(hold_year).prod(); by_list = pd.Series(1 + m.list.values).groupby(hold_year).prod()
        ly = pd.Series(lead).groupby(hold_year).sum()
        st.update(avg_picks=float(m[f"n_{v}"].mean()), beats_random=float((st["total"] > total_r).mean()),
                  random_median=float(np.median(total_r)), random_95th=float(np.quantile(total_r, 0.95)),
                  t_stat=float(lead.mean() / (lead.std(ddof=1) / np.sqrt(len(lead)))), lead_per_month=float(lead.mean()),
                  years_won=int((by_pick > by_list).sum()), top_year_share=float(ly.max() / ly.sum()) if ly.sum() > 0 else None,
                  years={int(k): float(x - 1) for k, x in by_pick.items()}, lead_by_year={int(k): float(x) for k, x in ly.items()})
        st["checks"] = {"beats 95% of random": st["beats_random"] >= 0.95, "t-stat 2+": st["t_stat"] >= 2,
                        "7 of 10 years, no year over half": st["years_won"] >= 7 and st["top_year_share"] is not None and st["top_year_share"] <= 0.5,
                        "worst drop within 1.5x": st["worst_drop"] <= 1.5 * res["list"]["worst_drop"]}
        st["pass"] = all(st["checks"].values())
        res["versions"][v] = st
    res["list"]["years"] = {int(k): float(x - 1) for k, x in by_list.items()}
    res["monthly"] = rows
    json.dump(res, open(out, "w"), indent=1, default=float)
    pd.DataFrame(picks_log, columns=["month_end", "version", "ticker", "net_return"]).to_csv(out.replace(".json", "_picks.csv"), index=False)
    print(json.dumps({k: v for k, v in res.items() if k != "monthly"}, indent=1, default=float))


if __name__ == "__main__":
    main()
