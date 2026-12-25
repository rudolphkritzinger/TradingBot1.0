"""Search round 6: bigger teams in which a coin bot is one voice of many. Plan: results/plans/2026-12-25_Search_Round6_plan.md

Plain English: exactly one coin bot (Bitcoin or ETH) joins 3 to 6 other players. The team may not move closely with either bot, and it must still be decent when the
bot is taken out. Everything else is round 5's machinery.

Usage:  python backtests/team_round6.py --data /tmp/s1 --coins /tmp/coins --exness /mnt/project-files --search | --luck 0 40 | --check
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

import team_round3 as T
import team_round5 as V

RESULTS = Path(__file__).resolve().parents[1] / "results"
FOUND, CHECKED = RESULTS / "2026-12-25_Search_Round6_practice.json", RESULTS / "2026-12-25_Search_Round6_check.json"
BOTS, LEAN, LEFT = ("bot", "eth"), .60, .45                        # LEFT was .50 in the plan; Rudolph let the near miss (47%) through on 25 December, before its check
PLAYERS = list(BOTS) + V.OLD + V.NEW


def fits(t):
    return len(set(t) & set(BOTS)) == 1 and len(set(t) & set(V.NEW)) >= 2


def without(b, t):
    return b.curve(tuple(m for m in t if m not in BOTS))[0]


def hold_at(b, drop):
    return max(b.curve((c,), max(drop, .01) / 100)[0]["growth_pct"] for c in ("BTC", "QQQ"))


def stands_alone(b, t, line):
    """Little lean on the ETH bot either, and without its bot the team beats holding and keeps half its growth."""
    if np.corrcoef(line, b.curve(("eth",))[1])[0, 1] > LEAN:
        return False
    x = without(b, t)
    return x["growth_pct"] > hold_at(b, x["drop_pct"]) and x["growth_pct"] >= LEFT * b.curve(t)[0]["growth_pct"]


def run(B, earlier, five):
    return V.search(B, earlier, five, players=PLAYERS, sizes=range(4, 8), fits=fits, lean=LEAN, groups=(1,), also=stands_alone)


def tell(b, t, r):
    x = without(b, t)
    line = b.curve(t)[1]
    return dict(without_bot=x["growth_pct"], without_bot_drop=x["drop_pct"], with_eth_bot=np.corrcoef(line, b.curve(("eth",))[1])[0, 1])


def main():
    ap = argparse.ArgumentParser()
    for k in ("data", "coins", "exness"):
        ap.add_argument(f"--{k}", type=Path, required=True)
    for k in ("search", "check"):
        ap.add_argument(f"--{k}", action="store_true")
    ap.add_argument("--luck", type=int, nargs=2)
    a = ap.parse_args()
    if a.search:
        F = a.data / "practice"
        earlier, five = V.before(a, F, T.START, T.CUT)
        B = V.books(a, F, T.START, T.CUT)
        solo, D, locked, yard = run(B, earlier, five)
        b = B["main"]
        print(f"{len(D)} teams; as strong as the first team: {int((D.group == 1).sum())}; over the bar before the rules on leaning, difference and reshuffles: {int((D.good & (D.group == 1)).sum())}; fastest {D.growth.max():.1f}%")
        for x in locked:
            t = tuple(x["team"])
            d = D[D.team == t].iloc[0]
            x.update(b.curve(t)[0], bot=d.bot, hold=d.hold, double=d.double, half_fee=d.half_fee, near=d.near, entries=d.entries, **tell(b, t, None))
            print("LOCKED", x["name"], {k: (round(float(v), 2) if isinstance(v, (float, np.floating)) else v) for k, v in x.items() if k not in ("team", "name", "group")})
        top = D.sort_values("growth", ascending=False).head(300)
        FOUND.write_text(json.dumps(dict(plan="results/plans/2026-12-25_Search_Round6_plan.md", years=f"{T.START} to 2022", team_of_five=five, teams=len(D), as_strong=int((D.group == 1).sum()), over_the_bar=int((D.good & (D.group == 1)).sum()), locked=locked,
                                         fastest_300=[["+".join(t), round(g, 1), round(q, 1), round(h, 1), round(e), bool(k)] for t, g, q, h, e, k in zip(top.team, top.growth, top["drop"], top.bot, top.entries, top.good)]), indent=1, default=float) + "\n")
    if a.luck:
        V.luck(a, range(*a.luck), run, PLAYERS)
    if a.check:
        check(a)


def check(a):
    if CHECKED.exists():
        raise SystemExit("The kept-aside years were already opened. No second look.")
    F = a.data / "sealed"
    five = V.before(a, F, T.CUT, T.END)[1]
    B, old = V.books(a, F, T.CUT, T.END), V.books(a, F, T.START, T.CUT)["main"]
    b, rows = B["main"], []
    yard, bot = {k: x.yardsticks() for k, x in B.items()}, b.curve(("BOT",))[1]
    at = lambda k, d: float(np.interp(d, V.GRID, yard[k]["bot"]))  # noqa: E731
    for x in json.loads(FOUND.read_text())["locked"]:
        t = tuple(x["team"])
        r, line = b.curve(t)
        g = {k: B[k].growth([t])[0] for k in ("double", "half_fee")}
        p, more, lean = b.reshuffled(t), tell(b, t, None), np.corrcoef(line, bot)[0, 1]
        hold = hold_at(b, r["drop_pct"])
        ok = dict(better_than_bot=r["growth_pct"] >= 1.1 * at("main", r["drop_pct"]), better_than_holding=r["growth_pct"] > hold, double_costs=g["double"][0] > at("double", g["double"][1]), half_the_fee=g["half_fee"][0] > at("half_fee", g["half_fee"][1]),
                  reshuffled=p >= 90, all_years=min(r["years"].values()) > 0, leans_little=max(lean, more["with_eth_bot"]) <= LEAN, good_without_bot=more["without_bot"] > hold_at(b, more["without_bot_drop"]))
        ok = {k: bool(v) for k, v in ok.items()}
        rows.append(dict(name=x["name"], team=x["team"], **r, bot=at("main", r["drop_pct"]), hold=hold, double=g["double"][0], half_fee=g["half_fee"][0], reshuffled=p, with_bot=lean, **more, size_fixed_before=V.fixed_size(b, old, t, x["drop_pct"]), checks=ok,
                         passed=all(ok.values()), as_good_as_five=bool(r["growth_pct"] >= .9 * five)))
        print("PASS" if all(ok.values()) else "miss", {k: (round(float(v), 2) if isinstance(v, (float, np.floating)) else v) for k, v in rows[-1].items() if k not in ("team", "checks")}, [k for k, v in ok.items() if not v])
    print("team of five in these years:", round(five, 1))
    CHECKED.write_text(json.dumps(dict(years="2023 to 2025", opened="2026-12-25", team_of_five=five, rows=rows), indent=1, default=float) + "\n")


if __name__ == "__main__":
    main()
