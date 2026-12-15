"""Build per-day US500 session data for the Strategy stress tester page.

Input : Exness MT5 M1 export (tab-separated, server clock = UTC, no DST).
Output: data/us500_meta.json  (one entry per full NY session day)
        data/us500_bars.bin   (Int32 little-endian, per day 390 bars x OHLC,
                               in 0.01-point units, 9:30-15:59 New York time)
Days kept: NY session has bars through 15:58 (Exness often skips 15:59) (drops US holidays and half days).
Missing minutes inside the session are filled with a flat bar at the last close.
Also us500_bars.b64.txt = the same bytes gzipped and base64-encoded (what the page loads).
Run: python3 -I build_data.py <csv> <outdir>
"""
import base64, gzip, json, sys
import numpy as np, pandas as pd

csv, out = sys.argv[1], sys.argv[2]
df = pd.read_csv(csv, sep="\t")
df.columns = [c.strip("<>").lower() for c in df.columns]
ts = pd.to_datetime(df["date"] + " " + df["time"], format="%Y.%m.%d %H:%M:%S").dt.tz_localize("UTC")
ny = ts.dt.tz_convert("America/New_York")
df["ny"] = ny
df["nyday"] = ny.dt.strftime("%Y-%m-%d")
df["mins"] = ny.dt.hour * 60 + ny.dt.minute
sess = df[(df.mins >= 570) & (df.mins < 960)]  # 9:30 .. 15:59
meta, blocks = [], []
for day, g in sess.groupby("nyday", sort=True):
    if g.mins.max() < 958 or g.mins.min() > 570 or len(g) < 350:
        continue  # half day / holiday / partial
    idx = g.mins.values - 570
    arr = np.full((390, 4), np.nan)
    arr[idx] = g[["open", "high", "low", "close"]].values
    filled = int(np.isnan(arr[:, 0]).sum())
    for i in range(390):
        if np.isnan(arr[i, 0]):
            c = arr[i - 1, 3]
            arr[i] = [c, c, c, c]
    blocks.append(np.round(arr * 100).astype(np.int32))
    wd = pd.Timestamp(day).weekday()
    meta.append({"d": day, "wd": int(wd), "fill": filled, "spr": int(g.spread.median())})
bars = np.stack(blocks)
bars.astype("<i4").tofile(f"{out}/us500_bars.bin")
# The artifact host can't serve .bin, so the page loads a gzip+base64 text copy.
open(f"{out}/us500_bars.b64.txt", "w").write(base64.b64encode(gzip.compress(bars.astype("<i4").tobytes(), 9)).decode())
json.dump({"symbol": "US500m", "source": csv.split("/")[-1], "start": "09:30", "bars": 390,
           "unit": 0.01, "days": meta}, open(f"{out}/us500_meta.json", "w"), separators=(",", ":"))
print(len(meta), "days", meta[0]["d"], meta[-1]["d"], "filled minutes total", sum(m["fill"] for m in meta))
