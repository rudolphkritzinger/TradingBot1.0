"""ETH trend breakout: 40 new versions of the BTC bot's rules, and the checks that decide if one is really better.

Plain English: tries two sets of changes on ETH, picks one version by how well it AND its close neighbours do, then
asks two hard questions: would it have won on years it wasn't picked on, and does it help other markets too?

Plan (committed before the run): results/plans/2026-12-23_ETH_TrendH4_v2_plan.md. 2026 is never loaded.
Usage: python backtests/eth_trend_v2.py --coins /tmp/coins --exness /folder/with/BTCUSDm_csv
"""
from __future__ import annotations

import argparse
import itertools
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import coins_trend_v1 as X  # noqa: E402
import niche_ideas_v1 as N  # noqa: E402
import niche_lib as L  # noqa: E402
from results_format import compute_stats, make_variation, write_results  # noqa: E402

YEARS = range(2018, 2026)
TEST_ID = "2026-12-23_ETH_TRENDH4_v2"
OPTIONS = dict(n=[10, 20, 30], k=[4, 6], entry=["touch", "close"], sides=["both", "long"],
               quiet=["off", "below", "third"], first=[1.5, 2, 3], btc=["off", "on"])
BASE = dict(n=20, k=4, entry="touch", sides="both", quiet="off", first=2, btc="off")
CHECKS = dict(L.CHECK_LABELS, beats_long="Beats always-long (two-sided versions)", pf_189="PF >= 1.89 (0.10 above current)")


def vid(v):
    return f"n{v['n']}_k{v['k']}_{v['entry']}_{v['sides']}_q{v['quiet']}_s{v['first']}_btc{v['btc']}"


def label(v):
    if v == BASE:
        return "Current rules"
    names = dict(n=f"breakout {v['n']} bars", k=f"trail {v['k']} ATR", entry="enter after the close",
                 sides="longs only", quiet="quiet: below middle" if v["quiet"] == "below" else "quiet: lowest third",
                 first=f"first stop {v['first']} ATR", btc="agree with BTC trend")
    return ", ".join(names[c] for c in BASE if v[c] != BASE[c]).capitalize()


def versions():
    out = [dict(BASE)]
    for keys in (("n", "k", "entry", "sides"), ("quiet", "first", "btc")):
        for combo in itertools.product(*(OPTIONS[c] for c in keys)):
            v = dict(BASE, **dict(zip(keys, combo)))
            if v not in out:
                out.append(v)
    return out


def neighbours(v, vs):
    """Versions that differ in one choice, by one step."""
    res = []
    for w in vs:
        diff = [c for c in BASE if v[c] != w[c]]
        if len(diff) == 1 and abs(OPTIONS[diff[0]].index(v[diff[0]]) - OPTIONS[diff[0]].index(w[diff[0]])) == 1:
            res.append(w)
    return res


