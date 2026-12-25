"""Do the Bitcoin bot's rules work on other markets? Plan: results/plans/2026-12-25_Transfer_v1_plan.md

Plain English: replays the demo bot's frozen rules on about 206 other markets in 21 groups. Step 1 and 2 only see prices up to the end of 2022.
Step 3 opens 2023 to 2025 once, for the versions that step 2 wrote down.

Usage:  pip install numpy pandas numba pyarrow requests
        python backtests/transfer_data.py --out /tmp/tr --part cfd      (then stocks, then coins)
        python backtests/transfer_v1.py --data /tmp/tr --gate BTCUSDm_M1.csv     must reproduce the Bitcoin backtest, 427 trades
        python backtests/transfer_v1.py --data /tmp/tr --quality                 broken or missing prices
        python backtests/transfer_v1.py --data /tmp/tr --discover                steps 1 and 2, writes the frozen picks
        python backtests/transfer_v1.py --data /tmp/tr --check                   step 3, once

Results are in R after costs (1R = distance from entry to the first stop). Main case: no overnight fee.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numba as nb
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import niche_lib as L  # noqa: E402
from results_format import compute_stats  # noqa: E402

RESULTS = Path(__file__).resolve().parents[1] / "results"
PICKS, OUT = RESULTS / "2026-12-25_Transfer_v1_discovery.json", RESULTS / "2026-12-25_Transfer_v1_check.json"
DAY, RUNS = 1440, 1000
CUT, END = L.to_min("2023-01-01"), L.to_min("2026-01-01")
BROKEN = {"AA", "DD", "DOW", "UTX"}                      # a company split the source never adjusted for: a fake jump of -74% to +115%
KNOWN = ("Gold (known)", "Bitcoin (known)")
EXACT = (20, 0, 4)                                        # bars, buy only, trail in ATR
VERSIONS = [(n, lo, k) for n in (20, 100) for lo in (0, 1) for k in (4, 8)]

COST = {"Metals": 0.10, "Energy": 0.06, "Farm goods": 0.20, "US indices": 0.03, "Europe indices": 0.03, "Asia-Pacific indices": 0.04,
        "Main currencies": 0.015, "Currency crosses": 0.025, "Smaller currencies": 0.08, "Government bonds": 0.03, "Gold (known)": 0.03,
        "Newer coins": 0.14, "Bitcoin (known)": 0.12}
COST1 = {"XPTUSD": 0.15, "XPDUSD": 0.35, "XCUUSD": 0.08, "NATGASUSD": 0.35, "USDTRY": 0.15}
SMALL_FEE = ("Main currencies", "Currency crosses", "Smaller currencies", "Government bonds")


def vname(v):
    return f"{v[0]} bars, {'buy only' if v[1] else 'both ways'}, trail {v[2]}"


@nb.njit(cache=True)
def sim(O, H, Lo, C, atr, j, side, fill, k):
    """Same walk as niche_ideas_v1.trend_sim: first stop 2 ATR, trailing stop k ATR. Returns gross R, exit bar, 1 if still open at the end."""
    risk = 2 * atr[j]
    stop, ext, x, n = fill - side * risk, (H[j] if side > 0 else Lo[j]), j, len(O)
    while True:
        if x > j and side * (O[x] - stop) <= 0:
            return side * (O[x] - fill) / risk, x, 0
        if side * ((Lo[x] if side > 0 else H[x]) - stop) <= 0:
            return side * (stop - fill) / risk, x, 0
        if side > 0:
            ext = max(ext, H[x])
            stop = max(stop, ext - k * atr[x])
        else:
            ext = min(ext, Lo[x])
            stop = min(stop, ext + k * atr[x])
        x += 1
        if x >= n:
            return side * (C[n - 1] - fill) / risk, n - 1, 1


@nb.njit(cache=True)
def signals(O, H, Lo, C, atr, sma, hh, ll, ok, long_only, k, out):
    n, j = 0, 220
    while j < len(O):
        up = ok[j] and H[j] > hh[j] and C[j - 1] > sma[j]
        dn = ok[j] and Lo[j] < ll[j] and C[j - 1] < sma[j] and not long_only
        if up == dn:
            j += 1
            continue
        side = 1 if up else -1
        fill = max(O[j], hh[j]) if up else min(O[j], ll[j])
        r, x, e = sim(O, H, Lo, C, atr, j, side, fill, k)
        f, _, _ = sim(O, H, Lo, C, atr, j, -side, fill, k)
        for q, val in enumerate((float(j), float(x), float(side), fill, r, f, float(e))):
            out[n, q] = val
        n += 1
        j = x + 1
    return n


@nb.njit(cache=True)
def table(O, H, Lo, C, atr, ok, k):
    """Gross R of a trade opened at every bar's opening price, both directions."""
    res = np.full((len(O), 2), np.nan)
    for j in range(220, len(O)):
        if ok[j]:
            for s in (0, 1):
                res[j, s] = sim(O, H, Lo, C, atr, j, 1 - 2 * s, O[j], k)[0]
    return res


