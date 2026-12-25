"""Why no team without the coin bots was locked in round 5. Old prices only. Information only.

Usage: python research/team_round5_details.py --data /tmp/s1 --coins /tmp/coins --exness /mnt/project-files
"""
import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backtests"))
import team_round3 as T  # noqa: E402
import team_round5 as V  # noqa: E402

ap = argparse.ArgumentParser()
for name in ("data", "coins", "exness"):
    ap.add_argument(f"--{name}", type=Path, required=True)
a = ap.parse_args()
F = a.data / "practice"
earlier, five = V.before(a, F, T.START, T.CUT)
B = V.books(a, F, T.START, T.CUT)
solo, D, locked, yard = V.search(B, earlier, five)
b = B["main"]
bot, btc = b.curve(("BOT",))[1], b.curve(("BTC",))[1]
D["ratio"] = D.growth / D.bot
print("Fastest teams: growth, drop, bot at the same drop, share of neighbours ahead of the bot, entries, beats the bot in reshuffles, moves with bot and with Bitcoin, years")
for i in D.sort_values("growth", ascending=False).head(5).index:
    t = D.team[i]
    x, y = b.curve(t)
    s = {frozenset(q): k for k, q in enumerate(D.team)}
    q = [s[z] for z in ([frozenset(t) - {m} for m in t] + [frozenset(t) | {m} for m in V.OLD + V.NEW if m not in t] + [(frozenset(t) - {m}) | {n} for m in t for n in V.OLD + V.NEW if n not in t]) if z in s]
    print(f"{D.growth[i]:.1f}% {D['drop'][i]:.1f}% bot {D.bot[i]:.1f}% near {(D.ratio[q] > 1).mean():.2f} entries {D.entries[i]:.0f} reshuffled {b.reshuffled(t):.0f}% bot {np.corrcoef(y, bot)[0, 1]:.2f} Bitcoin {np.corrcoef(y, btc)[0, 1]:.2f} {x['years']} {V.nice(t)}")
have = lambda m: D.team.map(lambda t: m in t)  # noqa: E731
print("Fastest team with and without each player:", {V.NAMES[m]: (round(D.growth[have(m)].max(), 1), round(D.growth[~have(m)].max(), 1)) for m in V.OLD + V.NEW if have(m).any()})
print("Fastest team without fees and without coins:", round(D.growth[~have("carry") & ~have("altfees") & ~have("coinhold")].max(), 1))
print("Median growth of the 187 teams above 20%:", round(D.growth[D.growth >= 20].median(), 1), "median ratio to the bot", round(D.ratio[D.growth >= 20].median(), 2))
