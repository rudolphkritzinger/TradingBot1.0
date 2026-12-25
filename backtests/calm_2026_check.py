"""The one 2026 check of the calm-market finding, on 15 other coins. Refuses to run twice.

Plain English: the bot's frozen rules trade 15 coins in 2026. Were the trades opened in calm markets better than those opened in wild
ones? The calm label is exactly the one from btc_certainty_dial.py; nothing is tuned.
Plan (committed before any 2026 download): results/plans/2026-12-25_Calm_2026_check_plan.md

Usage:
  python backtests/calm_2026_check.py --coins /tmp/coins --rehearse                       (same check on each past year; no 2026)
  python backtests/calm_2026_check.py --coins /tmp/coins --new /tmp/coins2026 --download
  python backtests/calm_2026_check.py --coins /tmp/coins --new /tmp/coins2026             (the check, once)
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

import btc_certainty_dial as C
import coin_data as D
import coins_trend_v1 as X
import niche_lib as L

ROOT = Path(__file__).resolve().parents[1]
LOG, OUT = ROOT / "results/holdout_log.json", ROOT / "results/2026-12-25_Calm_2026_check.json"
TEST_ID = "2026-12-25_CALM_2026"
COINS = [c for c in C.COINS if c != "EOS"]
SHIFTS, SEED = 5000, 7
NEED_LUCK, NEED_SHARE = 90, 10 / 15


def download(out):
    out.mkdir(parents=True, exist_ok=True)
    with cf.ThreadPoolExecutor(16) as pool:
        for c in COINS:
            x = D.get(f"{D.BASE}?prefix=data/spot/monthly/klines/{c}USDT/1m/").decode()
            ms = [m for m in sorted(re.findall(r"1m-(\d{4}-\d\d)\.zip</Key>", x)) if m > D.LAST]
            parts = list(pool.map(lambda ym: D.month(c, ym), ms))
            t, px = np.concatenate([p[0] for p in parts]), np.concatenate([p[1] for p in parts])
            np.savez(out / f"{c}.npz", t=t, o=px[:, 0], h=px[:, 1], l=px[:, 2], c=px[:, 3])
            print(c, ms[0], "to", ms[-1], len(t), "bars", flush=True)


def one(folder, new, c):
    """Trades of one coin with the calm rank (0 calm, 1 wild) known at the bar's open. No overnight fee."""
    L.BTC_SWAP_MODE = "real_pct"
    m = X.load_coin(folder, c)
    if new:
        z = np.load(Path(new) / f"{c}.npz")
        o, h, lo, cl = (np.r_[getattr(m, k), z[k]] for k in "ohlc")
        m = L.M1("COIN", np.r_[m.t, z["t"]], o, h, lo, cl, cl * L.COSTS["COIN"]["spread_pct"] / 100)
        assert (np.diff(m.t) > 0).all()
        L.HOLDOUT = "2027-01-01"                               # let the frozen rules run on; load_coin above has already cut at 2025
    t = pd.DataFrame(X.frozen(m, c))
    t["r"] = t.r + t.s_r
    df = C.bars(m)
    pc = df.c.shift(1)
    tr = pd.concat([df.h - df.l, (df.h - pc).abs(), (df.l - pc).abs()], axis=1).max(axis=1)
    wild = (tr / df.c * 100).rolling(14 * C.D).mean().shift(1)
    t["q"] = C.rank_past(wild, 365 * C.D, 60 * C.D).reindex(t.t).to_numpy()
    t["year"] = t.date.str[:4].astype(int)
    return t


