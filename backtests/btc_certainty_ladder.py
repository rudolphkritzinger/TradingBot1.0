"""2.5% as the normal bet, 5% only in calm markets: is it safe, and does it pay? Second part of the certainty dial tests.

Plan (its "Addition", committed before this run): results/plans/2026-12-25_BTC_Certainty_Dial_plan.md

Plain English: same trades, same random three-year accounts as btc_certainty_dial.py. Calm = the 14-day price range is low against
the last year. Every ladder is also run with the calm label moved to random trades, to see what happens if calm means nothing.
2026 prices are never used.

Run:    python backtests/btc_certainty_dial.py ...      (first)
        python backtests/btc_certainty_ladder.py --data /folder/with/BTCUSDm_M1_csv --coins /tmp/coins
Writes: results/2026-12-25_BTC_Certainty_Ladder.json; prints the same.
"""
from __future__ import annotations

import argparse
import json

import numpy as np

import btc_certainty_dial as C
import btc_risk_limits_sweep as W
import btc_risk_profiles as P

OUT = P.ROOT / "results/2026-12-25_BTC_Certainty_Ladder.json"
TRIES, SMALL = 200, 2000
LIMITS = {"3x": 3.0, "5x": 5.0, "off": 1e6}
CALM = {"calmest third": 1 / 3, "calmest sixth": 1 / 6, "calmest tenth": 1 / 10}
WILD = (2.5, 1.25, 0.5, 0.0)
CALM_SIGNALS = C.WEATHER[:5] + ["volume", "last_bar_size", "coins_together"]
r2 = C.r2


