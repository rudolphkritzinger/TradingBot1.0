"""Commodity currencies follow raw materials late: the one refining round. Plan: results/plans/2026-12-25_Raw_Materials_v2_plan.md

Plain English: the rule of search round 2, idea K, unchanged, on more currency pairs so that it trades more often. 12 versions on old prices (up to 2022), one locked,
and one check of that version on 2023 to 2025. 2026 is never downloaded. Same engine, costs logic and random comparisons as the search rounds.

Usage:  python backtests/search_data.py --out /tmp/s1 --part cfd     then     python backtests/search_data3.py --out /tmp/s1
        python backtests/raw_materials_v2.py --data /tmp/s1 --test | --search | --check | --export
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import json
from pathlib import Path

import numpy as np

import search_round1 as S
import search_round2 as R

COST = {**dict.fromkeys(("AUDUSD", "NZDUSD", "USDCAD"), .015), "USDZAR": .08, "USDNOK": .05, "USDMXN": .06,
        **dict.fromkeys(("AUDJPY", "NZDJPY", "CADJPY", "EURAUD", "EURNZD", "EURCAD"), .025)}       # round trip, % of price, assumed
DOLLAR = {"AUDUSD": 1, "NZDUSD": 1, "USDCAD": -1, "USDZAR": -1, "USDNOK": -1, "USDMXN": -1}
CROSS = {"AUDUSD": 1, "NZDUSD": 1, "USDCAD": -1, "AUDJPY": 1, "NZDJPY": 1, "CADJPY": 1, "EURAUD": -1, "EURNZD": -1, "EURCAD": -1}
SETS = {"six dollar pairs": DOLLAR, "nine pairs of three currencies": CROSS, "all twelve": {**DOLLAR, **CROSS}}


def decisions(idea, v, folder):
    return R.late_currencies(folder, SETS[v[0]], v[1], v[2], COST)


def label(idea, i):
    s, k, n = S.GRID[idea][i]
    return f"{s}, raw materials move {k} times normal, hold {n} days"


S.decisions, S.label = decisions, label
S.NAMES = {"L": "Commodity currencies follow raw materials late, refined"}
S.GRID = {"L": [(s, k, n) for s in SETS for k in (1, 1.5) for n in (2, 5)]}
S.START, S.STOP, S.TWO_SIDED = {"L": S.sec("2005-01-01")}, {"L": 2}, "L"
S.MARKET, S.ROUND, S.PLAN = {"L": ("FX", "12 commodity currency pairs")}, 3, "results/plans/2026-12-25_Raw_Materials_v2_plan.md"
S.TAG, S.SCRIPT, S.REPORT = "RAWMATERIALS_v2", "backtests/raw_materials_v2.py", "results/2026-12-25_Raw_Materials_v2.md"
S.FOUND, S.CHECKED = S.RESULTS / "2026-12-25_Raw_Materials_v2_practice.json", S.RESULTS / "2026-12-25_Raw_Materials_v2_check.json"


def old_and_new(data):
    """Splits each version's trades into the three pairs of round 2 and the pairs added now. Added after the run, to explain the result."""
    doc, listed, out = json.loads(S.FOUND.read_text()), json.loads((data / f"practice_trades_{S.ROUND}.json").read_text()), {}
    for i, v in enumerate(doc["ideas"]["L"]["versions"]):
        part = {}
        for word, old in (("old_pairs", True), ("new_pairs", False)):
            r = np.array([x[3] for x in listed[f"L{i}"] if (x[1] in ("AUDUSD", "NZDUSD", "USDCAD")) == old])
            part[word] = dict(trades=len(r), pf=round(S.pf(r), 2))
        out[v["version"]] = part
    doc["ideas"]["L"]["old_and_new_pairs"] = out
    S.FOUND.write_text(json.dumps(doc, indent=1) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", type=Path, required=True)
    for k in ("test", "search", "check", "export"):
        ap.add_argument(f"--{k}", action="store_true")
    a = ap.parse_args()
    if a.test:
        S.test()
        R.test(a.data / "practice", lambda idea, v, folder: decisions(idea, ("all twelve", 1, 2), folder))
    if a.export:
        S.export(a.data)
    with cf.ProcessPoolExecutor(4) as pool:
        if a.search:
            S.search(a.data, pool)
            old_and_new(a.data)
        if a.check:
            S.check(a.data, pool)


if __name__ == "__main__":
    main()
