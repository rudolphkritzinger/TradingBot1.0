"""Build the backtest results dashboard from every standard results file.

Plain English: this collects every test's results form (results/runs/*.json), the 2026
hold-out log and the plain-English notes (notes.json), checks each form, and writes:
  - index.html          a light page: every variation's numbers plus a weekly profit line
  - trades/<test>.json  the full trade list of each test, loaded only when you open a variation
The raw files in results/runs/ are never changed.

Usage (from the repo folder):
    python results/dashboard/build_dashboard.py
Then ask Claude to republish the online copy (index.html + trades/). Opening index.html
straight from disk works for everything except the trade lists, which need a web server:
    python -m http.server -d results/dashboard 8000   ->  http://localhost:8000

A new backtest only has to write its file with backtests/results_format.py:write_results()
and get one line in notes.json (order + plain-English idea).
"""
from __future__ import annotations

import datetime as dt
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "backtests"))
from results_format import RUNS_DIR, validate  # noqa: E402

HERE = Path(__file__).resolve().parent
EPOCH_MONDAY = dt.date(1970, 1, 5)


def week_no(d: str) -> int:
    """Week number counted from a Monday, so every test shares the same week grid."""
    return (dt.date.fromisoformat(d) - EPOCH_MONDAY).days // 7


def weekly_curve(trades):
    """Running total R at the end of each week, from the first trade's week to the last."""
    if not trades:
        return None
    w0, w1 = week_no(trades[0][0]), week_no(trades[-1][0])
    vals, cum, i = [], 0.0, 0
    for w in range(w0, w1 + 1):
        while i < len(trades) and week_no(trades[i][0]) <= w:
            cum += trades[i][3]
            i += 1
        vals.append(round(cum, 1))
    return [w0, vals]


def rnd(x):
    """Round every float to 3 decimals so the page stays light (display uses 0-2 decimals)."""
    if isinstance(x, float):
        return round(x, 3)
    if isinstance(x, dict):
        return {k: rnd(v) for k, v in x.items()}
    if isinstance(x, list):
        return [rnd(v) for v in x]
    return x


def main() -> int:
    notes = json.load(open(HERE / "notes.json"))
    tests, bad, trade_files = [], [], {}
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
        note = notes["tests"].get(doc["test_id"], {})
        if not note:
            print(f"NOTE MISSING for {doc['test_id']}: add order + idea to notes.json (shown last for now)")
        light_vars, full = [], {}
        for v in doc["variations"]:
            full[v["id"]] = v["trades"]
            light = rnd({k: v[k] for k in v if k != "trades"})
            light["years"] = {y: {k: s[k] for k in ("n", "pf", "tot_r")} for y, s in light["years"].items()}
            light["w"] = weekly_curve(v["trades"])
            light["first"] = v["trades"][0][0] if v["trades"] else None
            light["last"] = v["trades"][-1][0] if v["trades"] else None
            light_vars.append(light)
        trade_files[doc["test_id"]] = full
        meta = {k: doc[k] for k in doc if k != "variations"}
        meta.update(variations=light_vars, idea=note.get("idea", ""), order=note.get("order", 999),
                    recheck_of=note.get("recheck_of"), grade=note.get("grade"), grade_note=note.get("grade_note", ""), combined=note.get("combined", 0))
        tests.append(meta)
    for name, errs in bad:
        print(f"SKIPPED {name}:\n  " + "\n  ".join(errs))
    tests.sort(key=lambda t: (t["order"], t["run_date"], t["test_id"]))
    holdout = json.load(open(ROOT / "results" / "holdout_log.json"))
    # newest result, not today's date: the same inputs always give the same page, so the sync check can compare it
    newest = max([t["run_date"] for t in tests] + [u["date"] for u in holdout["uses"]])
    data = dict(built=newest, tests=tests, holdout=holdout,
                candidate=notes.get("candidate"))
    blob = json.dumps(data, separators=(",", ":")).replace("</", "<\\/")
    html = (HERE / "template.html").read_text().replace("/*__DATA__*/null", blob)
    out = HERE / "index.html"
    out.write_text(html)
    tdir = HERE / "trades"
    shutil.rmtree(tdir, ignore_errors=True)
    tdir.mkdir()
    for tid, full in trade_files.items():
        with open(tdir / f"{tid}.json", "w") as f:
            json.dump(full, f, separators=(",", ":"))
    n = sum(len(t["variations"]) for t in tests)
    tsize = sum(p.stat().st_size for p in tdir.glob("*.json")) // 1024
    print(f"{len(tests)} tests, {n} variations, {len(holdout['uses'])} hold-out uses -> {out.name} "
          f"({out.stat().st_size // 1024} KB) + {len(trade_files)} trade files ({tsize} KB, loaded on click)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