def judge(tr, year):
    """The check for one year. Each coin's R is divided by its spread over all earlier years, so no coin dominates."""
    rng = np.random.default_rng(SEED)
    frac = rng.uniform(.02, .98, SHIFTS)
    coins, zs, calm, wild, sc, sw = {}, [], [], [], [], []
    for c, t in tr.items():
        n = t[(t.year == year) & t.q.notna()]
        if len(n) < 5:
            continue
        r, a, b = n.r.to_numpy(), (n.q <= 1 / 3).to_numpy(), (n.q > 2 / 3).to_numpy()
        k = np.maximum((frac * len(r)).astype(int), 1)
        zs.append(r / t[t.year < year].r.std())
        calm.append(a), wild.append(b), sc.append(C.shifted(a, k)), sw.append(C.shifted(b, k))
        coins[c] = dict(trades=len(r), calm_n=int(a.sum()), wild_n=int(b.sum()), calm_avg_r=C.r2(r[a].mean(), 2) if a.any() else None,
                        wild_avg_r=C.r2(r[b].mean(), 2) if b.any() else None, better=bool(a.any() and b.any() and r[a].mean() > r[b].mean()),
                        calm_total_r=C.r2(r[a].sum(), 1), wild_total_r=C.r2(r[b].sum(), 1), all_total_r=C.r2(r.sum(), 1))
    z, a, b, sa, sb = np.concatenate(zs), np.concatenate(calm), np.concatenate(wild), np.concatenate(sc, axis=1), np.concatenate(sw, axis=1)
    gap = z[a].mean() - z[b].mean()
    luck = (sa * z).sum(axis=1) / sa.sum(axis=1) - (sb * z).sum(axis=1) / sb.sum(axis=1)
    raw = pd.concat([t[(t.year == year) & t.q.notna()] for c, t in tr.items() if c in coins])
    g = {n: raw.r[f] for n, f in (("calm", raw.q <= 1 / 3), ("middle", (raw.q > 1 / 3) & (raw.q <= 2 / 3)), ("wild", raw.q > 2 / 3))}
    better = sum(x["better"] for x in coins.values())
    checks = dict(calm_beats_wild=bool(gap > 0), beats_luck=bool((gap > luck).mean() * 100 >= NEED_LUCK), coins=better >= NEED_SHARE * len(coins))
    return dict(year=year, trades=len(raw), coins=len(coins), coins_better=better, beats_luck_pct=C.r2((gap > luck).mean() * 100, 1),
                groups={n: dict(n=len(x), avg_r=C.r2(x.mean(), 2), total_r=C.r2(x.sum(), 1), win_pct=C.r2((x > 0).mean() * 100, 1),
                                pf=C.r2(L.pf_of(x), 2)) for n, x in g.items()},
                checks=checks, passed=all(checks.values())), coins


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--coins", required=True)
    ap.add_argument("--new")
    ap.add_argument("--download", action="store_true")
    ap.add_argument("--rehearse", action="store_true")
    a = ap.parse_args()
    log = json.loads(LOG.read_text())
    if not a.rehearse and any(u.get("test_id") == TEST_ID for u in log["uses"]):
        sys.exit("Already used once. No second try.")
    if a.download:
        return download(Path(a.new))
    new = None if a.rehearse else a.new
    assert a.rehearse or new, "--new is needed for the check"
    with cf.ProcessPoolExecutor(4) as pool:
        tr = dict(zip(COINS, pool.map(one, [a.coins] * len(COINS), [new] * len(COINS), COINS)))
    if a.rehearse:
        for y in range(2020, 2026):
            d, _ = judge(tr, y)
            print(y, "PASS" if d["passed"] else "miss", d["trades"], "trades, luck", d["beats_luck_pct"], f"coins {d['coins_better']}/{d['coins']}",
                  {k: (v["n"], v["avg_r"]) for k, v in d["groups"].items()})
        return
    d, coins = judge(tr, 2026)
    d["per_coin"], d["last_trade"] = coins, max(t.date.max() for t in tr.values())
    d["trades_list"] = {c: [[x.date, x.side, C.r2(x.r, 4), C.r2(x.q, 3)] for x in t[(t.year == 2026) & t.q.notna()].itertuples()] for c, t in tr.items()}
    OUT.write_text(json.dumps(d, indent=1) + "\n")
    g = pd.concat([t[(t.year == 2026) & (t.q <= 1 / 3)] for t in tr.values()]).sort_values("t").r.to_numpy()
    log["uses"].append(dict(date="2026-12-25", kind="formal", strategy_id="CALM", market="+".join(coins), test_id=TEST_ID,
                            settings="Frozen BTC bot rules; calm = 14-day range in the lowest third of its past year; calm against wild trades", n=len(g),
                            pf=C.r2(L.pf_of(g), 3), tot_r=C.r2(g.sum(), 3), passed=d["passed"],
                            note=f"Formal, once. Numbers are the calm trades, 1R each, no overnight fee, Binance prices, assumed costs. Bar: calm beats wild, better than {NEED_LUCK}% of "
                                 "shifted labels, on two thirds of the coins. Approved by Rudolph 2026-12-25 13:45 UTC."))
    LOG.write_text(json.dumps(log, indent=1) + "\n")
    print({k: v for k, v in d.items() if k not in ("per_coin", "trades_list")})
    for c, x in coins.items():
        print(c, x)


if __name__ == "__main__":
    main()
