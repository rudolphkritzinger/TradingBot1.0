"""Why no team was locked in round 6. Old prices only. Information only.

Usage: python research/team_round6_details.py --data /tmp/s1 --coins /tmp/coins --exness /mnt/project-files
"""
import argparse
import sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backtests"))
import team_round3 as T  # noqa: E402
import team_round5 as V  # noqa: E402
import team_round6 as W  # noqa: E402

ap = argparse.ArgumentParser()
for name in ("data", "coins", "exness"):
    ap.add_argument(f"--{name}", type=Path, required=True)
a = ap.parse_args()
F = a.data / "practice"
earlier, five = V.before(a, F, T.START, T.CUT)
B = V.books(a, F, T.START, T.CUT)
D = W.run(B, earlier, five)[1]
b = B["main"]
bot, eth, btc = (b.curve((c,))[1] for c in ("BOT", "eth", "BTC"))
strong = D[D.group == 1]
print("Of the", len(strong), "strong teams, how many meet each rule:", dict(entries=int((strong.entries >= 50).sum()), neighbours=int((strong.near >= .5).sum()), enough_neighbours_and_entries_and_costs=int(strong.good.sum())))
print("With the ETH bot:", int(strong.team.map(lambda t: "eth" in t).sum()), "with the Bitcoin bot:", int(strong.team.map(lambda t: "bot" in t).sum()))
why = Counter()
print("The teams over the bar: growth, worst drop, moves with Bitcoin bot / ETH bot / holding Bitcoin, without its bot, most alike an earlier team, reshuffles")
for i in strong[strong.good].sort_values("mid", ascending=False).index:
    t = D.team[i]
    x = b.curve(t)[1]
    c = lambda y: np.corrcoef(x, y)[0, 1]  # noqa: E731
    w = W.without(b, t)
    p, alike = b.reshuffled(t), max(c(y) for _, y in earlier)
    bad = [n for n, q in dict(bot=c(bot) > .6, eth=c(eth) > .6, bitcoin=c(btc) > .6, alike=alike > .8, holding=w["growth_pct"] <= W.hold_at(b, w["drop_pct"]), half=w["growth_pct"] < .5 * D.growth[i], reshuffled=p < 80).items() if q]
    why.update(bad)
    print(f"{D.growth[i]:.1f}% {D['drop'][i]:.1f}% near {D.near[i]:.2f} | {c(bot):.2f} {c(eth):.2f} {c(btc):.2f} | {w['growth_pct']:.1f}% at {w['drop_pct']:.1f}% | {alike:.2f} | {p:.0f}% | {bad} {V.nice(t)}")
print("Rules missed:", dict(why))
