"""Hourly prices of Binance's staked ETH against plain ETH, for search round 57. Nothing after 2025.

BETH (2021 to 2023): one BETH is one staked ETH, and the reward was paid out beside it, so it is NOT in this price. WBETH (from May 2023): the reward is inside the price.
Usage:  python backtests/stake_data.py --out /tmp/stake
"""
import argparse
import csv
import io
import subprocess
import zipfile
from pathlib import Path

import numpy as np

BASE = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision/data/spot/monthly/klines"

ap = argparse.ArgumentParser()
ap.add_argument("--out", type=Path, required=True)
a = ap.parse_args()
a.out.mkdir(exist_ok=True, parents=True)
for s, first, last in (("BETHETH", "2021-01", "2023-10"), ("WBETHETH", "2023-05", "2025-12")):
    rows = []
    for y in range(2021, 2026):
        for m in range(1, 13):
            k = f"{y}-{m:02d}"
            if not first <= k <= last:
                continue
            z = subprocess.run(["curl", "-sf", "-m", "60", f"{BASE}/{s}/1h/{s}-1h-{k}.zip"], capture_output=True, check=True).stdout
            with zipfile.ZipFile(io.BytesIO(z)) as f:
                for x in csv.reader(io.TextIOWrapper(f.open(f.namelist()[0]))):
                    if x[0][0].isdigit():
                        rows.append((int(x[0][:10]), float(x[3]), float(x[4]), float(x[7])))      # hour, low, close, money traded in ETH
    r = np.array(rows)
    np.savez(a.out / f"{s}.npz", t=r[:, 0].astype(np.int64), low=r[:, 1], c=r[:, 2], money=r[:, 3])
    print(s, len(r), np.datetime64(int(r[0, 0]), "s"), np.datetime64(int(r[-1, 0]), "s"))