class Market:
    """4-hour bars and every level the rules need, all known before the bar opens."""

    def __init__(self, m, btc=None):
        self.m, self.B = m, N.h4_bars(m)
        O, H, Lo, C, T = (self.B[x] for x in "OHLCT")
        pc = np.r_[C[0], C[:-1]]
        self.atr = pd.Series(np.maximum(H - Lo, np.maximum(abs(H - pc), abs(Lo - pc)))).rolling(20).mean().shift(1).values
        self.sma = pd.Series(C).rolling(200).mean().shift(1).values
        self.hh = {n: pd.Series(H).rolling(n).max().shift(1).values for n in OPTIONS["n"]}
        self.ll = {n: pd.Series(Lo).rolling(n).min().shift(1).values for n in OPTIONS["n"]}
        vol = pd.Series(self.atr / pc)
        past = vol.shift(1).rolling(500, min_periods=200)
        self.quiet = dict(off=np.ones(len(O), bool), below=(vol < past.median()).values, third=(vol < past.quantile(1 / 3)).values)
        self.btc = None
        if btc is not None:         # side of BTC's own trend at its last completed bar before this one
            b = pd.Series(np.sign(btc.B["C"] - pd.Series(btc.B["C"]).rolling(200).mean().values), index=btc.B["T"] + 240)
            self.btc = b.reindex(T, method="ffill").fillna(0).values

    def entry(self, j, v):
        """(side, fill) of a new trade at bar j, or None."""
        O, H, Lo, C = (self.B[x] for x in "OHLC")
        hh, ll = self.hh[v["n"]], self.ll[v["n"]]
        if v["entry"] == "touch":
            up, dn = H[j] > hh[j], Lo[j] < ll[j]
        else:
            up, dn = C[j - 1] > hh[j - 1], C[j - 1] < ll[j - 1]
        up, dn = up and C[j - 1] > self.sma[j], dn and C[j - 1] < self.sma[j]
        if up == dn or not self.quiet[v["quiet"]][j]:
            return None
        side = 1 if up else -1
        if (side < 0 and v["sides"] == "long") or (v["btc"] == "on" and self.btc[j] != side):
            return None
        if v["entry"] == "close":
            return side, O[j]
        return side, (max(O[j], hh[j]) if up else min(O[j], ll[j]))

    def run(self, v):
        T, out, j = self.B["T"], [], 220
        while j < len(T):
            hit = None if np.isnan(self.atr[j]) or T[j] % N.DAY == 1200 else self.entry(j, v)
            if hit is None:
                j += 1
                continue
            side, fill = hit
            res = N.trend_sim(self.m, self.B, j, side, fill, self.atr, v["k"], False, v["first"])
            flip = N.trend_sim(self.m, self.B, j, -side, fill, self.atr, v["k"], False, v["first"])
            last = min(res["exit_bar"], len(T) - 1)
            out.append(dict(t=int(T[j]), t_exit=int(T[last]), date=N.dstr(T[j]), side=side, r=res["r"], c_r=res["c_r"],
                            s_r=res["s_r"], why=res["why"], r_flip=flip["r"], stop_pct=v["first"] * self.atr[j] / fill * 100))
            j = max(res["exit_bar"], j) + 1
        return out

    def random_longs(self, v, count=2000, seed=7):
        T = self.B["T"]
        ok = [j for j in range(220, len(T) - 1) if T[j] % N.DAY != 1200]
        picks = np.random.default_rng(seed).choice(ok, count, replace=True)
        return [N.trend_sim(self.m, self.B, j, 1, self.B["O"][j], self.atr, v["k"], False, v["first"])["r"] for j in picks]


def pf(ts, years=None):
    return L.pf_of([t["r"] for t in ts if years is None or int(t["date"][:4]) in years])


def pick(vs, tr, years=None):
    """Highest median PF of a version and its neighbours; ties go to the fewest changes."""
    def score(v):
        return float(np.median([pf(tr[vid(w)], years) for w in [v] + neighbours(v, vs)]))
    return max(vs, key=lambda v: (round(score(v), 6), -sum(v[c] != BASE[c] for c in BASE))), score


def judge(v, ts, mk):
    st, yrs = L.summarize(ts)
    st = dict(st, dd_r=max(st["dd_r"], X.drop(ts, "t_exit")))
    extra = dict(pf_cost_2x=round(L.pf_of([t["r"] - t["c_r"] - t["s_r"] for t in ts]), 3),
                 pf_no_swap=round(L.pf_of([t["r"] + t["s_r"] for t in ts]), 3), worst_drop=round(st["dd_r"], 2))
    long_ok = None
    if v["sides"] == "long":
        beat, med = L.beats_pool([t["r"] for t in ts], mk.random_longs(v), 1000)
        base = dict(kind="random long entry times, same exits", runs=1000)
    else:
        beat, med = X.month_flip(ts)
        base = dict(kind="random direction, whole months flipped together", runs=1000)
        lt = sum(t["r"] if t["side"] > 0 else t["r_flip"] for t in ts)
        long_ok, extra["always_long_tot_r"] = st["tot_r"] > lt, round(lt, 2)
    checks, _, ny, n = L.judge(st, yrs, beat, long_ok, list(YEARS))
    checks["pf_189"] = st["pf"] >= 1.89
    extra["years_profitable"] = f"{ny}/{n}"
    base.update(pf_median=round(med, 3), beats_pct=round(beat, 1))
    rows = [[t["date"], t["side"], t["t"] % N.DAY, t["r"], t["why"]] for t in ts]
    return make_variation(vid(v), label(v), v, rows, checks, all(checks.values()), base, extra)


