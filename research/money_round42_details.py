"""More about the locked team of search round 42, looked at after its check (decides nothing).

Usage:  python research/money_round42_details.py /tmp/econ /tmp/chain/bs.zip /tmp/s1/bot_1.npz
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backtests"))
import money_round42 as R  # noqa: E402

C, (folder, bitstamp, bot) = R.C, sys.argv[1:]
price, D = R.load(Path(folder), bitstamp, C.NEW[1])
for name, span in (("2013 to March 2018", C.FIRST), ("April 2018 to 2022", C.SECOND), ("2023 to 2025", C.NEW)):
    B = C.Book(price, D, span)
    main = [("dollar", 90), ("calm", 365)]
    pos = B.team(main)
    later = np.roll(pos, 1)
    later[0] = pos[0]
    print(name, "| team %.1f%% (%.2f), one day later %.1f%% (%.2f), holding %.1f%% (%.2f)" % (*[f(B.earn(p)) if f is C.pay else f(B.earn(p))[0] for p in (pos, later) for f in (C.fit, C.pay)], C.fit(B.x)[0], C.pay(B.x)),
          "|", {f"{p} {n}": round(C.pay(B.earn(B.pos[p, n])), 2) for p, n in B.pos}, "| owned %.0f%%" % (100 * pos.mean()))
    if span != C.FIRST:
        z = np.load(bot)
        b = pd.Series(z["v"], z["d"]).groupby(level=0).last()
        b.index = pd.to_datetime(b.index, unit="D")
        i = B.days >= "2018-07-01"
        b, x = b.reindex(B.days).ffill().pct_change().fillna(0).to_numpy()[i], B.earn(pos)[i]
        both = b / b.std() + x / x.std()
        print("   beside the Bitcoin bot: bot %.2f, team %.2f, half risk each %.2f; growth at a 20%% drop: bot %.1f%%, together %.1f%%; alike %.2f" % (C.pay(b), C.pay(x), C.pay(both), C.fit(b)[0], C.fit(both * b.std() / 2)[0], np.corrcoef(b, x)[0, 1]))
        h = B.x[i]
        both = b / b.std() + h / h.std()
        print("   the same with simply holding Bitcoin beside the bot: %.2f, %.1f%%, alike %.2f" % (C.pay(both), C.fit(both * b.std() / 2)[0], np.corrcoef(b, h)[0, 1]))
