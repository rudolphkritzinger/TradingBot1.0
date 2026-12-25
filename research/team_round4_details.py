"""Extra looks at the teams that passed round 4. Information only: nothing here picks a team.

Plain English: how alike the teams are, and what is left if the coin bots earn only half of what they did.
Usage: python research/team_round4_details.py --data /tmp/s1 --coins /tmp/coins --exness /mnt/project-files
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backtests"))
import team_round3 as T  # noqa: E402
import team_round4 as U  # noqa: E402

ap = argparse.ArgumentParser()
for name in ("data", "coins", "exness"):
    ap.add_argument(f"--{name}", type=Path, required=True)
a = ap.parse_args()
passed = [tuple(r["team"]) for r in json.loads(U.CHECKED.read_text())["rows"] if r["passed"]]
found = json.loads(U.FOUND.read_text())
B = U.Book(a, a.data / "sealed", T.CUT, T.END)
lines = [B.line(t)[1] for t in passed] + [B.line(("BOT",))[1], B.line(("BTC",))[1]]
print("How alike in 2023 to 2025 (1 = identical); the last two are the Bitcoin bot and holding Bitcoin")
for t, row in zip([U.nice(t) for t in passed] + ["Bitcoin bot", "holding Bitcoin"], np.corrcoef(lines).round(2)):
    print(" ", row, t)


def weaker(days, R, share):
    """Coin bots keep every up and down but earn only `share` of their average gain."""
    R = R.copy()
    for m in ("bot", "eth"):
        k = R[m] != 0
        R.loc[k, m] -= (1 - share) * R.loc[k, m].mean()
    return R


for share in (.5, 0):
    W = U.Book(a, a.data / "sealed", T.CUT, T.END, fake=lambda d, R: weaker(d, R, share))
    print(f"Growth at a 20% drop, 2023 to 2025, if the coin bots earned {100 * share:.0f}% of what they did:", dict(zip([U.nice(t) for t in passed] + ["Bitcoin bot"], W.growth(passed + [("BOT",)]).round(1).tolist())))
nofee = [x for x in found["teams"] if "carry" not in x[0].split("+") and "altfees" not in x[0].split("+")]
print(f"Old prices, teams without any funding fees: {len(nofee)}, over the bar {sum(x[-1] for x in nofee)}. Best five:", nofee[:5])
print("Old prices, teams without either coin bot, over the bar:", sum(x[-1] for x in found["teams"] if not {"bot", "eth"} & set(x[0].split("+"))), "of", sum(1 for x in found["teams"] if not {"bot", "eth"} & set(x[0].split("+"))))
