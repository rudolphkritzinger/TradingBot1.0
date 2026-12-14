"""Standard results file that every backtest writes, so the results dashboard can show it.

Plain English: every test fills in the same form. The form says what was tested,
what the pass bar was (written before the test), and lists every trade of every
variation. The dashboard reads all the forms in results/runs/ and draws them side by side.

File: results/runs/<test_id>.json   (one file per test run; never edit after the fact)

{
  "schema": "tradingbot-results/1",
  "test_id": "2026-12-14_US500_ORB_v1",       # = file name without .json
  "run_date": "2026-12-14",
  "kind": "backtest",                          # backtest | forward_demo | live
  "market": "US500", "symbol": "US500m",
  "strategy": "Opening range breakout", "strategy_id": "ORB", "version": "v1",
  "period": "in_sample",                       # in_sample | holdout (2026, only on frozen settings)
  "data": {"file": "...csv", "from": "2023-12-14", "to": "2025-12-31", "days": 507},
  "costs": {"spread_pts": 0.6, "slippage_pts_per_side": 0.1, "swap": "none, flat by 12:00 NY"},
  "script": "backtests/us500_orb_backtest.py",
  "pass_bar": {"text": ["Profit factor 1.2 or more", ...],
               "checks": {"pf_1.2": "PF >= 1.2", ...}},   # ids used in each variation's checks
  "fixed_settings": {...}, "grid": {...},      # free-form: settings shared by all variations / what was varied
  "verdict": "fail", "summary": "one or two plain sentences", "next": "what we decided",
  "variations": [
    {"id": "box30_t0_s1", "label": "30 min box, time exit, stop other side",
     "params": {"box": 30, "target": 0.0, "stop_frac": 1.0},
     "stats": {n, win, pf, tot_r, avg_r, dd_r, avg_win, avg_loss},   # from compute_stats()
     "years": {"2024": {...same stats...}, "2025": {...}},
     "baseline": {"kind": "random entry", "runs": 200, "pf_median": 0.98, "beats_pct": 97.5},  # or null
     "extra": {"pf_cost_2x": 1.01, "exits": {"stop": 120, ...}},     # free-form numbers
     "checks": {"pf_1.2": false, ...}, "passed": false,
     "trades": [["2024-01-02", 1, 15, -1.06, "stop"], ...]           # date, side(+1/-1), entry minute, R, exit reason
    }, ...
  ]
}

Rules:
- Every variation tried goes in the file, including the bad ones (the dashboard counts them as tries).
- Trades are in R (1R = the amount risked on that trade) after costs.
- 2026 hold-out uses are logged in results/holdout_log.json, never mixed into an in-sample file.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

SCHEMA = "tradingbot-results/1"
RUNS_DIR = Path(__file__).resolve().parents[1] / "results" / "runs"
REQUIRED = ["schema", "test_id", "run_date", "kind", "market", "strategy", "strategy_id",
            "period", "data", "costs", "pass_bar", "verdict", "variations"]


def compute_stats(rs) -> dict:
    """Same stats for every test: trades, win %, profit factor, total/avg R, worst drawdown in R."""
    rs = [float(r) for r in rs]
    n = len(rs)
    if n == 0:
        return dict(n=0, win=0.0, pf=0.0, tot_r=0.0, avg_r=0.0, dd_r=0.0, avg_win=0.0, avg_loss=0.0)
    wins = [r for r in rs if r > 0]
    losses = [r for r in rs if r <= 0]
    gw, gl = sum(wins), -sum(losses)
    cum, peak, dd = 0.0, 0.0, 0.0
    for r in rs:
        cum += r
        peak = max(peak, cum)
        dd = max(dd, peak - cum)
    return dict(n=n, win=round(len(wins) / n * 100, 2), pf=round(gw / gl, 4) if gl > 0 else 99.0,
                tot_r=round(cum, 3), avg_r=round(cum / n, 4), dd_r=round(dd, 3),
                avg_win=round(gw / len(wins), 4) if wins else 0.0,
                avg_loss=round(-gl / len(losses), 4) if losses else 0.0)


def make_variation(vid, label, params, trades, checks, passed, baseline=None, extra=None) -> dict:
    """trades: list of [date 'YYYY-MM-DD', side +1/-1, entry minute, R, exit reason], in time order."""
    trades = [[str(t[0]), int(t[1]), int(t[2]), round(float(t[3]), 4), str(t[4])] for t in trades]
    years = {}
    for y in sorted({t[0][:4] for t in trades}):
        years[y] = compute_stats([t[3] for t in trades if t[0][:4] == y])
    return dict(id=vid, label=label, params=params, stats=compute_stats([t[3] for t in trades]),
                years=years, baseline=baseline, extra=extra or {},
                checks={k: bool(v) for k, v in checks.items()}, passed=bool(passed), trades=trades)


def validate(doc: dict) -> list[str]:
    """Return a list of problems (empty = fine)."""
    errs = [f"missing '{k}'" for k in REQUIRED if k not in doc]
    if doc.get("schema") != SCHEMA:
        errs.append(f"schema must be {SCHEMA}")
    if doc.get("period") not in ("in_sample", "holdout"):
        errs.append("period must be in_sample or holdout")
    ids = doc.get("pass_bar", {}).get("checks", {})
    seen = set()
    for v in doc.get("variations", []):
        for k in ("id", "label", "params", "stats", "years", "checks", "passed", "trades"):
            if k not in v:
                errs.append(f"variation {v.get('id')}: missing '{k}'")
        if v.get("id") in seen:
            errs.append(f"duplicate variation id {v.get('id')}")
        seen.add(v.get("id"))
        for c in v.get("checks", {}):
            if c not in ids:
                errs.append(f"variation {v.get('id')}: check '{c}' not in pass_bar.checks")
        dates = [t[0] for t in v.get("trades", [])]
        if dates != sorted(dates):
            errs.append(f"variation {v.get('id')}: trades not in date order")
        if doc.get("period") == "in_sample" and any(d >= "2026-01-01" for d in dates):
            errs.append(f"variation {v.get('id')}: in-sample file holds 2026 trades (hold-out leak)")
        if any(isinstance(t[3], float) and math.isnan(t[3]) for t in v.get("trades", [])):
            errs.append(f"variation {v.get('id')}: NaN trade result")
    return errs


def write_results(doc: dict, runs_dir: Path = RUNS_DIR) -> Path:
    doc = dict(doc, schema=SCHEMA)
    errs = validate(doc)
    if errs:
        raise ValueError("results file is not valid:\n  " + "\n  ".join(errs))
    runs_dir.mkdir(parents=True, exist_ok=True)
    out = runs_dir / f"{doc['test_id']}.json"
    with open(out, "w") as f:
        json.dump(doc, f, separators=(",", ":"))
    return out
