"""Why stock trend v1 failed: the trades the 25-place accounts really took, against the whole list on the same days.

Usage: python research/stock_picker/stock_trend_v1_diagnosis.py CACHE.npz      (reads results already judged; no new setting)
"""
import sys
import numpy as np
import pandas as pd
from stock_trend_v1 import Data, account

DRAWS = 300


def taken(d, t, sig_n):
    rows = []
    for i in range(DRAWS):
        _, k, _, _ = account(d, t, sig_n, i)
        rows.append(pd.DataFrame({"day": t["day"][k], "gain": t["value"][k] / t["buy"][k] - 1, "atr": d.atr[t["stock"][k], t["day"][k]]}))
    f = pd.concat(rows, ignore_index=True)
    f["month"] = d.days[f.day].astype("datetime64[M]")
    f["year"] = d.years[f.day]
    return f


if __name__ == "__main__":
    d = Data(sys.argv[1])
    ok = d.versions["A"]
    real, pool = d.trades(ok & d.new_high), d.trades(ok)
    listed = pd.Series(pool["value"] / pool["buy"] - 1).groupby(pool["day"]).mean()
    w = real["n"][pool["day"]] / np.maximum(pool["n"][pool["day"]], 1)
    print(f"every signal, before costs: {np.mean(real['value'] / real['buy'] - 1):.2%}; whole list on the same days: {np.average(pool['value'] / pool['buy'] - 1, weights=w):.2%}")
    for name, t in (("new highs", real), ("random", pool)):
        f = taken(d, t, real["n"])
        f["list"] = listed.reindex(f.day).values
        crash = f.month.isin(np.array(["2020-03", "2020-04"], "datetime64[M]"))
        print(f"{name}: {len(f) / DRAWS:.0f} trades an account, gain {f.gain.mean():.2%} (list that day {f.list.mean():.2%}), daily range {f.atr.mean():.2%}")
        print(f"  bought March-April 2020: {crash.sum() / DRAWS:.1f} trades, gain {f.gain[crash].mean():.1%}; bought outside 2020: gain {f.gain[f.year != 2020].mean():.2%} (list {f.list[f.year != 2020].mean():.2%})")