def quick(acc, edge, mult, limit, risk=1.0):
    """2,000 runs instead of 10,000, for the 200 shifted dials. Returns growth, halved share, bad-luck drop."""
    o = C.account_many(SMALL, P.SEED, P.BLOCK, acc.pt, acc.edges[edge], acc.start, acc.mod, acc.gap, acc.size_x, mult,
                       int(P.YEARS * P.YEAR), risk / 100, limit, 2.0, 1.0, 1.0)
    return (np.median(o[:, 0]) ** (1 / P.YEARS) - 1) * 100, (o[:, 1] >= .5).mean() * 100, np.percentile(o[:, 1], 95) * 100


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--coins", required=True)
    a = ap.parse_args()
    first = json.loads(C.OUT.read_text())
    btc, tr, mk = C.load(a)
    t = tr["BTC"]
    r = t.r.to_numpy()
    q = {c: C.trade_ranks(tr[c], mk[c]) for c in tr}
    pt, pr, _, start, info = P.build_paths(btc)
    pt, pr, start = C.compress(pt, pr, start)
    acc = C.Account(pt, pr, start, info)
    z = q["BTC"]["wildness"].to_numpy()
    k = np.maximum((np.random.default_rng(C.SEED).uniform(.02, .98, TRIES) * 427).astype(int), 5)
    doc = dict(flat={})
    for nm, lim in LIMITS.items():
        doc["flat"][nm] = {x: acc.safe(x, None, lim) for x in (2.5, 5.0)}

    # ---- K
    rows = []
    for calm, cut in CALM.items():
        for wild in WILD:
            risk = np.where(np.isnan(z), 2.5, np.where(z <= cut, 5.0, np.where(z > 2 / 3, wild, 2.5)))
            sh = C.shifted(risk, k)
            for nm, lim in LIMITS.items():
                g = acc.safe(1.0, risk, lim)
                mine = quick(acc, "weak", risk, lim)
                s = np.array([quick(acc, "weak", w, lim) for w in sh])
                flat = doc["flat"][nm][2.5]["weak"]["growth"]
                calm5 = risk == 5
                x = dict(calm=calm, wild_risk=wild, limit=nm, avg_risk=r2(risk.mean(), 2), n_5pct=int(calm5.sum()),
                         refused_5pct=int((calm5 & (risk / 100 * acc.size_x > lim)).sum()), biggest_trade_x=r2((risk / 100 * acc.size_x)[risk / 100 * acc.size_x <= lim].max(), 1),
                         **g, gain_on_flat=r2(g["weak"]["growth"] - flat, 1),
                         worthless=dict(growth=r2(np.median(s[:, 0]), 1), half_pct=r2(np.median(s[:, 1]), 1), drop_p95=r2(np.median(s[:, 2]), 1)),
                         beats_shifted=r2((mine[0] > s[:, 0]).mean() * 100, 1))
                x["checks"] = {"1 safe": g["safe"], "2 beats flat 2.5%": x["gain_on_flat"] >= 1, "3 safe if worthless": x["worthless"]["half_pct"] <= W.MAX_HALF,
                               "4 beats luck": x["beats_shifted"] >= 95}
                x["worth_it"] = all(x["checks"].values())
                rows.append(x)
    doc["ladders"] = rows

    # ---- L: one calm score from the weather signals that passed the exam on the coins
    good = [s for s in CALM_SIGNALS if first["signals"][s]["checks"]["D"]]
    side = lambda s: q["BTC"][s] if first["signals"][s]["certain_when"] == "high" else 1 - q["BTC"][s]  # noqa: E731
    sc = np.nanmean([side(s).to_numpy() for s in good], axis=0)
    w = C.dial(np.asarray(C.pd.Series(sc).rolling(100, min_periods=20).rank(pct=True)))
    k5 = np.maximum((np.random.default_rng(C.SEED).uniform(.02, .98, C.SHIFTS) * 427).astype(int), 5)
    h1 = (t.t < C.HALF).to_numpy()
    fl = lambda m: C.score(np.ones(m.sum()), r[m])  # noqa: E731
    ref = first["flat_2pct"]["weak"]
    f = acc.same_drop(ref["drop_p95"], mult=w / w.mean())
    doc["calm_score"] = dict(signals=good, gain_pct=r2((C.score(w, r) / C.score(np.ones(427), r) - 1) * 100, 1),
                             beats_shifted=r2((C.score(w, r) > C.score(C.shifted(w, k5), r)).mean() * 100, 1),
                             h1_better=bool(C.score(w[h1], r[h1]) > fl(h1)), h2_better=bool(C.score(w[~h1], r[~h1]) > fl(~h1)),
                             avg_r=dict(calm=r2(r[w == 1.5].mean()), middle=r2(r[w == 1].mean()), wild=r2(r[w == .5].mean())), account=f)

    # ---- M: dose and response
    rc = np.concatenate([tr[c].r.to_numpy() for c in C.COINS])
    zc = np.concatenate([q[c]["wildness"].to_numpy() for c in C.COINS])
    yc = np.concatenate([(tr[c].t >= C.HALF).to_numpy() for c in C.COINS])
    doc["by_tenth"] = [dict(tenth=i + 1, btc_n=int((m := (z > i / 10) & (z <= (i + 1) / 10)).sum()), btc_avg_r=r2(r[m].mean(), 2),
                            coins_n=int((mc := (zc > i / 10) & (zc <= (i + 1) / 10)).sum()), coins_avg_r=r2(rc[mc].mean(), 2),
                            coins_avg_r_2018_21=r2(rc[mc & ~yc].mean(), 2), coins_avg_r_2022_25=r2(rc[mc & yc].mean(), 2)) for i in range(10)]
    doc["calm_against_wild"] = {nm: dict(calm=dict(n=int(c.sum()), avg_r=r2(x[c].mean(), 2), win_pct=r2((x[c] > 0).mean() * 100, 1)),
                                         wild=dict(n=int(v.sum()), avg_r=r2(x[v].mean(), 2), win_pct=r2((x[v] > 0).mean() * 100, 1)))
                                for nm, x, y in (("btc", r, z), ("coins", rc, zc)) for c, v in [(y <= 1 / 3, y > 2 / 3)]}

    # ---- N: how often does a shifted calm dial pass test F?
    base = C.dial(1 - z)
    flat2 = quick(acc, "weak", np.ones(427), 1e6, 2.0)

    def same(w_):
        lo, hi = .5, 8.0
        for _ in range(9):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if quick(acc, "weak", w_, 1e6, mid)[2] < flat2[2] else (lo, mid)
        return quick(acc, "weak", w_, 1e6, lo)[0]
    luck = np.array([same(x / x.mean()) for x in C.shifted(base, k)])
    doc["test_f_luck"] = dict(flat=r2(flat2[0], 1), calm=r2(same(base / base.mean()), 1), shifted_median=r2(np.median(luck), 1),
                              shifted_pass_pct=r2((luck >= flat2[0] + 1).mean() * 100, 1),
                              calm_beats_pct=r2((same(base / base.mean()) > luck).mean() * 100, 1))
    # ---- O: between 2.5% and 5%
    fit = lambda w_, lim: np.minimum(w_, lim / acc.size_x * 100)  # noqa: E731
    modes = {"3x refuse": (3.0, False), "3x shrink": (3.0, True), "5x shrink": (5.0, True)}
    lab = {"calmest third": (z <= 1 / 3, z > 2 / 3), "calmest tenth": (z <= .1, z > 2 / 3), "calm score": (w == 1.5, w == .5)}
    doc["middle_flat"], doc["middle"] = {}, []
    for nm, (lim, shrink) in modes.items():
        flat = fit(np.full(427, 2.5), lim) if shrink else np.full(427, 2.5)
        doc["middle_flat"][nm] = acc.safe(1.0, flat, lim + 1e-6)
        for calm, (c, v) in lab.items():
            for top in (2.5, 3.0, 3.5, 4.0, 5.0):
                for wild in WILD:
                    if top == 2.5 and (wild == 2.5 or calm == "calmest tenth"):
                        continue
                    want = np.where(c, top, np.where(v, wild, 2.5))
                    risk = fit(want, lim) if shrink else want
                    g = acc.safe(1.0, risk, lim + 1e-6)
                    x = dict(certain=calm, certain_risk=top, wild_risk=wild, limit=nm, avg_risk=r2(risk.mean(), 2), avg_certain_risk=r2(risk[c].mean(), 2),
                             n_certain=int(c.sum()), **g, gain_on_flat=r2(g["weak"]["growth"] - doc["middle_flat"][nm]["weak"]["growth"], 1))
                    x["checks"] = {"1 safe": g["safe"], "2 beats flat 2.5%": x["gain_on_flat"] >= 1}
                    if all(x["checks"].values()):
                        sh = C.shifted(want, k)
                        s = np.array([quick(acc, "weak", fit(q_, lim) if shrink else q_, lim + 1e-6) for q_ in sh])
                        x["worthless"] = dict(growth=r2(np.median(s[:, 0]), 1), half_pct=r2(np.median(s[:, 1]), 1), drop_p95=r2(np.median(s[:, 2]), 1))
                        x["beats_shifted"] = r2((quick(acc, "weak", risk, lim + 1e-6)[0] > s[:, 0]).mean() * 100, 1)
                        x["checks"].update({"3 safe if worthless": x["worthless"]["half_pct"] <= W.MAX_HALF, "4 beats luck": x["beats_shifted"] >= 95})
                    x["worth_it"] = len(x["checks"]) == 4 and all(x["checks"].values())
                    doc["middle"].append(x)

    # ---- P: the win rate a flat 5% needs
    rng = np.random.default_rng(C.SEED)
    u = rng.random((10_000, 158))
    doc["win_rate_needed"] = {}
    for avg in (P.EDGE_WEAK, float(r.mean())):
        found = None
        for wr in np.arange(.30, .96, .01):
            win = (avg + (1 - wr) * 1.02) / wr
            eq = np.cumprod(1 + .05 * np.where(u < wr, win, -1.02), axis=1)
            dd = 1 - eq / np.maximum.accumulate(np.c_[np.ones(len(eq)), eq], axis=1)[:, 1:]
            half = (dd.max(axis=1) >= .5).mean() * 100
            if half <= W.MAX_HALF:
                found = dict(win_rate_pct=round(wr * 100), avg_win_r=r2(win, 2), half_pct=r2(half, 1))
                break
        doc["win_rate_needed"][f"{avg:+.2f}R"] = found
    doc["win_rate_now_pct"] = r2((r > 0).mean() * 100, 1)
    OUT.write_text(json.dumps(doc, indent=1, default=lambda x: x.item()) + "\n")
    for nm, v in doc["flat"].items():
        for x, g in v.items():
            print("flat", x, nm, "safe" if g["safe"] else g["why"], g["weak"], "late", g["weak_late"]["growth"], "bt", g["backtest"]["growth"], g["backtest"]["drop_p95"])
    for x in rows:
        w_ = x["weak"]
        print(f"{x['calm']:<14} wild {x['wild_risk']:<5}{x['limit']:<4} avg {x['avg_risk']:<5} n5 {x['n_5pct']}(-{x['refused_5pct']}) big {x['biggest_trade_x']}x grow {w_['growth']:>5} "
              f"({x['gain_on_flat']:+}) half {w_['half_pct']:>5} drop {w_['drop_p95']} late {x['weak_late']['growth']} bt {x['backtest']['growth']}/{x['backtest']['drop_p95']} | "
              f"worthless {x['worthless']} luck {x['beats_shifted']} | {[c[0] for c, v in x['checks'].items() if v]} {'WORTH IT' if x['worth_it'] else ''}")
    print("== flat 2.5% by limit", {n: (g["weak"], g["backtest"]["growth"]) for n, g in doc["middle_flat"].items()})
    for x in sorted(doc["middle"], key=lambda x: (-x["worth_it"], -x["safe"], -x["weak"]["growth"]))[:60]:
        w_ = x["weak"]
        print(f"{x['certain']:<14} {x['certain_risk']}/2.5/{x['wild_risk']:<5}{x['limit']:<10} real {x['avg_certain_risk']} avg {x['avg_risk']} grow {w_['growth']} ({x['gain_on_flat']:+}) half {w_['half_pct']} "
              f"drop {w_['drop_p95']} bt {x['backtest']['growth']}/{x['backtest']['drop_p95']} {x.get('worthless')} {x.get('beats_shifted')} {'safe' if x['safe'] else x['why']} {'WORTH IT' if x['worth_it'] else ''}")
    print(len(doc["middle"]), "middle ladders, safe:", sum(x["safe"] for x in doc["middle"]), "worth it:", sum(x["worth_it"] for x in doc["middle"]))
    print("5% safe:", [x for x in doc["middle"] if x["certain_risk"] == 5 and x["safe"]][:3])
    for s in ("win_rate_needed", "win_rate_now_pct", "calm_score", "by_tenth", "calm_against_wild", "test_f_luck"):
        print("==", s, json.dumps(doc[s], default=float))


if __name__ == "__main__":
    main()