class Market:
    """4-hour bars up to `last`, trades opened from `first`. Indicators use earlier bars only."""

    def __init__(self, name, group, z, first, last):
        k = z["T"] < last
        self.name, self.group, self.first = name, group, first
        self.T, self.O, self.H, self.L, self.C = z["T"][k], *(z[x][k].astype(float) for x in "OHLC")
        H, Lo, C = self.H, self.L, self.C
        top, low = np.maximum(self.O, C), np.minimum(self.O, C)       # a wick 3 times beyond the bar's own prices is a broken print (ATOM, one minute)
        H[H > 3 * top], Lo[Lo < low / 3] = top[H > 3 * top], low[Lo < low / 3]
        pc = np.r_[C[:1], C[:-1]]
        tr = np.maximum(H - Lo, np.maximum(abs(H - pc), abs(Lo - pc)))
        self.atr = pd.Series(tr).rolling(20).mean().shift(1).to_numpy()
        self.sma = pd.Series(C).rolling(200).mean().shift(1).to_numpy()
        self.cost = COST1.get(name, 0.08 if group.startswith("Stocks") else COST[group]) / 100
        self.fee = 0.00005 if group in SMALL_FEE else 0.0002
        self.ok = (self.T >= first) & ~np.isnan(self.atr) & (self.atr > 0) & ~np.isnan(self.sma) & (self.T % DAY != 1200)
        self.tabs = {}

    def trades(self, v):
        n, long_only, k = v
        if len(self.T) < 230:
            return pd.DataFrame()
        hh, ll = pd.Series(self.H).rolling(n).max().shift(1).to_numpy(), pd.Series(self.L).rolling(n).min().shift(1).to_numpy()
        buf = np.zeros((len(self.T), 7))
        m = signals(self.O, self.H, self.L, self.C, self.atr, self.sma, hh, ll, self.ok, bool(long_only), float(k), buf)
        d = pd.DataFrame(buf[:m], columns=["j", "x", "side", "fill", "g", "gf", "open"])
        j, x = d.j.astype(int).to_numpy(), d.x.astype(int).to_numpy()
        d["t"], d["tx"] = self.T[j], self.T[x]
        cr = self.cost * d.fill / (2 * self.atr[j])
        nights = [L.rollovers("XAU", a, b) for a, b in zip(d.t, d.tx)]
        fr = np.array(nights) * self.fee * d.fill / (2 * self.atr[j])
        d["r"], d["rf"], d["r2"], d["fee"] = d.g - cr, d.gf - cr, d.g - 2 * cr, d.g - cr - fr
        d["cr"], d["market"] = cr, self.name
        return d

    def net(self, k):
        if k not in self.tabs:
            t = table(self.O, self.H, self.L, self.C, self.atr, self.ok, float(k)) if len(self.T) > 230 else np.full((len(self.T), 2), np.nan)
            self.tabs[k] = t - (self.cost * self.O / (2 * self.atr))[:, None]
        return self.tabs[k]


def load(folder, first_of, last, kinds=("cfd", "coin", "stk")):
    out = []
    for f in sorted(x for k in kinds for x in folder.glob(f"{k}/*.npz")):
        if f.stem in BROKEN:
            continue
        z = np.load(f)
        g = json.loads(str(z["meta"]))["group"]
        out.append(Market(f.stem, g, z, first_of(g), last))
    return [m for m in out if len(m.T) > 230 and m.ok.any()]


def first_day(g):
    return L.to_min("2016-07-02" if g.startswith("Stocks") else "2019-01-01" if g == "Newer coins" else "2005-01-01")


def split_day(g):
    return None if g == "Newer coins" else L.to_min("2020-01-01" if g.startswith("Stocks") else "2015-01-01")


