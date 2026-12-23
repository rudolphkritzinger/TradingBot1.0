"""Grade every past idea as Drop, Potential or Candidate from its saved results. No prices are read, no new tries.

    python research/grade_past_tests.py        prints the table and writes results/grades_first_look.json

Definitions, fixed first: results/plans/2026-12-23_Three_Grades_plan.md. This script does the "Potential" part for
the tests in results/runs/. Whole-account tests and the Candidate step are graded by hand in the report.
"""
import json
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parents[1]
RECHECKS = {"2026-12-20_BTC_TRENDH4_WF"}
# files that hold separate or opposite ideas: grade each on its own (fading is not a "neighbour" of breaking)
SPLIT = {"2026-12-14_US500_OvernightRange_v1": "mode", "2026-12-15_US500_MultiDayHolds_v1": "strategy",
         "2026-12-15_BTC_BTCMONDAY_v1": "signal", "2026-12-23_BTC_DEFENDER_v1": "idea"}
# the test's own yardstick or adding-up row; and coins, which are separate markets, not settings
SEPARATE = {"2026-12-23_COINS8_TRENDH4_v1"}


def neighbours(v, group):
    """Versions that differ in exactly one choice; for number choices, one step up or down."""
    names = list(v["params"])
    levels = {}
    for n in names:
        vals = list(dict.fromkeys(x["params"][n] for x in group))
        number = all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in vals)
        # 0 stands for "no target", which comes after the widest target
        levels[n] = sorted(vals, key=lambda x: (n.startswith("target") and x == 0, x)) if number else None
    out = []
    for w in group:
        diff = [n for n in names if w["params"][n] != v["params"][n]]
        if len(diff) == 1:
            lv = levels[diff[0]]
            if lv is None or abs(lv.index(w["params"][diff[0]]) - lv.index(v["params"][diff[0]])) == 1:
                out.append(w)
    return out


def look(v, group):
    near = neighbours(v, group)
    pfs = [w["stats"]["pf"] for w in near]
    b = v["baseline"]["beats_pct"] if v["baseline"] else None
    s = v["stats"]
    ok = [s["pf"] > 1, b is not None and b >= 80, not near or sum(p > 1 for p in pfs) * 2 >= len(near), s["n"] >= 30]
    return dict(id=v["id"], pf=s["pf"], n=s["n"], tot_r=s["tot_r"], dd_r=s["dd_r"], beats=b, near=len(near),
                near_ok=sum(p > 1 for p in pfs), middle=round(median(pfs + [s["pf"]]), 3), ok=ok, potential=all(ok),
                years=f"{sum(y['tot_r'] > 0 for y in v['years'].values())}/{len(v['years'])}",
                pf_no_swap=v["extra"].get("pf_no_swap"), failed=[k for k, c in v["checks"].items() if not c])


out = {}
for f in sorted((ROOT / "results/runs").glob("*.json")):
    d = json.loads(f.read_text())
    if f.stem in RECHECKS:
        continue
    groups = {"": d["variations"]}
    if f.stem in SPLIT:
        key = SPLIT[f.stem]
        groups = {str(k): [v for v in d["variations"] if v["params"][key] == k]
                  for k in dict.fromkeys(v["params"][key] for v in d["variations"])}
    if f.stem in SEPARATE:
        groups = {v["id"]: [v] for v in d["variations"]}
    for name, group in groups.items():
        rows = [look(v, group) for v in group]
        good = [r for r in rows if r["potential"]]
        lead = max(good or rows, key=lambda r: (r["middle"], r["pf"]))
        best = max(rows, key=lambda r: r["pf"])
        out[f.stem + (":" + name if name else "")] = dict(
            grade="Potential" if good else "Drop", versions=len(rows), good=len(good),
            profitable=sum(r["pf"] > 1 for r in rows), lead=lead, best=best)

if __name__ == "__main__":
    (ROOT / "results/grades_first_look.json").write_text(json.dumps(out, indent=1) + "\n")
    for k, g in out.items():
        r = g["lead"]
        print(f"{g['grade']:9} {k[11:]:44} good {g['good']:2}/{g['versions']:2} profitable {g['profitable']:2} | {r['id']} PF {r['pf']:.2f} n {r['n']} "
              f"R {r['tot_r']:.0f} dd {r['dd_r']:.1f} beats {r['beats']} near {r['near_ok']}/{r['near']} mid {r['middle']} yrs {r['years']} noswap {r['pf_no_swap']} ok {''.join('Y' if x else 'n' for x in r['ok'])} fails {r['failed']}")
