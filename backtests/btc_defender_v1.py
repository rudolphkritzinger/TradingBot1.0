"""A "defender" for the Bitcoin trend bot: 24 versions that bet on failed or overstretched moves, then the best one next to the bot.

Plain English: when Bitcoin breaks out and falls back, or stretches far from its average, trade back towards the middle. Picks one
version, checks it on years and a coin that played no part in the choice, then adds it to the trend bot at half risk each.
Plan (committed before the run): results/plans/2026-12-23_BTC_Defender_v1_plan.md. 2026 is never used.
Usage: python backtests/coin_data.py --out /tmp/coins --coins ETH
       python backtests/btc_defender_v1.py --coins /tmp/coins --exness /folder/with/BTCUSDm_csv
"""
from __future__ import annotations

import argparse
import itertools
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "backtests"), str(ROOT / "research")]
import btc_condition_map as M  # noqa: E402
import coins_trend_v1 as X  # noqa: E402
import eth_trend_v2 as E  # noqa: E402
import niche_ideas_v1 as N  # noqa: E402
import niche_lib as L  # noqa: E402
from results_format import compute_stats, make_variation, write_results  # noqa: E402

TEST_ID = "2026-12-23_BTC_DEFENDER_v1"
YEARS = range(2018, 2026)
FILTERS = ["always", "sideways", "wild"]
VS = [("failed", *c) for c in itertools.product([1, 3], ["middle", "far"], FILTERS)] + \
     [("stretched", *c) for c in itertools.product([2.0, 2.5], [2, 3], FILTERS)]
CHECKS = dict(L.CHECK_LABELS, defends="Earns +8.9R or more in the trend bot's losing months")
HOLD, BACK = 30, 20             # bars


def vid(v):
    return "_".join(str(x) for x in v)


def label(v):
    where = {"always": "always on", "sideways": "only sideways", "wild": "only wild"}[v[3]]
    if v[0] == "failed":
        return f"Failed breakout within {v[1]} bar{'s' if v[1] > 1 else ''}, target {'average' if v[2] == 'middle' else 'other side'}, {where}"
    return f"Stretched {v[1]} deviations, stop {v[2]} ATR, {where}"


