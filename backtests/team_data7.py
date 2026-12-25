"""Daily prices of more US funds, for search round 7. 2026 is never kept.

Usage:  python backtests/team_data7.py --out /tmp/s1        (after team_data.py and team_data5.py)
"""
import argparse
from pathlib import Path

import team_data as TD3

COUNTRIES = "EWA EWC EWG EWQ EWJ EWU EWL EWZ EWW EWT EWY EWH EWS EWP EWI EZA TUR EWD EWN EWM THD INDA FXI".split()
FUNDS = COUNTRIES + "USO USL VIXY VIXM WTMF FMF DBMF MNA KRE KBE ITB XHB XOP IYR".split()

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True, type=Path)
    TD3.FUNDS = FUNDS
    TD3.funds(ap.parse_args().out)
