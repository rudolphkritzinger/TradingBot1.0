"""Build the backtest results dashboard from every standard results file.

Plain English: this collects every test's results form (results/runs/*.json) plus the
2026 hold-out log, checks each one is filled in correctly, and bakes them into one
page, results/dashboard/index.html, that opens in any browser with no internet needed
for the data.

Usage (from the repo folder):
    python results/dashboard/build_dashboard.py
Then open results/dashboard/index.html, or ask Claude to republish the online copy.

A new backtest only has to write its file with backtests/results_format.py:write_results().
"""
from __future__ import annotations

import datetime as dt
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "backtests"))
from results_format import RUNS_DIR, validate  # noqa: E402

HERE = Path(__file__).resolve().parent


def main() -> int:
    tests, bad = [], []
    for p in sorted(RUNS_DIR.glob("*.json")):
        doc = json.load(open(p))
        errs = validate(doc)
        if doc.get("test_id") != p.stem:
            errs.append(f"test_id '{doc.get('test_id')}' must equal file name '{p.stem}'")
        if doc.get("period") == "holdout":
            errs.append("hold-out results are not drawn; log the use in results/holdout_log.json instead")
        if errs:
            bad.append((p.name, errs))
            continue
        tests.append(doc)
    for name, errs in bad:
        print(f"SKIPPED {name}:\n  " + "\n  ".join(errs))
    holdout = json.load(open(ROOT / "results" / "holdout_log.json"))
    data = dict(built=dt.date.today().isoformat(), tests=sorted(tests, key=lambda t: t["run_date"]),
                holdout=holdout)
    blob = json.dumps(data, separators=(",", ":")).replace("</", "<\\/")
    html = (HERE / "template.html").read_text().replace("/*__DATA__*/null", blob)
    out = HERE / "index.html"
    out.write_text(html)
    n = sum(len(t["variations"]) for t in tests)
    print(f"{len(tests)} tests, {n} variations, {len(holdout['uses'])} hold-out uses -> {out} "
          f"({out.stat().st_size // 1024} KB)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
