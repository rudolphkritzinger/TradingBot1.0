"""Futures prices of the other coins, for search round 4 (funding fees on more coins). 2026 is never kept.

Usage:  python backtests/team_data4.py --out /tmp/s1        (after team_data.py)
"""
import argparse
import concurrent.futures as cf
from pathlib import Path

import team_data as TD3

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True, type=Path)
    out = ap.parse_args().out
    coins = sorted(f.stem[5:] for f in (out / "sealed" / "extra").glob("FUND_*.npz"))
    with cf.ThreadPoolExecutor(24) as pool, cf.ThreadPoolExecutor(6) as outer:
        def one(c):
            if not (out / "sealed" / "extra" / f"PERP_{c}.npz").exists():
                try:
                    TD3.futures(out, pool, c)
                except Exception as e:
                    print(c, "skipped:", type(e).__name__, e)
        list(outer.map(one, coins))
