"""Scorecard of the search method itself. Plan and meaning: docs/search-scorecard.md

Plain English: this doesn't score a trading idea. It scores the way we look for them, on what happened after the look: how much of a locked team's old score was left on
years it had never seen, and how close it came to the bar. Only first checks on unseen years count.

One score for a team = what it reached divided by what the bar asked, in the unit of that round's own bar:
  lead: growth at the same worst drop / (1.1 x the better of the Bitcoin bot and holding)      pay: gain for the risk / 0.7      pf: (profit factor - 1) / 0.2
"Kept" = score on the check / score on old prices, both measured the same way.

Usage:  python backtests/search_score.py
"""
import json
from pathlib import Path

import numpy as np

R = Path(__file__).resolve().parents[1] / "results"
OUT = R / "2026-12-26_Search_Scorecard.json"
# sources of return the rounds tried: one word per round, so that ten versions of one thing count once
SOURCES = {1: "mixed old ideas", 2: "coins follow late", 3: "team", 4: "team", 5: "US funds", 6: "team", 7: "US funds", 8: "company groups", 9: "selling insurance", 10: "strongest funds", 11: "US stocks against each other",
           12: "new coins", 13: "team", 14: "raw materials and currencies", 15: "coin trends", 16: "selling insurance", 17: "buying insurance", 18: "company news", 19: "spot against future", 20: "company events", 21: "countries against each other",
           22: "two prices, same thing", 23: "coin order flow", 24: "bond auctions", 25: "who holds what", 26: "delivery months", 27: "linked raw materials", 28: "paid for waiting", 29: "Bitcoin timing from outside", 30: "forced rebalancing",
           31: "closed-end funds", 32: "blank-cheque companies", 33: "preferred shares", 34: "team", 35: "prediction market", 36: "prediction market", 37: "leveraged fund pairs", 38: "busy stocks", 39: "seasons", 40: "economic news", 41: "company groups",
           42: "Bitcoin timing from outside", 43: "lending", 44: "Bitcoin within a day", 45: "coin trends", 46: "sleeping markets"}


def load(n, kind):
    f = sorted(R.glob(f"*_Search_Round{n}_{kind}.json"))
    return json.loads(f[0].read_text()) if f else None


