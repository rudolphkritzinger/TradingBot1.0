"""Hold Bitcoin in uptrends, switch to cash or the trend bot in downtrends: 18 versions, judged as whole accounts.

Plain English: once a day, ask if Bitcoin is above its average. If yes, hold some. If no, sell and either wait in cash or
let the demo bot trade. Every version is compared with always holding and with the demo bot alone.
Plan (committed before the run): results/plans/2026-12-23_BTC_HoldSwitch_v1_plan.md. 2026 is never loaded.
Usage: python backtests/coin_data.py --out /tmp/coins --coins BTC,ETH
       python backtests/btc_hold_switch_v1.py --coins /tmp/coins --exness /folder/with/BTCUSDm_csv
"""
from __future__ import annotations

import argparse
import itertools
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backtests"))
import coins_trend_v1 as X  # noqa: E402
import niche_ideas_v1 as N  # noqa: E402
import niche_lib as L  # noqa: E402

OUT = ROOT / "results" / "2026-12-23_BTC_HoldSwitch_v1.json"
START, DAY = "2018-03-22", 1440
SIGNALS, DOWNS, SIZES = ["sma100", "sma200", "cross50_200"], ["cash", "bot", "sells"], ["fixed", "calm"]
VS = list(itertools.product(SIGNALS, DOWNS, SIZES))
HOLD, RISK, HARD_STOP, RUNS = 0.20, 0.0025, 0.20, 500
SWAP = L.COSTS["BTC_REAL"]["swap_long_pct"] / 100
YEARS = range(2018, 2026)


