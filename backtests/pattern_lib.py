"""Shared parts of the first round of pattern ideas (month end, Tokyo payday dollars, oil weekdays).

Plain English: loads free price history, walks a trade through its minutes to its stop or its exit, and turns a finished
test into the 0 to 100 score that was written down in results/2026-12-24_Pattern_ideas.md before anything was run.

Results are in R: 1R = the distance from entry to the hard stop.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from results_format import compute_stats  # noqa: E402

HF = "https://huggingface.co/datasets/bunqi/{0}/tree/main/1"
RESULTS = Path(__file__).resolve().parents[1] / "results"


class Minutes:
    """1-minute bars from a folder of monthly parquet files. t = UTC seconds, bar start."""

    def __init__(self, folder):
        files = sorted(Path(folder).glob("*.parquet"))
        if not files:
            sys.exit(f"No parquet files in {folder}. Download them from {HF}")
        d = pd.concat([pd.read_parquet(f) for f in files]).drop_duplicates("time").sort_values("time")
        self.t = d["time"].to_numpy(np.int64)
        self.o, self.h, self.l, self.c = (d[k].to_numpy(float) for k in ("open", "high", "low", "close"))

    def at(self, sec):
        """Index of the first bar at or after this moment."""
        return int(np.searchsorted(self.t, sec, side="left"))


def walk(m: Minutes, i, j, side, stop_frac, close_exit=False):
    """Enter at the open of bar i. Leave at the stop, or at the open of bar j (close_exit: at the close of bar j-1).

    Returns (gross return as a fraction of the entry price, exit reason). A jump past the stop fills at the bar's open.
    """
    e = m.o[i]
    stop = e * (1 - side * stop_frac)
    hit = np.flatnonzero(m.l[i:j] <= stop) if side > 0 else np.flatnonzero(m.h[i:j] >= stop)
    if len(hit):
        k = i + hit[0]
        px = stop if k == i else (min(stop, m.o[k]) if side > 0 else max(stop, m.o[k]))
        return side * (px / e - 1), "stop"
    px = m.c[j - 1] if close_exit else m.o[j]
    return side * (px / e - 1), "time"


def pf(r):
    r = np.asarray(r, float)
    loss = -r[r <= 0].sum()
    return float(r[r > 0].sum() / loss) if loss > 0 else 99.0


def beats(real_mean, random_means):
    """Share of random runs (in %) that the real average result beats."""
    return float((np.asarray(random_means) < real_mean).mean() * 100)


def summary(dates, r, r2, random_pcts):
    """r = results in R after costs, r2 = at double costs, random_pcts = {comparison: beats %}."""
    s = compute_stats(r)
    years = pd.Series(np.asarray(r, float), index=pd.to_datetime(list(dates)).year).groupby(level=0).sum()
    good = float((years > 0).mean() * 100)
    hardest = min(random_pcts.values())
    part = lambda x, lo, hi, pts: float(np.clip((x - lo) / (hi - lo), 0, 1) * pts)
    raw = (part(s["pf"], 1.0, 1.5, 30) + part(hardest, 50, 100, 30) + part(good, 40, 100, 20)
           + part(pf(r2), 0.9, 1.3, 20))
    score = min(raw, 60) if s["n"] < 100 else raw
    return dict(stats=s, pf_cost_2x=round(pf(r2), 3), beats=dict((k, round(v, 1)) for k, v in random_pcts.items()),
                years_profitable=f"{int((years > 0).sum())} of {len(years)}", years={int(k): round(v, 2) for k, v in years.items()},
                score=round(score), verdict="dig deeper" if score >= 60 else "shelf" if score >= 35 else "set aside")


def line(name, s):
    b = ", ".join(f"{k} {v:.0f}%" for k, v in s["beats"].items())
    st = s["stats"]
    return (f"{name:28s} n {st['n']:4d}  PF {st['pf']:.2f}  2x cost {s['pf_cost_2x']:.2f}  avg {st['avg_r']:+.3f}R  "
            f"total {st['tot_r']:+.1f}R  drop {st['dd_r']:.1f}R  years {s['years_profitable']}  beats: {b}  SCORE {s['score']}")