def shift_test(ms, d, k, a, b, real):
    """Move the whole group's trades by the same number of days inside [a, b), wrapping around. Same directions, entry at the opening price."""
    span = (b - a) // DAY
    shifts = np.arange(14, span - 14)
    if len(shifts) > RUNS:
        shifts = np.random.default_rng(1).choice(shifts, RUNS, replace=False)
    tot, cnt = np.zeros(len(shifts)), np.zeros(len(shifts))
    by = {m.name: m for m in ms}
    for name, q in d.groupby("market"):
        m = by[name]
        net, good = m.net(k), np.flatnonzero(m.ok & (m.T >= a) & (m.T < b))
        T = m.T[good]
        new = a + (q.t.to_numpy()[None, :] - a + shifts[:, None] * DAY) % (span * DAY)
        i = np.searchsorted(T, new)
        hit = i < len(T)
        i = np.minimum(i, len(T) - 1)
        hit &= T[i] - new <= 5 * DAY                        # the market did not trade then (before it started, or a long hole)
        r = net[good[i], ((1 - q.side.to_numpy()) // 2).astype(int)[None, :].repeat(len(shifts), 0)]
        hit &= ~np.isnan(r)
        tot += np.where(hit, r, 0).sum(1)
        cnt += hit.sum(1)
    return float((tot / np.maximum(cnt, 1) < real).mean() * 100)


def flip_test(d, real):
    _, mon = np.unique(pd.to_datetime(d.t * 60, unit="s").dt.strftime("%Y-%m"), return_inverse=True)
    rng, r, f = np.random.default_rng(2), d.r.to_numpy(), d.rf.to_numpy()
    return float(np.mean([np.where((rng.random(mon.max() + 1) < .5)[mon], r, f).mean() < real for _ in range(RUNS)]) * 100)


def score(ms, d, v, a, b):
    """Everything about one version on one group, trades opened in [a, b)."""
    d = d[(d.t >= a) & (d.t < b)].sort_values("t")
    if len(d) < 5:
        return dict(n=len(d), works=False)
    st, N = compute_stats(d.r), sum(bool((m.ok & (m.T >= a) & (m.T < b)).any()) for m in ms)
    real = float(d.r.mean())
    pfs = d.groupby("market").r.apply(L.pf_of)
    beats = dict(other_dates=round(shift_test(ms, d, v[2], a, b, real), 1))
    if not v[1]:
        beats["coin_flip"] = round(flip_test(d, real), 1)
    yr = d.groupby(pd.to_datetime(d.t * 60, unit="s").dt.year).r
    always = float(np.where(d.side > 0, d.r, d.rf).sum())
    s = dict(n=st["n"], markets=N, pf=st["pf"], avg_r=st["avg_r"], win=st["win"], total_r=round(st["tot_r"] / N, 2),
             drop_r=round(compute_stats(d.sort_values("tx").r / N)["dd_r"], 2), beats=beats, hardest=min(beats.values()),
             markets_pf_above_1=int((pfs > 1).sum()), pf_2x_costs=round(L.pf_of(d.r2), 3), pf_with_fee=round(L.pf_of(d.fee), 3),
             pf_no_costs=round(L.pf_of(d.g), 3), cost_r=round(float(d.cr.mean()), 3), always_long_total=round(always / N, 2),
             longs=[int((d.side > 0).sum()), round(L.pf_of(d.r[d.side > 0]), 3)], shorts=[int((d.side < 0).sum()), round(L.pf_of(d.r[d.side < 0]), 3) if (d.side < 0).any() else None],
             years={int(y): [int(len(q)), round(float(q.sum()) / N, 2), round(L.pf_of(q), 2)] for y, q in yr})
    s["works"] = bool(s["pf"] > 1 and s["hardest"] >= 80 and s["markets_pf_above_1"] >= N / 2 and s["n"] >= 30)
    return s


def show(tag, s):
    if s["n"] < 5:
        return f"{tag:58s} n {s['n']}"
    return (f"{tag:58s} n {s['n']:5d} mk {s['markets']:3d} PF {s['pf']:.2f} (0c {s['pf_no_costs']:.2f} 2c {s['pf_2x_costs']:.2f} fee {s['pf_with_fee']:.2f}) avg {s['avg_r']:+.3f} "
            f"tot {s['total_r']:+6.1f} dd {s['drop_r']:4.1f} beats {s['beats']} mk>1 {s['markets_pf_above_1']} {'WORKS' if s['works'] else ''}")


def grouped(ms):
    g = {}
    for m in ms:
        g.setdefault(m.group, []).append(m)
    return g


def all_trades(ms, v):
    return pd.concat([m.trades(v) for m in ms], ignore_index=True)


def per_market(ms, d, a, s, b):
    out = {}
    for m in ms:
        q = d[(d.market == m.name) & (d.t >= a) & (d.t < b)]
        e, l_ = (q[q.t < s], q[q.t >= s]) if s else (q[:0], q)
        out[m.name] = dict(n=len(q), pf=round(L.pf_of(q.r), 3) if len(q) else None, avg=round(float(q.r.mean()), 4) if len(q) else None,
                           early=[len(e), round(float(e.r.mean()), 4) if len(e) else None], late=[len(l_), round(float(l_.r.mean()), 4) if len(l_) else None])
    return out


def discover(folder, kinds):
    out = json.loads(PICKS.read_text()) if PICKS.exists() else {}
    for g, ms in grouped(load(folder, first_day, CUT, kinds)).items():
        if g in out:
            sys.exit(f"{g} is already frozen")
        a, s = first_day(g), split_day(g)
        d = all_trades(ms, EXACT)
        r = dict(exact=score(ms, d, EXACT, a, CUT), markets=per_market(ms, d, a, s, CUT))
        print(show(g, r["exact"]))
        r["works"] = r["exact"]["works"]
        r["improving"] = False
        if s:
            r["early"], r["late"] = score(ms, d, EXACT, a, s), score(ms, d, EXACT, s, CUT)
            r["improving"] = bool(r["late"]["works"] and r["late"]["avg_r"] > r["early"].get("avg_r", 0))
            print(show("   early", r["early"]))
            print(show("   late", r["late"]))
        if g not in KNOWN and (r["works"] or r["improving"]):
            lo = a if r["works"] else s
            vs = {v: score(ms, all_trades(ms, v), v, lo, CUT) for v in VERSIONS}
            mid = {v: float(np.median([vs[w]["pf"] for w in VERSIONS if sum(p != q for p, q in zip(v, w)) <= 1])) for v in VERSIONS}
            pick = max(VERSIONS, key=lambda v: (round(mid[v], 6), v == EXACT))
            r["versions"] = {vname(v): dict(vs[v], middle_pf=round(mid[v], 3)) for v in VERSIONS}
            r["pick"] = list(pick)
            for v in VERSIONS:
                print(show(f"      {vname(v)} mid {mid[v]:.2f}{' <- PICK' if v == pick else ''}", vs[v]))
        out[g] = r
    PICKS.write_text(json.dumps(out, indent=1))


def persistence(disc, chk):
    """Do markets that improved up to 2022 do better than the others in 2023-2025? Whole groups keep their labels together in the random splits."""
    rows = [(g, m, x["late"][1] - x["early"][1], x["late"][1], x["early"][1], chk[g][m]["avg"]) for g, r in disc.items() if g not in KNOWN
            for m, x in r["markets"].items() if min(x["early"][0], x["late"][0]) >= 20 and chk.get(g, {}).get(m, {}).get("n", 0) >= 20]
    d = pd.DataFrame(rows, columns=["g", "m", "gain", "late", "early", "now"])
    d["imp"] = (d.gain > 0) & (d.late > 0)
    rng = np.random.default_rng(3)

    def split(q):
        real = q.now[q.imp].mean() - q.now[~q.imp].mean()
        blocks = [x.imp.to_numpy() for _, x in q.groupby("g")]
        now = np.concatenate([x.now.to_numpy() for _, x in q.groupby("g")])
        sims = []
        for _ in range(5000):        # shuffle the order of the groups' label blocks, then slide all labels round by a random step
            lab = np.roll(np.concatenate([blocks[i] for i in rng.permutation(len(blocks))]), rng.integers(len(now)))
            sims.append(now[lab].mean() - now[~lab].mean())
        return dict(markets=len(q), improvers=int(q.imp.sum()), improvers_avg=round(float(q.now[q.imp].mean()), 4), rest_avg=round(float(q.now[~q.imp].mean()), 4),
                    improvers_profitable=round(float((q.now[q.imp] > 0).mean() * 100), 1), rest_profitable=round(float((q.now[~q.imp] > 0).mean() * 100), 1),
                    gap=round(float(real), 4), beats=round(float((np.array(sims) < real).mean() * 100), 1),
                    rank_corr_late_vs_now=round(float(q.late.rank().corr(q.now.rank())), 3), rank_corr_gain_vs_now=round(float(q.gain.rank().corr(q.now.rank())), 3))
    st = d.g.str.startswith("Stocks")
    return dict(all=split(d), stocks=split(d[st]), other_markets=split(d[~st]))


def check(folder):
    if OUT.exists():
        sys.exit("2023-2025 was already opened")
    disc, out, chk = json.loads(PICKS.read_text()), {}, {}
    for g, ms in grouped(load(folder, lambda g: CUT, END)).items():
        d = all_trades(ms, EXACT)
        r = dict(exact=score(ms, d, EXACT, CUT, END), grade="Drop")
        chk[g] = per_market(ms, d, CUT, None, END)
        r["markets"] = chk[g]
        print(show(g, r["exact"]))
        dg = disc.get(g, {})
        if dg.get("pick"):
            v = tuple(dg["pick"])
            q = all_trades(ms, v)
            r["pick"], r["picked"] = vname(v), score(ms, q, v, CUT, END)
            print(show("   picked: " + vname(v), r["picked"]))
            for key, vv in (("picked", v), ("exact", EXACT)):
                p = r[key]
                p["strict"] = dict(pf_12=p["pf"] >= 1.2, trades_150=p["n"] >= 150, drop_15=p["drop_r"] <= 15, random_95=p["hardest"] >= 95,
                                   beats_long=bool(vv[1]) or p["total_r"] > p["always_long_total"], years=all(p["years"].get(y, [0, 0])[1] > 0 for y in (2023, 2024, 2025)))
                gr = "Candidate" if all(p["strict"].values()) else "Potential" if p["works"] else "Drop"
                print("      ", key, gr, "missed:", [c for c, z in p["strict"].items() if not z])
                r["grade_" + key] = gr
            r["grade"] = r["grade_picked"]
        out[g] = r
    out["improvers"] = persistence(disc, chk)
    print(json.dumps(out["improvers"], indent=1))
    OUT.write_text(json.dumps(out, indent=1, default=lambda z: z.item()))


CHECKS = dict(pf_12="PF 1.2 or more", trades_150="150+ trades", drop_15="Worst drop 15R or less", random_95="Beats 95% of random",
              beats_long="More than always buying (two-way versions)", years="2023, 2024 and 2025 all profitable")


def export(folder):
    """Standard results file for the dashboard: one row per group, plus the similar versions that were tried. R is an equal share per market."""
    from results_format import make_variation, write_results
    disc, chk = json.loads(PICKS.read_text()), json.loads(OUT.read_text())
    old, new = grouped(load(folder, first_day, CUT)), grouped(load(folder, lambda g: CUT, END))
    vs = []
    for g, r in disc.items():
        if g in KNOWN:
            continue
        for v in [EXACT] + ([w for w in VERSIONS if w != EXACT] if r.get("pick") else []):
            pick = r.get("pick") == list(v)
            d = all_trades(old[g], v)
            d["share"] = d.r / r["exact"]["markets"]
            c, checks = None, {k: False for k in CHECKS}
            if v == EXACT or pick:
                e = all_trades(new[g], v)
                c = chk[g]["picked" if pick else "exact"]
                e["share"] = e.r / c["markets"]
                d = pd.concat([d, e])
                checks = c.get("strict") or dict(pf_12=c["pf"] >= 1.2, trades_150=c["n"] >= 150, drop_15=c["drop_r"] <= 15, random_95=c["hardest"] >= 95,
                                                 beats_long=c["total_r"] > c["always_long_total"], years=all(c["years"].get(str(y), [0, 0])[1] > 0 for y in (2023, 2024, 2025)))
            d = d.sort_values(["t", "market"])
            tr = [[str(L.min_to_ts(t))[:10], int(z), int(t % DAY), q, "end" if o else "stop"] for t, z, q, o in zip(d.t, d.side, d.share, d.open)]
            base = c or r["versions"][vname(v)]
            slug = g.replace("Stocks: ", "").replace(" ", "")
            vs.append(make_variation(f"{'STK_' if g.startswith('Stocks') else ''}{slug}_n{v[0]}_{'long' if v[1] else 'both'}_k{v[2]}", f"{g}: {'exact bot rules' if v == EXACT else vname(v)}",
                                     dict(group=g, breakout=v[0], buy_only=bool(v[1]), trail_atr=v[2]), tr, checks, False,
                                     dict(kind="harder of: other dates, coin flip per month", runs=RUNS, beats_pct=base["hardest"]),
                                     dict(checked_years_pf=c and c["pf"], pf_to_2022=(r["exact"] if v == EXACT else r["versions"][vname(v)])["pf"], pf_cost_2x=base["pf_2x_costs"], pf_with_fee=base["pf_with_fee"])))
    write_results(dict(
        test_id="2026-12-25_MULTI_TRANSFER_v1", run_date="2026-12-25", kind="backtest", market="MULTI", symbol="21 groups of markets", strategy="Bitcoin bot's rules on other markets",
        strategy_id="TRANSFER", version="v1", period="in_sample", data={"file": "Oanda (Hugging Face), Alpaca, Binance", "from": "2005-01-01", "to": "2025-12-31"},
        costs=dict(note="0.015% to 0.35% round trip by market, no overnight fee"), script="backtests/transfer_v1.py",
        pass_bar=dict(text=["Judged on 2023 to 2025 only. " + "; ".join(CHECKS.values())], checks=CHECKS), fixed_settings={}, grid=dict(groups=len(disc) - 1),
        verdict="fail", summary="See results/2026-12-25_Transfer_v1.md", next="See results/2026-12-25_Transfer_v1.md", variations=vs))
    print(len(vs), "rows,", sum(len(v["trades"]) for v in vs), "trades")


def gate(csv):
    import niche_ideas_v1 as N
    m = L.load_m1("BTC", csv)
    k = m.t < END
    m = L.M1("BTC", *(x[k] for x in (m.t, m.o, m.h, m.l, m.c, m.spr)))
    L.BTC_SWAP_MODE = "real_pct"
    old = N.test_trend(m, N.Period(), False, only_ids={"n20_k4_sma200"})[0]["trades"]
    new = Market("BTC", "Bitcoin (known)", N.h4_bars(m), 0, END).trades(EXACT)
    a, b = np.array([t["r"] + t["c_r"] + t["s_r"] for t in old]), new.g.to_numpy()
    print(len(a), "old trades,", len(b), "new;", "same results before costs:", len(a) == len(b) and bool(np.allclose(a, b, atol=1e-6)))
    print("PF without fee, this script's costs:", round(L.pf_of(new.r), 3))
    out = {}
    for name, x, y in (("early", "2018-01-01", "2020-01-01"), ("late", "2020-01-01", "2023-01-01"), ("check", "2023-01-01", "2026-01-01")):
        r = new.r[(new.t >= L.to_min(x)) & (new.t < L.to_min(y))]
        out[name] = dict(n=len(r), pf=round(L.pf_of(r), 3), total_r=round(float(r.sum()), 1))
    (RESULTS / "2026-12-25_Transfer_v1_bitcoin.json").write_text(json.dumps(out, indent=1))


def quality(folder):
    for f in sorted(folder.glob("*/*.npz")):
        z = np.load(f)
        meta, T, O, H, Lo, C = json.loads(str(z["meta"])), z["T"], z["O"], z["H"], z["L"], z["C"]
        k = T >= first_day(meta["group"])
        T, O, H, Lo, C = (x[k] for x in (T, O, H, Lo, C))
        if len(T) < 230:
            print(f.stem, "TOO SHORT", len(T))
            continue
        bad = int(((H < np.maximum(O, C) - 1e-9) | (Lo > np.minimum(O, C) + 1e-9) | (Lo <= 0)).sum())
        gap, spike = np.diff(T).max() / DAY, np.exp(np.abs(np.diff(np.log(np.maximum(C, 1e-9)))).max())
        reach = np.maximum(H / np.maximum(O, C), np.minimum(O, C) / np.maximum(Lo, 1e-9)).max()
        flag = bad or gap > 10 or spike > 1.5 or reach > 1.5
        if flag or f.parent.name != "stk":
            print(f"{meta['group'][:24]:24s} {f.stem:9s} {str(L.min_to_ts(T[0]))[:10]} {str(L.min_to_ts(T[-1]))[:10]} bars {len(T):6d} bad {bad} "
                  f"longest hole {gap:.1f}d biggest close-to-close x{spike:.2f} biggest wick x{reach:.2f} {'<<' if flag else ''}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True, type=Path)
    ap.add_argument("--gate", type=Path)
    for x in ("quality", "discover", "check", "export"):
        ap.add_argument("--" + x, action="store_true")
    ap.add_argument("--kinds", nargs="+", default=["cfd", "coin", "stk"], help="which folders to use in --discover")
    a = ap.parse_args()
    if a.gate:
        gate(a.gate)
    if a.quality:
        quality(a.data)
    if a.discover:
        discover(a.data, a.kinds)
    if a.check:
        check(a.data)
    if a.export:
        export(a.data)


if __name__ == "__main__":
    main()
