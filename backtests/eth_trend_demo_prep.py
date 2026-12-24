"""Everything the ETH demo needs from the old ETH trades: rule check, normal range of demo results, stress test, account size.

Plain English: re-plays the MT5 bot's rules on ETH prices to check they match the backtest, then shows what a normal
good or bad run of 30 demo trades looks like. No new settings and no new test: same rules, same 406 trades.

Usage: python backtests/eth_trend_demo_prep.py --coins /tmp/coins --new /tmp/coins2026
       python backtests/eth_trend_demo_prep.py --exness <ETHUSDm M1 csv> --mt5-log ETHUSDm_2612200_trades.csv
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import btc_trend_mql5_check as K  # noqa: E402
import coins_trend_v1 as X  # noqa: E402
import niche_ideas_v1 as N  # noqa: E402
import niche_lib as L  # noqa: E402


def load_exness(path):
    """An MT5 export of ETHUSDm 1-minute bars, only for matching demo trades."""
    df = pd.read_csv(path, sep="\t")
    df.columns = [c.strip("<>").lower() for c in df.columns]
    t = pd.to_datetime(df["date"] + " " + df["time"], format="%Y.%m.%d %H:%M:%S").values.astype("datetime64[m]").astype(np.int64)
    o, h, lo, c = (df[k].to_numpy(float) for k in ("open", "high", "low", "close"))
    return L.M1("COIN", t, o, h, lo, c, c * L.COSTS["COIN"]["spread_pct"] / 100)


def drop(x):
    c = np.r_[0.0, np.cumsum(x)]
    return float((np.maximum.accumulate(c) - c).max())


def demo_range(name, r, n, draws=20000, seed=1):
    rng = np.random.default_rng(seed)
    d = rng.choice(r, (draws, n))
    tot, dd = d.sum(1), np.array([drop(x) for x in d])
    q = lambda a, p: round(float(np.percentile(a, p)), 1)
    print(f"{name}, {n} trades: total R worst 5% {q(tot, 5)}, worst 25% {q(tot, 25)}, middle {q(tot, 50)} | "
          f"worst drop R 95th {q(dd, 95)}, 75th {q(dd, 75)}, middle {q(dd, 50)} | lost money {np.mean(tot < 0) * 100:.0f}%")


def kill_odds(name, r, risk=0.0025, years=3, per_year=51, sims=5000, seed=7):
    """Bootstrap of closed trades, compounding. Ignores dips inside open trades and the guard's pauses."""
    rng = np.random.default_rng(seed)
    e = np.cumprod(1 + risk * rng.choice(r, (sims, years * per_year)), axis=1)
    e = np.c_[np.ones(sims), e]
    dd = (1 - e / np.maximum.accumulate(e, axis=1)).max(1)
    print(f"{name}: over {years} years at {risk:.2%} risk, 95th percentile drop {np.percentile(dd, 95) * 100:.1f}%, "
          f"12% kill switch fires in {np.mean(dd >= 0.12) * 100:.1f}% of runs")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--coins")
    ap.add_argument("--new")
    ap.add_argument("--exness")
    ap.add_argument("--mt5-log")
    a = ap.parse_args()
    L.BTC_SWAP_MODE = "real_pct"
    if a.mt5_log:
        m, log = load_exness(a.exness), K.load_mt5_log(a.mt5_log)
        if not log:
            sys.exit("No trades in the MT5 log yet.")
        lo, hi = min(t["bar_min"] for t in log), max(t["bar_min"] for t in log)
        K.compare(K.replay_mql5(m, lo, hi + 240), log, "ETH: MT5 trades log vs the bot's rules")
        return
    m = X.load_coin(a.coins, "ETH")
    old = X.frozen(m, "ETH")
    ref = [dict(bar_min=t["t"], side=t["side"]) for t in old]
    K.compare(ref, K.replay_mql5(m, 0, 10 ** 12, cautious_entry_bar=True), "ETH 2018-2025, with the backtest's cautious entry-bar stop")
    live = K.replay_mql5(m, 0, 10 ** 12)
    K.compare(ref, live, "ETH 2018-2025, as the live bot trades")
    print("  live rules:", K.pf_line(K.add_r(m, live)))
    fee = np.array([t["r"] for t in old])
    free = np.array([t["r"] + t["s_r"] for t in old])
    for name, r in (("swap-free", free), ("with the overnight fee", fee)):
        print(f"\n{name}: PF {L.pf_of(r):.2f}, {r.sum():+.1f}R, worst drop {drop(r):.1f}R, longest losing run",
              max(len(s) for s in "".join("L" if x <= 0 else "W" for x in r).split("W")))
        for n in (30, 60):
            demo_range(name, r, n)
        kill_odds(name, r)
        kill_odds(name + ", edge as weak as ETH's 2026 (0.12R a trade)", r - r.mean() + 0.12)
    if a.new:           # 2026 ETH prices were used up on 2026-12-23; here only for the size of recent bars
        z = np.load(Path(a.new) / "ETH.npz")
        k = L.M1("COIN", *(z[c] for c in "tohlc"), z["c"] * 0)
        B = N.h4_bars(k)
        pc = np.r_[B["C"][0], B["C"][:-1]]
        atr = pd.Series(np.maximum(B["H"] - B["L"], np.maximum(abs(B["H"] - pc), abs(B["L"] - pc)))).rolling(20).mean().to_numpy()[-540:]
        print(f"\nLast 90 days to {L.min_to_ts(z['t'][-1])}: price {z['c'][-1]:.0f}, ATR {atr.min():.1f} to {atr.max():.1f}, now {atr[-1]:.1f}")
        for lot in (0.01, 0.1, 1.0):
            print(f"  equity needed at 0.25% risk if the smallest trade is {lot} ETH: {2 * atr.min() * lot / 0.0025:,.0f} to "
                  f"{2 * atr.max() * lot / 0.0025:,.0f} USD, now {2 * atr[-1] * lot / 0.0025:,.0f}")


if __name__ == "__main__":
    main()