def rows():
    out = []

    def add(n, team, unit, old, new, passed):
        out.append(dict(round=n, team=team, unit=unit, old=float(old), check=float(new), kept_pct=100 * float(new / old), passed=bool(passed)))

    lead = lambda g, *y: g / (1.1 * max(y))  # noqa: E731
    p, c = load(2, "practice"), load(2, "check")["results"][0]
    add(2, c["name"], "pf", (1.19 - 1) / .2, (c["pf"] - 1) / .2, False)       # 1.19: results/2026-12-25_Search_Round2.md, step 1
    p3, c3 = load(3, "practice"), load(3, "check")["rows"][0]
    p3 = next(r for r in p3["rows"] if r["version"] == "team / all five / equal risk")
    add(3, "team of five", "lead", lead(p3["growth_pct"], p3["bot"]["main"], *p3["hold"].values()), lead(c3["growth_pct"], c3["bot"]["main"], *c3["hold"].values()), True)
    P4, C4 = load(4, "practice"), load(4, "check")
    y, z = P4["yardsticks"]["main"], C4["yardsticks"]["main"]
    for q in P4["locked"]:
        r = next(r for r in C4["rows"] if r["team"] == q["team"])
        add(4, "+".join(q["team"]), "lead", lead(q["growth_pct"], *y.values()), lead(r["growth_pct"], *z.values()), r["passed"])
    for n in (6, 7):
        P, C = load(n, "practice"), load(n, "check")
        for r in C["rows"]:
            q = next(q for q in P["locked"] if q["team"] == r["team"])
            add(n, "+".join(r["team"]), "lead", lead(q["growth_pct"], q["bot"], q["hold"]), lead(r["growth_pct"], r["bot"], r["hold"]), r["passed"])
    for n, old, new in ((8, "risk_pay", "risk_pay"), (12, "risk_pay", "risk_pay"), (14, "pay", "pay"), (15, "risk_pay", "risk_pay"), (24, "pay", "pay"), (28, "pay", "pay"), (39, "pay", "pay")):
        P, C = load(n, "practice"), load(n, "check")
        for r in C["rows"]:
            q = next(q for q in P["locked"] if q["team"] == r["team"])
            add(n, "+".join(r["team"]), "pay", q[old] / .7, r[new] / .7, r["passed"])
    f = json.loads((R / "2026-12-25_Fee_Gap_v2_check.json").read_text())["rows"][0]
    add(22, "fee gap, refined", "pay", 2.58 / .7, f["risk_pay"] / .7, False)     # 2.58: results/2026-12-25_Search_Round22.md
    for n in (29, 42):                                                # Bitcoin timing: compared with holding Bitcoin, the weaker old stretch
        P, C = load(n, "practice"), load(n, "check")
        for r in C["rows"]:
            q = next(q for q in P["locked"] if q["team"] == r["team"])
            add(n, "+".join(r["team"]), "lead", min(lead(q[k]["growth"], q[k]["hold"]) for k in ("first", "second")), lead(r["growth"], r["hold"]), r["passed"])
    P, C = load(45, "practice"), load(45, "check")
    for r in C["rows"]:
        q = next(q for q in P["locked"] if q["team"] == r["team"])
        add(45, "+".join(r["team"]), "pay", q["weakest"] / .7, r["pay"] / .7, r["passed"])
    j = json.loads((R / "2026-12-26_January_funds_check.json").read_text())["row"]
    add("January", "all small funds in January", "pay", .90 / .7, j["pay"] / .7, False)      # 0.90: results/2026-12-26_January_funds.md
    return out


def summary(x, label):
    k, c = np.array([r["kept_pct"] for r in x]), np.array([r["check"] for r in x])
    by = {}
    for r in x:
        by.setdefault(r["round"], []).append(r)
    one = np.array([np.median([r["kept_pct"] for r in v]) for v in by.values()])      # teams of one round are alike, so a round counts once
    rng = np.random.default_rng(1)
    spread = np.percentile([np.median(rng.choice(one, len(one))) for _ in range(5000)], [5, 95])
    close = np.array([np.median([100 * min(max(r["check"], 0), 1) for r in v]) for v in by.values()])
    s = dict(teams=len(x), rounds_with_a_check=len(by), passed=int(sum(r["passed"] for r in x)), rounds_with_a_pass=int(sum(any(r["passed"] for r in v) for v in by.values())), kept_median_pct=float(np.median(one)), kept_range=[float(v) for v in spread], bar_reached_pct=float(np.median(close)), still_positive=int((c > 0).sum()))
    print(label, {a: (round(b, 1) if isinstance(b, float) else b) for a, b in s.items()})
    return s


def main():
    x = rows()
    for r in x:
        print(f"{str(r['round']):8s}{r['team'][:52]:54s}{r['unit']:5s} old {r['old']:.2f}  check {r['check']:.2f}  kept {r['kept_pct']:.0f}%", "PASS" if r["passed"] else "")
    early = [r for r in x if r["round"] in (2, 3, 4, 6, 7, 8, 12, 14, 15)]
    late = [r for r in x if r not in early]
    s = dict(all=summary(x, "all"), rounds_1_to_15=summary(early, "rounds 1-15"), rounds_16_to_46=summary(late, "rounds 16-46"))
    n = [v for v in SOURCES.values() if v != "team"]
    s["sources"] = dict(rounds=len(SOURCES), different=len(set(n)), names=sorted(set(n)))
    print("sources", len(set(n)), "of", len(SOURCES), "rounds")
    OUT.write_text(json.dumps(dict(summary=s, checks=x), indent=1) + "\n")


if __name__ == "__main__":
    main()