def daily(t, c):
    return pd.Series(c, index=t // DAY).groupby(level=0).last()


class Market:
    """4-hour bars from m, plus daily labels that use only days already closed."""

    def __init__(self, m, warm):
        B = N.h4_bars(m)
        self.O, self.H, self.L, self.C, self.T = (B[k] for k in "OHLCT")
        i = B["i1"]
        slip = L.COSTS[m.name]["slip_pct"] / 100
        self.fee = m.spr[i] / m.c[i] / 2 + slip                       # share of the traded amount, per side
        pc = np.r_[self.C[0], self.C[:-1]]
        tr = np.maximum(self.H - self.L, np.maximum(abs(self.H - pc), abs(self.L - pc)))
        prev = lambda s: s.shift(1).to_numpy()  # noqa: E731
        self.atr = prev(pd.Series(tr).rolling(20).mean())
        self.sma = prev(pd.Series(self.C).rolling(200).mean())
        self.hh, self.ll = prev(pd.Series(self.H).rolling(20).max()), prev(pd.Series(self.L).rolling(20).min())
        own = daily(m.t, m.c)
        px = pd.concat([warm[warm.index < own.index[0]], own])
        px = px.reindex(range(px.index[0], px.index[-1] + 1)).ffill()
        avg = {n: px.rolling(n).mean() for n in (50, 100, 200)}
        vol = np.log(px).diff().rolling(30).std()
        calm = (vol.rolling(365, min_periods=60).median().shift(1) / vol).clip(upper=1.5)
        self.days = self.T // DAY
        at = lambda s: s.reindex(self.days - 1).to_numpy()  # noqa: E731   yesterday's close
        self.up = {"sma100": at(px > avg[100]), "sma200": at(px > avg[200]), "cross50_200": at(avg[50] > avg[200])}
        self.size = {"fixed": np.full(len(self.T), HOLD), "calm": HOLD * at(calm)}
        self.j0 = int(np.searchsorted(self.T, L.to_min(START)))
        assert not np.isnan(at(avg[200])[self.j0:]).any() and not np.isnan(self.size["calm"][self.j0:]).any()
        d = pd.to_datetime(self.days * DAY * 60_000_000_000)
        self.month, self.year = np.asarray(d.month), np.asarray(d.year)
        self.nights = np.where(self.T % DAY == 1200, np.array([1, 1, 1, 1, 3, 0, 0])[np.asarray(d.weekday)], 0)


def account(mk, up, down, size, swap=False, scale=1.0):
    """One account valued at every 4-hour close. up: hold when True. down: cash | bot | sells. Returns (values, facts)."""
    O, H, Lo, C, T, fee, atr = (x.tolist() for x in (mk.O, mk.H, mk.L, mk.C, mk.T, mk.fee, mk.atr))
    hh, ll, sma, nights, month = (x.tolist() for x in (mk.hh, mk.ll, mk.sma, mk.nights, mk.month))
    up, size = np.asarray(up, bool).tolist(), (size * scale).tolist()
    cash, u, b, side = 1.0, 0.0, 0.0, 0            # u = coins held, b = bot's coins (signed), prices settle through cash
    hstop = stop = ext = risk = usd = 0.0
    blocked, tj, vals, holds, stops, rs = False, -1, [], [], 0, []
    r_cash = 0.0

    def close_bot(j, px):
        nonlocal cash, b, side
        cash += b * px - abs(b) * px * fee[j]
        rs.append((tj, side, (cash + u * px - r_cash) / usd if u == 0 else np.nan))
        b, side = 0.0, 0

    for j in range(mk.j0, len(O)):
        o, was = O[j], up[j - 1] if j > mk.j0 else False
        if up[j] and not was:
            blocked = False
        if up[j] and side:                                             # switch: the bot's trade is closed first
            close_bot(j, o)
        done = False
        if u and (not up[j] or o <= hstop):
            cash += u * o * (1 - fee[j])
            stops += up[j]
            blocked = blocked or up[j]
            holds[-1] += [T[j], o]
            u = 0.0
        if up[j] and not blocked:
            if not u:
                u = size[j] * cash / o
                cash -= u * o * (1 + fee[j])
                hstop = o * (1 - HARD_STOP)
                holds.append([T[j], o])
            elif month[j] != month[j - 1]:
                new = size[j] * (cash + u * o) / o
                cash -= (new - u) * o + abs(new - u) * o * fee[j]
                u = new
            if Lo[j] <= hstop:
                cash += u * hstop * (1 - fee[j])
                holds[-1] += [T[j], hstop]
                u, blocked, stops = 0.0, True, stops + 1
        if side:                                                       # same order as niche_ideas_v1.trend_sim
            px = o if (stop - o) * side >= 0 else (stop if (stop - (Lo[j] if side > 0 else H[j])) * side >= 0 else None)
            if px is not None:
                close_bot(j, px)
                done = True
        elif not up[j] and down != "cash" and T[j] % DAY != 1200:
            buy, sell = H[j] > hh[j] and C[j - 1] > sma[j], Lo[j] < ll[j] and C[j - 1] < sma[j]
            if buy != sell and (sell or down == "bot"):
                side, tj = (1 if buy else -1), j
                fill = max(o, hh[j]) if buy else min(o, ll[j])
                risk = 2 * atr[j]
                stop, ext = fill - side * risk, (H[j] if buy else Lo[j])
                r_cash, usd = cash, RISK * scale * cash
                b = side * usd / risk
                cash -= b * fill + abs(b) * fill * fee[j]
                if (stop - (Lo[j] if buy else H[j])) * side >= 0:
                    close_bot(j, stop)
                    done = True
        if side and not done:
            ext = max(ext, H[j]) if side > 0 else min(ext, Lo[j])
            trail = ext - side * 4 * atr[j]
            stop = max(stop, trail) if side > 0 else min(stop, trail)
        if swap and nights[j]:
            cash -= (u + max(b, 0.0)) * C[j] * SWAP * nights[j]
        vals.append(cash + (u + b) * C[j])
    if holds and len(holds[-1]) == 2:
        holds[-1] += [T[-1], C[-1]]
    return np.array(vals), dict(holds=holds, stops=stops, bot=rs)


def measure(mk, v, years=None):
    """Growth per year, worst drop and their ratio, over all years or a slice of the curve."""
    yr = mk.year[mk.j0:]
    full = np.r_[1.0, v]
    if years is not None:
        k = np.flatnonzero(np.isin(yr, list(years)))
        full = full[k[0]:k[-1] + 2] / full[k[0]]
    yrs = (len(full) - 1) / 6 / 365.25
    g = full[-1] ** (1 / yrs) - 1 if full[-1] > 0 else -1.0
    dd = (1 - full / np.maximum.accumulate(full)).max()
    return dict(total_pct=round((full[-1] - 1) * 100, 2), growth_pct=round(g * 100, 2), drop_pct=round(dd * 100, 2), ratio=round(g / dd, 3) if dd > 0 else 0.0)


def by_year(mk, v):
    return {y: measure(mk, v, [y])["total_pct"] for y in YEARS}


def near(v):
    return [w for w in VS if sum(a != b for a, b in zip(v, w)) <= 1]


def pick(mk, cur, years=None):
    r = {v: measure(mk, cur[v], years)["ratio"] for v in VS}
    sc = {v: float(np.median([r[w] for w in near(v)])) for v in VS}
    return max(VS, key=lambda v: (sc[v], -VS.index(v))), sc


def slide(mk, sig, days):
    """The same uptrend calendar, moved by some days, wrapping around inside the test window."""
    d = mk.days[mk.j0:]
    u, first = np.unique(d, return_index=True)
    s = np.roll(np.asarray(sig[mk.j0:], bool)[first], days)
    return np.r_[np.zeros(mk.j0, bool), s[np.searchsorted(u, d)]]


def _rand(days):
    s, d, z = G["v"]
    return measure(G["mk"], account(G["mk"], slide(G["mk"], G["mk"].up[s], days), d, G["mk"].size[z])[0])["ratio"]


G = {}


def yardsticks(mk, swap, scale=1.0):
    n = len(mk.T)
    # always hold: no trend rule, so no hard stop either
    global HARD_STOP
    keep, HARD_STOP = HARD_STOP, 0.999
    hold = account(mk, np.ones(n, bool), "cash", mk.size["fixed"], swap, scale)
    HARD_STOP = keep
    return dict(hold=hold, bot=account(mk, np.zeros(n, bool), "bot", mk.size["fixed"], swap, scale))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--coins", required=True)
    ap.add_argument("--exness", required=True)
    a = ap.parse_args()

    def raw(coin):
        z = np.load(Path(a.coins) / f"{coin}.npz")
        return daily(z["t"], z["c"])
    ex = L.load_m1("BTC", Path(a.exness) / N.FILES["BTC"])
    k = ex.t < L.to_min(L.HOLDOUT)
    btc = L.M1("BTC", *(q[k] for q in (ex.t, ex.o, ex.h, ex.l, ex.c, ex.spr)))
    mk = Market(btc, raw("BTC"))
    eth = Market(X.load_coin(a.coins, "ETH"), raw("ETH"))
    assert max(mk.T[-1], eth.T[-1]) < L.to_min(L.HOLDOUT)

    # The bot inside this engine must be the demo bot: same trades and results as the frozen loop, with the recorded swap.
    L.BTC_SWAP_MODE = "real_pct"
    ref = [t for t in X.frozen(btc, "BTC") if t["t"] >= L.to_min(START)]
    _, f = account(mk, np.zeros(len(mk.T), bool), "bot", mk.size["fixed"], True)
    mine = [(int(mk.T[j]), s, r) for j, s, r in f["bot"]]
    same = len({(t["t"], t["side"]) for t in ref} & {x[:2] for x in mine})
    gap = sum(x[2] for x in mine) - sum(t["r"] for t in ref)
    print(f"engine check: {same} of {len(ref)} frozen trades matched ({len(mine)} here), total R gap {gap:+.2f}")
    assert same >= len(ref) - 1 and abs(gap) < 2

    out = dict(test_id="2026-12-23_BTC_HOLDSWITCH_v1", script="backtests/btc_hold_switch_v1.py", start=START, end="2025-12-31",
               engine_check=dict(matched=same, frozen=len(ref), gap_r=round(gap, 2)), cases={})
    cur = {}
    for case, swap in (("no_fee", False), ("with_fee", True)):
        ys = yardsticks(mk, swap)
        rows = {n: dict(measure(mk, y[0]), years=by_year(mk, y[0])) for n, y in ys.items()}
        cur[case] = {}
        for v in VS:
            val, f = account(mk, mk.up[v[0]], v[1], mk.size[v[2]], swap)
            cur[case][v] = val
            hr = [q[3] / q[1] - 1 for q in f["holds"]]
            shorts = [r for _, s, r in f["bot"] if s < 0]
            rows["|".join(v)] = dict(measure(mk, val), years=by_year(mk, val), holds=len(hr), losing_holds=sum(h < 0 for h in hr),
                                     hard_stops=f["stops"], up_share=round(float(np.mean(mk.up[v[0]][mk.j0:])), 3), bot_trades=len(f["bot"]),
                                     bot_r=round(sum(r for *_, r in f["bot"]), 1), bot_sells_r=round(sum(shorts), 1))
        best, sc = pick(mk, cur[case])
        out["cases"][case] = dict(rows=rows, score={"|".join(v): round(s, 3) for v, s in sc.items()}, pick="|".join(best))
        print(f"\n== {case} | pick {best}")
        for n, r in rows.items():
            print(f"{n:<24} total={r['total_pct']:>6.1f}% yr={r['growth_pct']:>5.2f}% drop={r['drop_pct']:>5.2f}% ratio={r['ratio']:>5.2f} holds={r.get('holds', '')}/{r.get('losing_holds', '')} "
                  f"hs={r.get('hard_stops', '')} botR={r.get('bot_r', '')}/{r.get('bot_sells_r', '')} n={r.get('bot_trades', '')} {list(r['years'].values())}")

    main_ = out["cases"]["no_fee"]
    best = tuple(main_["pick"].split("|"))
    R, p = main_["rows"], main_["rows"][main_["pick"]]
    line12 = lambda R, p: (p["drop_pct"] <= R["hold"]["drop_pct"] / 2 and p["ratio"] >= 1.5 * R["hold"]["ratio"], p["ratio"] >= 1.1 * R["bot"]["ratio"])  # noqa: E731
    c1, c2 = line12(R, p)
    twin = R["|".join((best[0], "cash", best[2]))]
    c3 = best[1] != "cash" and p["ratio"] > twin["ratio"]
    G.update(mk=mk, v=best)
    n = len(np.unique(mk.days[mk.j0:]))
    shifts = np.random.default_rng(12345).integers(30, n - 30, RUNS).tolist()
    with ProcessPoolExecutor(4) as ex_:                                # forked, so workers share G
        rnd = np.array(list(ex_.map(_rand, shifts, chunksize=25)))
    beat = float((p["ratio"] > rnd).mean() * 100)
    c4 = beat >= 95
    ho = yardsticks(mk, False)["hold"][0]
    bo = yardsticks(mk, False)["bot"][0]
    ret = lambda v: np.diff(np.r_[1.0, v]) / np.r_[1.0, v][:-1]  # noqa: E731
    yr, blind, picks = mk.year[mk.j0:], [], {}
    for y in range(2021, 2026):
        b, _ = pick(mk, cur["no_fee"], range(y - 3, y))
        picks[y] = "|".join(b)
        blind.append(ret(cur["no_fee"][b])[yr == y])
    w = np.concatenate(blind)
    k = yr < 2021
    joined = np.r_[np.ones(k.sum()), np.cumprod(1 + w)]
    wf, wh, wb = (measure(mk, q, range(2021, 2026)) for q in (joined, ho, bo))
    wy = {y: measure(mk, joined, [y])["total_pct"] for y in picks}
    c5 = sum(q > 0 for q in wy.values()) >= 3 and wf["ratio"] > wh["ratio"]
    ev, ef = account(eth, eth.up[best[0]], best[1], eth.size[best[2]])
    ey = yardsticks(eth, False)
    e = {nm: dict(measure(eth, q), years=by_year(eth, q)) for nm, q in (("pick", ev), ("hold", ey["hold"][0]), ("bot", ey["bot"][0]))}
    c6 = e["pick"]["ratio"] > max(e["hold"]["ratio"], 0)
    checks = dict(better_than_holding=c1, better_than_bot=c2, downtrend_bot_earns_place=c3, not_luck=c4, unseen_years=c5, eth=c6)
    checks = {a_: bool(b_) for a_, b_ in checks.items()}
    F = out["cases"]["with_fee"]["rows"]
    fee12 = [bool(q) for q in line12(F, F[main_["pick"]])]
    print("\nPICK", best, p, "\ncash twin", twin["ratio"], "| random: median", round(float(np.median(rnd)), 2), "beats", beat)
    print("unseen", picks, wy, "\n ", wf, "hold", wh, "bot", wb, "\nETH", e, "\nCHECKS", checks, "| lines 1, 2 with fee:", fee12)

    big = {}
    for nm, val in [("hold", yardsticks(mk, False, 5)["hold"][0]), ("bot", yardsticks(mk, False, 5)["bot"][0]),
                    ("pick", account(mk, mk.up[best[0]], best[1], mk.size[best[2]], False, 5)[0]),
                    ("cash_twin", account(mk, mk.up[best[0]], "cash", mk.size[best[2]], False, 5)[0])]:
        big[nm] = dict(measure(mk, val), hundred_becomes=round(100 * val[-1]))
    print("x5:", big)
    d = pd.Series(cur["no_fee"][best], index=mk.days[mk.j0:]).groupby(level=0).last().pct_change()
    cap = int((d <= -0.01).sum())
    print("days losing 1% or more:", cap)
    out.update(picked=main_["pick"], checks=checks, fee_lines_1_2=fee12, random=dict(runs=RUNS, median=round(float(np.median(rnd)), 3), beats_pct=round(beat, 1)),
               unseen=dict(picks=picks, years=wy, joined=wf, hold=wh, bot=wb), eth=e, five_times=big, days_down_1pct=cap,
               verdict="pass" if all(checks.values()) else "fail")
    OUT.write_text(json.dumps(out, indent=1))
    print(out["verdict"].upper(), "->", OUT.name)


if __name__ == "__main__":
    main()
