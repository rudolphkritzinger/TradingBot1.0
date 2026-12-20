"""Check that the MQL5 BTC trend bot follows the same rules as the Python backtest (roadmap step 8).

Plain English: the MT5 bot was written from the backtest's rules. This script re-plays the MT5 bot's
logic (as written in mql5/Include/TradingBot/Strategies/BTC_TrendH4.mqh) minute by minute on the same
BTC price history, and lists every trade where it differs from the Python backtest
(backtests/niche_ideas_v1.py, frozen setting n20_k4_sma200). It can also compare a real MT5 trades log.

Usage:
  python backtests/btc_trend_mql5_check.py --data /folder/with/BTCUSDm_M1_csv
  python backtests/btc_trend_mql5_check.py --data ... --mt5-log BTCUSDm_2612100_trades.csv --from 2026-01-01

What the replay mirrors from the MQL5 code:
- H4 bars from UTC minutes // 240 (Exness server clock is UTC).
- Levels known at the bar's open: 20-bar high/low, ATR20 (mean true range of the previous 20 bars),
  SMA200 of the previous 200 closes, last completed close.
- Entry on the first minute whose high (long) or low (short) passes the level, at max(open, level).
  The MT5 bot reacts to the first tick, so when BOTH sides break in one bar it takes the first one;
  the backtest skips such bars. That is an expected difference.
- No entries in the 20:00 UTC bar, nor in a bar where the previous trade exited.
- Initial stop 2 ATR; after each bar closes the stop tightens to (best price since entry) - 4 ATR.
- Stop hit inside a bar: exit at the stop. Bar opens past the stop: exit at the open.
Costs are not needed for matching trades, so this script ignores them.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import niche_lib as L  # noqa: E402
import niche_ideas_v1 as N  # noqa: E402

FROZEN = "n20_k4_sma200"
LOOK, SMA, ATRN, K0, K = 20, 200, 20, 2.0, 4.0
DAY = 1440


def replay_mql5(m: L.M1, start_min: int, end_min: int, cautious_entry_bar: bool = False):
    """cautious_entry_bar=True copies the backtest's shortcut: in the entry bar the stop counts as hit if the
    WHOLE bar's low/high reached it, even before the entry. The live bot can't be stopped by earlier prices."""
    B = N.h4_bars(m)
    O, H, Lo, C, T, i1 = B["O"], B["H"], B["L"], B["C"], B["T"], B["i1"]
    n = len(O)
    ends = np.r_[i1[1:], len(m.t)]
    pc = np.r_[C[0], C[:-1]]
    tr = np.maximum(H - Lo, np.maximum(abs(H - pc), abs(Lo - pc)))
    atr = pd.Series(tr).rolling(ATRN).mean().shift(1).values
    sma = pd.Series(C).rolling(SMA).mean().shift(1).values
    hh = pd.Series(H).rolling(LOOK).max().shift(1).values
    ll = pd.Series(Lo).rolling(LOOK).min().shift(1).values
    trades = []
    pos = None              # dict(side, fill, stop, ext, entry_bar)
    exit_bar = -1
    for j in range(max(LOOK, 220), n):
        a, b = i1[j], ends[j]
        if pos is not None:
            # bar open: tighten the stop from the bar that just closed (j-1)
            if j - 1 >= pos["entry_bar"]:
                s = pos["side"]
                pos["ext"] = max(pos["ext"], H[j - 1]) if s > 0 else min(pos["ext"], Lo[j - 1])
                trail = pos["ext"] - s * K * atr[j - 1]
                pos["stop"] = max(pos["stop"], trail) if s > 0 else min(pos["stop"], trail)
            s, st = pos["side"], pos["stop"]
            if (s > 0 and O[j] <= st) or (s < 0 and O[j] >= st):
                pos.update(exit=O[j], exit_min=int(T[j]), why="open past stop")
            else:
                hit = np.flatnonzero(m.l[a:b] <= st) if s > 0 else np.flatnonzero(m.h[a:b] >= st)
                if len(hit):
                    pos.update(exit=st, exit_min=int(m.t[a + hit[0]]), why="stop")
            if "exit" in pos:
                trades.append(pos)
                pos, exit_bar = None, j
            continue
        if j == exit_bar or np.isnan(atr[j]) or np.isnan(sma[j]) or (T[j] % DAY) == 1200:
            continue
        if not (start_min <= T[j] < end_min):
            continue
        up_ok, dn_ok = C[j - 1] > sma[j], C[j - 1] < sma[j]
        ups = np.flatnonzero(m.h[a:b] > hh[j]) if up_ok else np.array([], int)
        dns = np.flatnonzero(m.l[a:b] < ll[j]) if dn_ok else np.array([], int)
        if not len(ups) and not len(dns):
            continue
        if len(ups) and (not len(dns) or ups[0] <= dns[0]):
            k, s, fill = ups[0], 1, max(m.o[a + ups[0]], hh[j])
        else:
            k, s, fill = dns[0], -1, min(m.o[a + dns[0]], ll[j])
        stop = fill - s * K0 * atr[j]
        pos = dict(side=s, fill=fill, stop=stop, init_stop=stop, ext=fill, entry_bar=j,
                   entry_min=int(m.t[a + k]), bar_min=int(T[j]))
        # stop inside the rest of the entry bar
        rest_l, rest_h = (m.l[a:b], m.h[a:b]) if cautious_entry_bar else (m.l[a + k:b], m.h[a + k:b])
        hit = np.flatnonzero(rest_l <= stop) if s > 0 else np.flatnonzero(rest_h >= stop)
        if len(hit):
            pos.update(exit=stop, exit_min=int(m.t[min(a + k + hit[0], b - 1)]), why="stop")
            trades.append(pos)
            pos, exit_bar = None, j
        else:
            pos["ext"] = H[j] if s > 0 else Lo[j]      # the backtest seeds the extreme with the entry bar
    return trades


def add_r(m: L.M1, trades):
    """R after spread, slippage and swap (same cost model as the backtest, real swap as % of price)."""
    L.BTC_SWAP_MODE = "real_pct"
    for t in trades:
        i0, i1 = m.idx(t["entry_min"]), min(m.idx(t["exit_min"]), len(m.t) - 1)
        cs, sw = L.m1_cost(m, i0, i1, t["side"])
        risk = abs(t["fill"] - t["init_stop"])
        t["r"] = ((t["exit"] - t["fill"]) * t["side"] - cs - sw) / risk
    return trades


def pf_line(trades):
    r = np.array([t["r"] for t in trades])
    if not len(r):
        return "no trades"
    gl = -r[r <= 0].sum()
    pf = r[r > 0].sum() / gl if gl > 0 else float("inf")
    return f"{len(r)} trades, PF {pf:.2f}, total {r.sum():+.1f}R, win {np.mean(r > 0) * 100:.0f}%"


def python_reference(m: L.M1, holdout: bool):
    L.BTC_SWAP_MODE = "real_pct"
    v = N.test_trend(m, N.Period(holdout=holdout), False, only_ids={FROZEN})[0]
    out = []
    for t in v["trades"]:
        bar = L.to_min(pd.Timestamp(t["date"])) + t["minute"]
        out.append(dict(bar_min=int(bar), side=t["side"], r=t["r"], why=t["why"]))
    return out


def ts(minute):
    return L.min_to_ts(minute).strftime("%Y-%m-%d %H:%M")


def compare(ref, mine, label):
    a = {(t["bar_min"], t["side"]) for t in ref}
    b = {(t["bar_min"], t["side"]) for t in mine}
    both = a & b
    print(f"\n== {label}")
    print(f"Python backtest trades: {len(a)}   MQL5-logic trades: {len(b)}   same bar and side: {len(both)} "
          f"({len(both) / max(len(a), 1) * 100:.1f}% of backtest)")
    only_a = sorted(a - b)
    only_b = sorted(b - a)
    for name, lst in (("only in backtest", only_a), ("only in MQL5 logic", only_b)):
        print(f"  {name}: {len(lst)}")
        for bar, side in lst[:15]:
            print(f"    {ts(bar)} UTC  {'BUY' if side > 0 else 'SELL'}")
    return len(both), len(a), len(b)


def load_mt5_log(path):
    df = pd.read_csv(path)
    df = df[df["entry"] == "IN"]
    t = pd.to_datetime(df["time_server"], format="%Y.%m.%d %H:%M:%S")
    mins = t.values.astype("datetime64[m]").astype(np.int64)
    return [dict(bar_min=int(x - x % 240), side=1 if d == "BUY" else -1) for x, d in zip(mins, df["direction"])]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--mt5-log", help="trades CSV written by the MT5 bot (MQL5/Files/TradingBot/...)")
    ap.add_argument("--from", dest="start", default=None, help="only compare trades from this date (YYYY-MM-DD)")
    a = ap.parse_args()
    m = L.load_m1("BTC", Path(a.data) / N.FILES["BTC"])
    s0 = L.to_min(a.start) if a.start else 0
    ref_is = [t for t in python_reference(m, False) if t["bar_min"] >= s0]
    mine_is = replay_mql5(m, s0, L.to_min(L.HOLDOUT))
    compare(ref_is, mine_is, "In-sample (to Dec 2025): backtest vs MQL5 logic replay")
    print("  backtest:", pf_line(ref_is), "| MQL5 logic:", pf_line(add_r(m, mine_is)))
    mine_c = replay_mql5(m, s0, L.to_min(L.HOLDOUT), cautious_entry_bar=True)
    compare(ref_is, mine_c, "Same, with the backtest's cautious entry-bar stop copied (checks the rest of the logic)")
    ref_ho = python_reference(m, True)
    mine_ho = replay_mql5(m, L.to_min(L.HOLDOUT), 10 ** 12)
    compare(ref_ho, mine_ho, "2026 hold-out: backtest vs MQL5 logic replay")
    print("  backtest:", pf_line(ref_ho), "| MQL5 logic:", pf_line(add_r(m, mine_ho)))
    if a.mt5_log:
        log = load_mt5_log(a.mt5_log)
        lo = min(t["bar_min"] for t in log) if log else s0
        hi = max(t["bar_min"] for t in log) + 1 if log else s0
        mine = [t for t in replay_mql5(m, lo, hi + 240)]
        compare(mine, log, "MT5 trades log vs MQL5 logic replay (same period)")


if __name__ == "__main__":
    main()
