"""Daily prices of more US funds, for search round 5. 2026 is never kept.

Usage:  python backtests/team_data5.py --out /tmp/s1        (after team_data.py)
"""
import argparse
from pathlib import Path

import team_data as TD3

FUNDS = "GLD SVXY HYG IEF EFA VNQ DBC SPLV SPHB XLK XLF XLE XLV XLI XLY XLP XLU XLB".split()

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True, type=Path)
    TD3.FUNDS = FUNDS
    TD3.funds(ap.parse_args().out)