def luck_of_best(vs, tr, runs=1000, seed=3):
    """If no version were truly better than the current rules, how far above them would the best of all score by luck?
    Months are resampled; each version's PF edge is centred on its own observed edge first."""
    months = pd.period_range("2018-02", "2025-12", freq="M").astype(str)
    at = {m: i for i, m in enumerate(months)}
    W, G = np.zeros((len(vs), len(months))), np.zeros((len(vs), len(months)))
    for a, v in enumerate(vs):
        for t in tr[vid(v)]:
            (W if t["r"] > 0 else G)[a, at[t["date"][:7]]] += abs(t["r"])
    obs = np.log(W.sum(1) / G.sum(1))
    obs -= obs[0]
    rng, best, pick_edge = np.random.default_rng(seed), [], []
    for _ in range(runs):
        c = np.bincount(rng.integers(0, len(months), len(months)), minlength=len(months))
        e = np.log((W @ c) / (G @ c))
        e -= e[0]
        best.append((e - obs).max())
        pick_edge.append(e)
    base_pf = W[0].sum() / G[0].sum()
    return base_pf * np.exp(np.percentile(best, [50, 95])), np.array(pick_edge), obs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--coins", required=True)
    ap.add_argument("--exness", required=True)
    a = ap.parse_args()
    L.BTC_SWAP_MODE = "real_pct"
    btc_ref = Market(X.load_coin(a.coins, "BTC"))
    eth = Market(X.load_coin(a.coins, "ETH"), btc_ref)
    vs = versions()
    tr = {vid(v): eth.run(v) for v in vs}
    cur = vid(BASE)
    old = X.frozen(eth.m, "ETH")
    assert [(t["t"], round(t["r"], 9)) for t in old] == [(t["t"], round(t["r"], 9)) for t in tr[cur]], "current rules changed"
    rows = {vid(v): judge(v, tr[vid(v)], eth) for v in vs}
    best, score = pick(vs, tr)
    print(f"{len(vs)} versions")
    for v in sorted(vs, key=score, reverse=True):
        q = rows[vid(v)]
        s = q["stats"]
        print(f"{q['label'][:62]:<62} n={s['n']:>4} PF={s['pf']:.2f} R={s['tot_r']:>+7.1f} DD={q['extra']['worst_drop']:>5.1f} "
              f"yrs={q['extra']['years_profitable']} rnd={q['baseline']['beats_pct']:>5.1f} nb={score(v):.2f} "
              f"2x={q['extra']['pf_cost_2x']:.2f} miss={[k for k, ok in q['checks'].items() if not ok]}")
    print("\nPICK:", label(best), vid(best))

    wf, ref, picks = [], [], {}
    for y in range(2021, 2026):
        b, _ = pick(vs, tr, range(y - 3, y))
        picks[y] = label(b)
        wf += [t for t in tr[vid(b)] if t["date"][:4] == str(y)]
        ref += [t for t in tr[cur] if t["date"][:4] == str(y)]
    good = sum(sum(t["r"] for t in wf if t["date"][:4] == str(y)) > 0 for y in range(2021, 2026))
    sw, sr = (compute_stats([t["r"] for t in x]) for x in (wf, ref))
    c3 = good >= 3 and sw["pf"] >= 1.2 and sw["pf"] > sr["pf"] and sw["tot_r"] > sr["tot_r"]
    print("\nCheck 3, picked blind:", picks)
    for y in range(2021, 2026):
        print(y, *(f"{nm} {sum(t['r'] for t in x if t['date'][:4] == str(y)):+.1f}R" for nm, x in (("blind", wf), ("current", ref))))
    print("blind", sw, "\ncurrent", sr, "\nyears", good, "PASS" if c3 else "FAIL")

    ex = L.load_m1("BTC", Path(a.exness) / N.FILES["BTC"])
    k = ex.t < L.to_min(L.HOLDOUT)
    ex = L.M1("BTC", *(q[k] for q in (ex.t, ex.o, ex.h, ex.l, ex.c, ex.spr)))
    better, cross = 0, {}
    for c in ["BTC"] + [c for c in X.COINS if c != "ETH"]:
        mk = Market(ex if c == "BTC" else X.load_coin(a.coins, c), btc_ref)
        p0, p1 = mk.run(BASE), mk.run(best)
        cross[c] = dict(current_pf=round(pf(p0), 3), new_pf=round(pf(p1), 3), current_r=round(sum(t["r"] for t in p0), 1),
                        new_r=round(sum(t["r"] for t in p1), 1))
        better += pf(p1) > pf(p0)
        print(c, cross[c])
    c4 = better >= 5
    print("Check 4:", better, "of 8 better", "PASS" if c4 else "FAIL")

    luck, edges, obs = luck_of_best(vs, tr)
    b = vs.index(best)
    print(f"Luck: best of {len(vs)} would reach PF {luck[0]:.2f} (typical), {luck[1]:.2f} (1 in 20). "
          f"Pick beats current rules in {(edges[:, b] > 0).mean() * 100:.0f}% of resamples")
    q = rows[vid(best)]
    fixed = all(ok for kx, ok in q["checks"].items() if kx != "pf_189")
    res = dict(fixed_bar=fixed, pf_189=q["checks"]["pf_189"], unseen_years=bool(c3), other_markets=bool(c4))
    verdict = "pass" if all(res.values()) and best != BASE else "fail"
    doc = dict(
        test_id=TEST_ID, run_date="2026-12-23", kind="backtest", market="ETH", symbol="ETHUSDT (Binance)",
        strategy="Trend breakout H4 (ETH versions)", strategy_id="TRENDH4", version="v2", period="in_sample",
        data=dict(file="Binance public archive, spot 1m", to="2025-12-31"),
        costs=dict(note="ASSUMED: 0.10% spread, 0.02% slippage per side, BTC's real swap"), script="backtests/eth_trend_v2.py",
        pass_bar=dict(text=L.PASS_BAR_TEXT[:6] + ["Profit factor 1.89 or more (0.10 above the current rules)",
                      "The one picked version also beats the current rules on unseen years 2021-2025 and on 5+ of 8 other markets"],
                      checks=CHECKS),
        fixed_settings=dict(tries_before=293, picked=vid(best), picked_checks=res, picked_blind=picks, blind=sw, current_same_years=sr,
                            other_markets=cross, luck_best_pf=[round(float(x), 3) for x in luck]),
        grid={c: o for c, o in OPTIONS.items()}, verdict=verdict,
        summary=f"Picked: {label(best)}. PF {q['stats']['pf']:.2f}, {q['stats']['n']} trades, {q['stats']['tot_r']:+.1f}R. Checks: {res}.",
        next="ETH 2026 once, if Rudolph approves" if verdict == "pass" else "Current rules stay; tuning on ETH ends",
        variations=[rows[vid(v)] for v in vs])
    print(res, verdict.upper(), "->", write_results(doc).name)


if __name__ == "__main__":
    main()