class Market:
    """4-hour bars with everything known once bar j has closed."""

    def __init__(self, m):
        self.m, self.B = m, N.h4_bars(m)
        H, Lo, C = (pd.Series(self.B[k]) for k in "HLC")
        pc = C.shift(1).fillna(C[0])
        tr = np.maximum(H - Lo, np.maximum((H - pc).abs(), (Lo - pc).abs()))
        self.atr = tr.rolling(BACK).mean().to_numpy()
        self.mid, self.sd = C.rolling(BACK).mean().to_numpy(), C.rolling(BACK).std(ddof=0).to_numpy()
        self.hi, self.lo = H.rolling(BACK).max().to_numpy(), Lo.rolling(BACK).min().to_numpy()
        self.level = {-1: np.r_[np.nan, self.hi[:-1]], 1: np.r_[np.nan, self.lo[:-1]]}    # range before the bar
        lab, _ = M.labels(m)
        lab = lab.reindex(pd.to_datetime(self.B["T"] // N.DAY * N.DAY * 60_000_000_000))
        self.ok = dict(always=np.ones(len(C), bool), sideways=(lab.trending == False).to_numpy(), wild=(lab.wild == True).to_numpy())  # noqa: E712

    def failed(self, j, side, window):
        """Extreme price since the break, if a break of the last `window` bars first closes back inside on bar j."""
        B, lev = self.B, self.level[side]
        out = B["H"] if side < 0 else B["L"]
        for b in range(max(j - window + 1, 0), j + 1):
            inside = (B["C"][b:j + 1] - lev[b]) * side > 0
            if (out[b] - lev[b]) * side < 0 and inside[-1] and not inside[:-1].any():
                return out[b:j + 1].max() if side < 0 else out[b:j + 1].min()
        return None

    def order(self, j, v):
        """(side, stop, target) to place at the open of bar j + 1, or None."""
        entry = self.B["O"][j + 1]
        if v[0] == "failed":
            hits = [(s, x) for s in (-1, 1) if (x := self.failed(j, s, v[1])) is not None]
            if len(hits) != 1:
                return None
            side, ext = hits[0]
            stop = ext - side * 0.5 * self.atr[j]
            target = self.mid[j] if v[2] == "middle" else (self.lo[j] if side < 0 else self.hi[j])
        else:
            z = self.B["C"][j] - self.mid[j]
            if abs(z) <= v[1] * self.sd[j]:
                return None
            side = -1 if z > 0 else 1
            stop, target = entry - side * v[2] * self.atr[j], self.mid[j]
        risk = (entry - stop) * side
        return (side, stop, target) if risk > 0 and (target - entry) * side >= 0.5 * risk else None


def run(mk, v):
    B, m, out, j = mk.B, mk.m, [], 220
    T = B["T"]
    while j + 1 < len(T):
        o = mk.order(j, v) if T[j + 1] % N.DAY != 1200 and mk.ok[v[3]][j + 1] else None
        if o is None:
            j += 1
            continue
        side, stop, target = o
        i0, entry = B["i1"][j + 1], B["O"][j + 1]
        end = B["i1"][j + 1 + HOLD] if j + 1 + HOLD < len(T) else len(m.t) - 1
        res = L.m1_trade(m, i0, side, entry, stop, end, target)
        flip = L.m1_trade(m, i0, -side, entry, 2 * entry - stop, end, 2 * entry - target)
        out.append(dict(t=int(T[j + 1]), t_exit=int(m.t[res["i1"]]), date=N.dstr(T[j + 1]), side=side, r=res["r"], c_r=res["c_r"],
                        s_r=res["s_r"], why=res["why"], r_flip=flip["r"], r_long=(res if side > 0 else flip)["r"]))
        j = max(j + 1, int(np.searchsorted(T, m.t[res["i1"]], side="right")) - 1)     # the bar in which the trade closed
    return out


def worst(ts):
    return max(X.drop(ts, "t"), X.drop(ts, "t_exit")) if ts else 0.0


def by_year(ts):
    return {y: round(float(sum(t["r"] for t in ts if t["date"][:4] == str(y))), 1) for y in YEARS}


def score(v, tr, years=None):
    near = [w for w in VS if w[0] == v[0] and sum(a != b for a, b in zip(v, w)) == 1]
    return round(float(np.median([E.pf(tr[w], years) for w in [v] + near])), 6)


def pick(tr, among, years=None):
    return max(among, key=lambda v: (score(v, tr, years), -VS.index(v)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--coins", required=True)
    ap.add_argument("--exness", required=True)
    a = ap.parse_args()
    L.BTC_SWAP_MODE = "real_pct"
    ex = L.load_m1("BTC", Path(a.exness) / N.FILES["BTC"])
    k = ex.t < L.to_min(L.HOLDOUT)
    btc = Market(L.M1("BTC", *(q[k] for q in (ex.t, ex.o, ex.h, ex.l, ex.c, ex.spr))))
    eth = Market(X.load_coin(a.coins, "ETH"))
    assert eth.m.t[-1] < L.to_min(L.HOLDOUT)
    bot = X.frozen(btc.m, "BTC")
    assert len(bot) == 427
    mon = pd.Series([t["r"] for t in bot]).groupby([t["date"][:7] for t in bot]).sum()
    bad = set(mon.index[mon < 0])
    print("trend bot:", compute_stats([t["r"] for t in bot]), "losing months", len(bad), round(mon[mon < 0].sum(), 1))

    tr, rows = {v: run(btc, v) for v in VS}, {}
    for v in VS:
        ts = tr[v]
        st, yrs = L.summarize(ts)
        st = dict(st, dd_r=worst(ts))
        beat, med = X.month_flip(ts)
        checks, _, ny, n = L.judge(st, yrs, beat, st["tot_r"] > sum(t["r_long"] for t in ts), list(YEARS))
        fixed = all(checks.values())
        help_r = float(sum(t["r"] for t in ts if t["date"][:7] in bad))
        checks["defends"] = help_r >= 8.9
        extra = dict(worst_drop=round(st["dd_r"], 2), years_profitable=f"{ny}/{n}", in_bot_losing_months=round(help_r, 1),
                     pf_no_cost=round(float(L.pf_of([t["r"] + t["c_r"] + t["s_r"] for t in ts])), 3),
                     pf_cost_2x=round(float(L.pf_of([t["r"] - t["c_r"] - t["s_r"] for t in ts])), 3), clears_fixed_bar=fixed)
        rows[v] = make_variation(vid(v), label(v), dict(zip(("idea", "a", "b", "filter"), v)),
                                 [[t["date"], t["side"], t["t"] % N.DAY, t["r"], t["why"]] for t in ts], checks, all(checks.values()),
                                 dict(kind="random direction, whole months flipped together", runs=X.RUNS, pf_median=round(med, 3), beats_pct=round(beat, 1)), extra)
        print(f"{label(v):<62} n={st['n']:>4} win={st['win']:>4.1f} PF={st['pf']:.2f} R={st['tot_r']:>+6.1f} DD={st['dd_r']:>5.1f} rnd={beat:>5.1f} free={extra['pf_no_cost']:.2f} "
              f"2x={extra['pf_cost_2x']:.2f} bad={help_r:>+5.1f} nb={score(v, tr):.2f} {list(by_year(ts).values())} miss={[c for c, o in checks.items() if not o]}")
    clear = [v for v in VS if rows[v]["extra"]["clears_fixed_bar"]]
    best = pick(tr, clear or VS)
    print("\nPICK:", label(best), "| clear the fixed bar:", [label(v) for v in clear])

    wf, picks = [], {}
    for y in range(2021, 2026):
        b = pick(tr, VS, range(y - 3, y))
        picks[y] = label(b)
        wf += [t for t in tr[b] if t["date"][:4] == str(y)]
    sw = compute_stats([t["r"] for t in wf])
    good = sum(by_year(wf)[y] > 0 for y in picks)
    c3 = good >= 3 and sw["pf"] >= 1.2
    print("Check 3:", picks, by_year(wf), sw, "PASS" if c3 else "FAIL")
    te = run(eth, best)
    se = dict(compute_stats([t["r"] for t in te]), dd_r=round(worst(te), 2))
    c4 = se["pf"] >= 1.2
    print("Check 4, ETH:", se, by_year(te), "PASS" if c4 else "FAIL")

    half = lambda ts: [dict(t, r=t["r"] / 2) for t in ts]  # noqa: E731
    duo = sorted(half(bot) + half(tr[best]), key=lambda t: t["t"])
    side = {}
    for nm, ts in (("bot alone", bot), ("side by side", duo)):
        s = compute_stats([t["r"] for t in ts])
        side[nm] = dict(n=s["n"], pf=s["pf"], tot_r=s["tot_r"], worst_drop=round(worst(ts), 2), ratio=round(s["tot_r"] / worst(ts), 2), years=by_year(ts))
        print("Step 3:", nm, side[nm])
    al, du = side["bot alone"], side["side by side"]
    s3 = dict(ratio_10pct_better=du["ratio"] >= 1.1 * al["ratio"], smaller_drop=du["worst_drop"] < al["worst_drop"],
              years_ok=du["years"][2022] > 0 and all(du["years"][y] > 0 or al["years"][y] <= 0 for y in YEARS))
    m2 = pd.Series([t["r"] for t in tr[best]]).groupby([t["date"][:7] for t in tr[best]]).sum()
    months = [str(p) for p in pd.period_range("2018-03", "2025-12", freq="M")]
    corr = round(float(mon.reindex(months, fill_value=0).corr(m2.reindex(months, fill_value=0))), 2)
    print("Step 3 checks:", s3, "monthly correlation", corr)

    res = dict(fixed_bar=best in clear, defends=rows[best]["checks"]["defends"], unseen_years=bool(c3), eth=bool(c4))
    verdict = "pass" if all(res.values()) else "fail"
    q = rows[best]["stats"]
    doc = dict(
        test_id=TEST_ID, run_date="2026-12-23", kind="backtest", market="BTC", symbol="BTCUSDm", strategy="Defender: fade failed moves H4",
        strategy_id="DEFENDER", version="v1", period="in_sample", data=dict(file=N.FILES["BTC"], to="2025-12-31"),
        costs=dict(note="Exness recorded spread (0.10% before 2021), 0.01% slippage per side, real swap: buys 0.0230% per night, sells 0"),
        script="backtests/btc_defender_v1.py",
        pass_bar=dict(text=L.PASS_BAR_TEXT[:6] + ["Earns at least +8.9R in the trend bot's 41 losing months",
                      "The one picked version also holds up on unseen years 2021-2025 and, unchanged, on ETH (PF 1.2 each)"], checks=CHECKS),
        fixed_settings=dict(tries_before=388, picked=vid(best), picked_checks=res, picked_blind=picks, blind=sw, eth=se, side_by_side=side,
                            side_by_side_checks={a: bool(b) for a, b in s3.items()}, monthly_correlation=corr),
        grid=dict(failed=dict(within_bars=[1, 3], target=["middle", "far"]), stretched=dict(deviations=[2, 2.5], stop_atr=[2, 3]), filter=FILTERS),
        verdict=verdict, summary=f"Picked: {label(best)}. PF {q['pf']:.2f}, {q['n']} trades, {q['tot_r']:+.1f}R. Checks: {res}.",
        next="Own demo, if Rudolph approves" if verdict == "pass" else "No second round on these prices", variations=[rows[v] for v in VS])
    print(res, verdict.upper(), "->", write_results(doc).name)


if __name__ == "__main__":
    main()
