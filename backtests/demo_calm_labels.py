"""Write "calm", "middle" or "wild" next to each demo trade of the BTC trend bot. For our records only.

Plain English: when a demo trade opened, were Bitcoin's price swings small or large compared with the past year? The bot never sees
this label and no bet changes. Same label as backtests/btc_certainty_dial.py ("wildness"): the average 4-hour range of the last 14 days,
ranked in its own past 365 days. Lowest third = calm, highest third = wild. Only bars that closed before the trade's own 4-hour bar count.

Prices: Binance BTCUSDT 4-hour bars (public archive, one day behind). A trade that is too fresh stays "not yet".
The label idea was dropped (results/2026-12-25_Calm_2026_check.md). A table made here is information, not a verdict: using it
to change a bet needs a new plan with a pass bar first.

Usage:
  python backtests/demo_calm_labels.py --mt5-log BTCUSDm_2612100_trades.csv      (writes results/demo_calm_labels.json)
  python backtests/demo_calm_labels.py --check /folder/with/BTCUSDm_M1_csv       (do Binance and Exness prices give the same labels?)
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import hashlib
import io
import json
import re
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

import coin_data as D

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/demo_calm_labels.json"
START = "2026-12-22 14:07"        # real strategy started; earlier rows in the log are brake drills
DAY = 6                           # 4-hour bars in a day


def archive(kind, since):
    x = D.get(f"{D.BASE}?prefix=data/spot/{kind}/klines/BTCUSDT/4h/&marker=data/spot/{kind}/klines/BTCUSDT/4h/BTCUSDT-4h-{since}").decode()
    return re.findall(r"<Key>([^<]*\.zip)</Key>", x)


def read(key):
    raw = D.get(f"{D.BASE}/{key}")
    if hashlib.sha256(raw).hexdigest() != D.get(f"{D.BASE}/{key}.CHECKSUM").decode().split()[0]:
        raise ValueError(f"checksum mismatch {key}")
    z = zipfile.ZipFile(io.BytesIO(raw))
    a = pd.read_csv(z.open(z.namelist()[0]), header=None, usecols=[0, 2, 3, 4]).to_numpy(float)
    t = np.where(a[:, 0] > 1e14, a[:, 0] / 60_000_000, a[:, 0] / 60_000).astype(np.int64)
    return pd.DataFrame(a[:, 1:], index=t, columns=["h", "l", "c"])


def bars(first):
    """4-hour bars from about 13 months before the first trade until yesterday. Whole months, then single days."""
    keys = archive("monthly", (first - pd.DateOffset(months=14)).strftime("%Y-%m"))
    keys += archive("daily", re.search(r"4h-(\d{4}-\d\d)\.zip", keys[-1]).group(1) + "-31")
    with cf.ThreadPoolExecutor(8) as pool:
        df = pd.concat(pool.map(read, keys))
    return df[~df.index.duplicated()].sort_index()


def ranks(df):
    """0 = calmest of the past year, 1 = wildest. Index = open of the bar a trade enters in (minutes since 1970)."""
    pc = df.c.shift(1)
    tr = pd.concat([df.h - df.l, (df.h - pc).abs(), (df.l - pc).abs()], axis=1).max(axis=1) / df.c
    q = tr.rolling(14 * DAY).mean().rolling(365 * DAY, min_periods=60 * DAY).rank(pct=True)
    q.index = q.index + 240                                  # known once the bar has closed
    return q


def name(q):
    return "not yet" if pd.isna(q) else "calm" if q <= 1 / 3 else "middle" if q <= 2 / 3 else "wild"


def minutes(ts):
    return pd.DatetimeIndex(ts).values.astype("datetime64[m]").astype(np.int64)


def label(log, since):
    d = pd.read_csv(log)
    d["time"] = pd.to_datetime(d.time_server, format="%Y.%m.%d %H:%M:%S")
    first = d[(d.entry == "IN") & (d.time >= since)].sort_values("time").drop_duplicates("position_id")
    if first.empty:
        return []
    m = minutes(first.time)
    q = ranks(bars(first.time.min())).reindex(m - m % 240).to_numpy()
    out = d[d.entry == "OUT"].groupby("position_id")[["net", "risk_money"]].agg({"net": "sum", "risk_money": "max"})
    rows = []
    for (_, t), x in zip(first.iterrows(), q):
        o = out.loc[t.position_id] if t.position_id in out.index else None
        rows.append(dict(opened=str(t.time), side=t.direction, position=int(t.position_id), market=name(x),
                         rank=None if pd.isna(x) else round(float(x), 3),
                         r=round(float(o.net / o.risk_money), 2) if o is not None and o.risk_money > 0 else None))
    return rows


def check(folder):
    """Labels of the 2018-2025 backtest trades: Exness prices against Binance prices."""
    import niche_ideas_v1 as N
    import niche_lib as L
    B = N.h4_bars(L.load_m1("BTC", Path(folder) / N.FILES["BTC"]))
    ex = ranks(pd.DataFrame(dict(h=B["H"], l=B["L"], c=B["C"]), index=B["T"]))
    run = json.loads((ROOT / "results/runs/2026-12-15_BTC_TRENDH4_v1b.json").read_text())
    tr = next(v for v in run["variations"] if v["id"] == "n20_k4_sma200")["trades"]
    t = np.array([L.to_min(pd.Timestamp(x[0])) + x[2] for x in tr])
    t = t[t >= L.to_min("2019-06-01")]
    bi = ranks(bars(pd.Timestamp("2019-06-01")))
    a, b = ([name(x) for x in s.reindex(t).to_numpy()] for s in (ex, bi))
    same = sum(x == y for x, y in zip(a, b))
    flipped = sum({x, y} == {"calm", "wild"} for x, y in zip(a, b))
    print(f"{len(t)} backtest trades since June 2019: {same} get the same label ({same / len(t):.1%}), {flipped} flip between calm and wild, "
          f"{b.count('not yet')} have no Binance label")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mt5-log")
    ap.add_argument("--from", dest="since", default=START, help="server time; default = when the real strategy started")
    ap.add_argument("--check", metavar="FOLDER")
    ap.add_argument("--out", default=str(OUT))
    a = ap.parse_args()
    if a.check:
        return check(a.check)
    if not a.mt5_log:
        ap.error("give --mt5-log or --check")
    rows = label(a.mt5_log, pd.Timestamp(a.since))
    Path(a.out).write_text(json.dumps(dict(source="Binance BTCUSDT 4h", information_only=True, trades=rows), indent=1) + "\n")
    for x in rows:
        print(x)
    for k in ("calm", "middle", "wild", "not yet"):
        r = [x["r"] for x in rows if x["market"] == k and x["r"] is not None]
        n = sum(x["market"] == k for x in rows)
        print(f"{k}: {n} trades" + (f", {len(r)} closed, average {np.mean(r):+.2f}R" if r else ""))


if __name__ == "__main__":
    main()
