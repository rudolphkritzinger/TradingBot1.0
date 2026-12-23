"""How often would the frozen VPIN breakout rules fire? Counts and stop sizes only: NO profit or loss is computed.

Plain English: a test needs at least 150 trades. This counts the entry signals in 2018-2025, how wide the stops are
compared with Exness's costs, and how much the filters agree with each other.

Usage: python research/vpin/signal_count.py --vpin /tmp/vpin --exness <BTCUSDm M1 csv>
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import vpin_lib as V  # noqa: E402
from feasibility import load_exness, mins, year  # noqa: E402

ROOT = HERE.parents[1]


def h1(x):
    g = x.groupby(x.t // 60)
    b = pd.DataFrame({"o": g.open.first(), "h": g.high.max(), "l": g.low.min(), "c": g.close.last()})
    pc = b.c.shift(1)
    tr = pd.concat([b.h - b.l, (b.h - pc).abs(), (b.l - pc).abs()], axis=1).max(axis=1)
    b["atr"] = tr.rolling(24).mean()
    b["up"], b["dn"] = b.h.rolling(24).max().shift(1), b.l.rolling(24).min().shift(1)
    return b


def pct_rank(s):
    return pd.Series(s).rolling(90 * 24, min_periods=30 * 24).rank(pct=True).values


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--vpin", required=True)
    ap.add_argument("--exness", required=True)
    a = ap.parse_args()
    d = V.load(Path(a.vpin) / "BTCUSDT.npy")
    x = load_exness(a.exness)
    x = x[x.t < mins("2026-01-01")]
    b = h1(x)
    end = (b.index.values + 1) * 60                                          # minute the bar closes
    grid = np.arange(d.t.iloc[0] // 60 + 24 * 11, mins("2026-01-01") // 60 + 1) * 60
    lp = np.log(pd.Series(d.c.values, d.t.values).reindex(np.arange(d.t.iloc[0], grid[-1])).ffill())
    past = (lp.diff() ** 2).rolling(1440).sum()
    gates = {"V1_bulk_vpin": pct_rank(V.at(V.vpin(d, "bvc"), grid)), "V2_true_buyer_vpin": pct_rank(V.at(V.vpin(d, "taker"), grid)),
             "C1_wildness": pct_rank(past.reindex(grid - 1).values)}
    side = np.where(b.c > b.up, 1, np.where(b.c < b.dn, -1, 0))
    clock = end % 1440
    ok = (side != 0) & ~((clock >= 1230) & (clock < 1350)) & np.isfinite(b.atr.values)
    sp = pd.Series(x.spread.values * .01, x.t.values)
    spr = sp.reindex(end, method="ffill").values
    spr = np.where((end < mins("2021-01-01")) | (spr <= 0), b.c * .001, spr)
    cost_r = (spr + 2 * .0001 * b.c.values) / (2 * b.atr.values)
    out = {}
    sel = {"C0_no_filter": ok}
    for k, r in gates.items():
        q = pd.Series(r, grid).reindex(end - 60).values                      # known when the breakout hour STARTS
        late = pd.Series(r, grid).reindex(end).values
        out.setdefault("high_share_pct", {})[k] = dict(
            all_hours=round(float((q[np.isfinite(q)] >= .8).mean() * 100), 1), breakout_hours_start=round(float((q[ok] >= .8).mean() * 100), 1),
            breakout_hours_end=round(float((late[ok] >= .8).mean() * 100), 1))
        sel[k] = ok & (q >= .8)
    for k, m in sel.items():
        i = np.flatnonzero(m)
        keep, last = [], -10 ** 9
        for j in i:                                                         # fewest trades: every trade lasts the full 24 h
            if end[j] >= last + 1440:
                keep.append(j)
                last = end[j]
        keep = np.array(keep)
        out[k] = dict(signals=int(len(i)), trades_at_least=len(keep),
                      per_year={int(y): int(n) for y, n in pd.Series(year(end[keep])).value_counts().sort_index().items()},
                      stop_pct_median=round(float(np.median(2 * b.atr.values[keep] / b.c.values[keep]) * 100), 2),
                      cost_R_median=round(float(np.median(cost_r[keep])), 3),
                      cost_R_2025=round(float(np.median(cost_r[keep][year(end[keep]) == 2025])), 3),
                      cost_over_0_15R_pct=round(float((cost_r[keep] > .15).mean() * 100), 1))
    s1, s2, sc = (sel[k] for k in ("V1_bulk_vpin", "V2_true_buyer_vpin", "C1_wildness"))
    out["overlap"] = dict(V1_signals_also_in_C1_pct=round(float((s1 & sc).sum() / s1.sum() * 100), 1),
                          V1_signals_also_in_V2_pct=round(float((s1 & s2).sum() / s1.sum() * 100), 1))
    (ROOT / "results/2026-12-23_BTC_VPIN_signal_count.json").write_text(json.dumps(out, indent=1))
    for k, o in out.items():
        print(k, o)


if __name__ == "__main__":
    main()
