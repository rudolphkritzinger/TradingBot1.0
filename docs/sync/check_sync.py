"""Check that the project doc, STATUS.md, the project map, the results files, the dashboard and the bot's
settings files all say the same thing. Prints every mismatch and exits with an error if there is one.

    python docs/sync/check_sync.py                       compare everything in the repo
    python docs/sync/check_sync.py --doc export.md       first refresh the repo's copy of the project doc
    python docs/sync/check_sync.py --live-map SHA        also compare the live map's data.json (sha256)
    python docs/sync/check_sync.py --live-dashboard SHA  also compare the live dashboard's index.html (sha256)
    python docs/sync/check_sync.py --reviewed            accept changed log rows after updating their map entries

The project doc lives outside the repo, so this compares against the copy in project-doc-copy.md. The copy is only
as fresh as the last --doc run. Steps: docs/sync/README.md.
"""
import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
COPY = HERE / "project-doc-copy.md"
LOG = HERE / "doc_log.json"
BANNER = "<!-- COPY of the project doc, for checking only. Never edit this file: change the doc, then run check_sync.py --doc. -->\n"

# rule in the doc's Risk limits table -> (pattern for its number, input name in the .set files)
RISK = {
    "Risk per trade": [(r"([\d.]+)%", "InpRiskPerTradePct")],
    "Daily loss cap": [(r"([\d.]+)%", "InpDailyLossCapPct")],
    "Weekly loss cap": [(r"([\d.]+)%", "InpWeeklyLossCapPct")],
    "Kill switch": [(r"([\d.]+)%", "InpKillSwitchDDPct")],
    "Losing streak": [(r"(\d+) losses", "InpMaxLossStreak")],
    "Open trades": [(r"(\d+) per market", "InpMaxTradesPerSymbol"), (r"(\d+) in total", "InpMaxTradesTotal")],
    "New trades per day": [(r"(\d+) per market", "InpMaxNewTradesPerDay")],
    "Exposure and leverage": [(r"([\d.]+)x", "InpMaxExposureX"), (r"1:(\d+)", "InpMaxLeverage")],
    "Spread filter": [(r"([\d.]+)x", "InpMaxSpreadMult")],
    "Rollover": [(r"(\d+) min before", "InpFlatBeforeRolloverMin")],
    "News pause": [(r"(\d+) min before", "InpUSNewsPauseMin")],
}
# frozen BTC rules in the doc's Step 5 table -> settings in BTC_trend.set, ETH_trend.set and TeamC.set
SPEC = {
    "Direction": [(r"(\d+)-bar average", "InpTrendSMABars")],
    "Entry": [(r"previous (\d+) bars", "InpTrendLookbackBars")],
    "First stop": [(r"([\d.]+) x ATR", "InpTrendInitStopATR"), (r"previous (\d+) bars", "InpTrendATRBars")],
    "Trailing stop": [(r"minus ([\d.]+) x ATR", "InpTrendTrailATR")],
    "No entry": [(r"(\d+):00 UTC", "InpTrendNoEntryHourUTC")],
}
problems = []


def bad(text):
    problems.append(text)


def profiles():
    """Balanced, Bold, Extra Bold and Extreme may differ from BTC_trend.set only in the 4 risk numbers, and those must match the report."""
    read = lambda f: dict(re.findall(r"^(Inp\w+)=(.*)$", (ROOT / "config/profiles" / f).read_text(encoding="utf-8"), re.M))
    chosen = json.loads((ROOT / "results/2026-12-24_BTC_risk_profiles.json").read_text(encoding="utf-8"))["chosen"]
    sweep = json.loads((ROOT / "results/2026-12-24_BTC_risk_limits_sweep.json").read_text(encoding="utf-8"))
    chosen["Extreme"] = next(x for x in sweep["with_brakes"] if [x["risk"], x["limit"]] == sweep["highest_unbroken"])
    names = dict(risk="InpRiskPerTradePct", day="InpDailyLossCapPct", week="InpWeeklyLossCapPct", kill="InpKillSwitchDDPct")
    safe = read("BTC_trend.set")
    for who, file in (("Safe", "BTC_trend.set"), ("Balanced", "BTC_trend_balanced.set"), ("Bold", "BTC_trend_bold.set"),
                      ("Extra Bold", "BTC_trend_extra_bold.set"), ("Extreme", "BTC_trend_extreme.set")):
        got = read(file)
        for key, name in names.items():
            if float(got.get(name, "nan")) != chosen[who][key]:
                bad(f"{file}: {name} is {got.get(name)}, the risk profile report says {chosen[who][key]}")
        for name in sorted(set(safe) | set(got)):
            if name not in names.values() and safe.get(name) != got.get(name):
                bad(f"{file}: {name} is {got.get(name)}, BTC_trend.set says {safe.get(name)}")


def plain(text):
    """Markdown to bare words, so formatting never counts as a difference."""
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"\\(.)", r"\1", text).replace("’", "'").replace("**", "").replace("`", "")
    return re.sub(r"\s+", " ", text).strip()


def section(text, heading, where):
    m = re.search(rf"^(#+) {re.escape(heading)}[^\n]*\n", text, re.M)
    if not m:
        bad(f"{where}: no section '{heading}'")
        return ""
    end = re.search(rf"^#{{1,{len(m.group(1))}}} ", text[m.end():], re.M)
    return text[m.end():m.end() + end.start()] if end else text[m.end():]


def table(text):
    rows = [[plain(c) for c in re.split(r"(?<!\\)\|", line.strip())[1:-1]]
            for line in text.splitlines() if line.startswith("|")]
    return [r for r in rows if not all(re.fullmatch(r":?-+:?", c) for c in r)][1:]


def settings(path):
    return dict(re.findall(r"^(Inp\w+)=(\S+)", path.read_text(encoding="utf-8"), re.M))


def sha(data):
    return hashlib.sha256(data).hexdigest()


def compare_rules(rows, rules, files, what):
    found = {r[0]: r[1] for r in rows}
    for rule, checks in rules.items():
        for pattern, name in checks:
            m = re.search(pattern, found.get(rule, ""))
            if not m:
                bad(f"doc, {what}: can't read '{rule}' any more (looked for {pattern})")
                continue
            for path in files:
                value = settings(path).get(name)
                if value is None or float(value) != float(m.group(1)):
                    bad(f"{what}, {rule}: doc says {m.group(1)}, {path.name} says {name}={value}")


def steps(doc, status):
    """Where each strategy stands: doc roadmap and strategy table against STATUS.md section 1."""
    now = {}
    for r in table(section(status, "1. ", "STATUS.md").split("###")[0]):
        n = re.search(r"\d+", r[1])
        now[r[0].split(" (")[0]] = (int(n.group()) if n else None, "stopped" in r[1].lower())
    here = re.search(r"You are here: step (\d+)", doc)
    marked = [r[0] for r in table(section(doc, "Roadmap", "doc").split("###")[0]) if "YOU ARE HERE" in r[3]]
    btc = now.pop("BTC H4 trend breakout", (None,))[0]
    if not here or int(here.group(1)) != btc or marked != [str(btc)]:
        bad(f"BTC bot step: STATUS.md says {btc}, the doc's 'You are here' says {here and here.group(1)}, its roadmap marks {marked}")
    in_doc = {}
    for r in table(section(doc, "Other strategies", "doc")):
        n = re.search(r"step (\d+)", r[1], re.I)
        in_doc[r[0].split(" (")[0]] = (int(n.group(1)) if n else None, "stopped" in r[1].lower())
    for name in sorted(set(now) | set(in_doc)):
        if now.get(name) != in_doc.get(name):
            bad(f"strategy '{name}': (step, stopped) is {now.get(name)} in STATUS.md and {in_doc.get(name)} in the doc")


def grades(status):
    """The number of ideas per grade: STATUS.md section 1b (plus the bot on demo) against the sentence in section 4."""
    got = [r[2] for r in table(section(status, "1b. ", "STATUS.md"))]
    bot = re.search(r"on demo, grade (\w+)", status)
    if bot:
        got.append(bot.group(1))
    m = re.search(r"All past tests: (\d+) Candidate, (\d+) Potential,\s+(\d+) Drop", status)
    count = tuple(str(got.count(g)) for g in ("Candidate", "Potential", "Drop"))
    if not m or m.groups() != count:
        bad(f"grades: STATUS.md section 1b and the bot give {count} (Candidate, Potential, Drop), section 4 says {m and m.groups()}")


def todo(doc, status):
    mine = re.search(r"\*\*Rudolph\*\*\n(.*?)(?=\n\n|\Z)", section(status, "6. ", "STATUS.md"), re.S)
    a = {plain(x).rstrip(".").lower() for x in re.findall(r"^\d+\. (.*(?:\n {2,}.*)*)", mine.group(1) if mine else "", re.M)}
    b = {plain(x).rstrip(".").lower() for x in re.findall(r"^- \[ \] Rudolph: (.*)", section(doc, "To do now", "doc"), re.M)}
    for x in sorted(a - b):
        bad(f"to-do in STATUS.md but not in the doc: {x}")
    for x in sorted(b - a):
        bad(f"to-do in the doc but not in STATUS.md: {x}")


def pass_bar(doc, status):
    a = {r[0]: r[1:3] for r in table(section(status, "3b. ", "STATUS.md"))}
    b = {r[0]: r[1:3] for r in table(section(doc, "Demo pass bar", "doc"))}
    for grade in ("Green", "Amber", "Red"):
        x, y = ([re.findall(r"-?\d+\.\d+", re.sub(r"\(.*?\)", "", c)) for c in t.get(grade, [])] for t in (a, b))
        if not x or x != y:
            bad(f"demo pass bar, {grade}: STATUS.md has {x}, the doc has {y}")


def tries(doc, status):
    """Count the settings in results/runs and compare with every place that quotes the count."""
    notes = json.loads((ROOT / "results/dashboard/notes.json").read_text(encoding="utf-8"))
    count = tests = 0
    for f in sorted((ROOT / "results/runs").glob("*.json")):
        run, note = json.loads(f.read_text(encoding="utf-8")), notes["tests"].get(f.stem)
        if note is None:
            bad(f"dashboard: no line in notes.json for {f.name}")
        elif not note.get("recheck_of"):
            count += len(run["variations"]) - note.get("combined", 0)
            tests += 1
    m = re.search(r"\*\*(\d+) settings tried\*\* across (\d+) tests", status)
    if not m or (int(m.group(1)), int(m.group(2))) != (count, tests):
        bad(f"tries: results/runs holds {count} settings in {tests} tests, STATUS.md says {m and m.groups()}")
    last = re.search(r"Tries so far: (\d+)", section(doc, "Results log", "doc"))
    if not last or int(last.group(1)) != count:
        bad(f"tries: results/runs holds {count}, the newest count in the doc's results log is {last and last.group(1)}")
    step, here = re.search(r"Step (\d+)", notes["candidate"]["next"]), re.search(r"You are here: step (\d+)", doc)
    if not step or not here or step.group(1) != here.group(1):
        bad(f"dashboard: notes.json puts the candidate at step {step and step.group(1)}, the doc at {here and here.group(1)}")


def logs(doc, reviewed):
    """Every row of the doc's decision log and results log must be on the map, and unchanged since it was put there."""
    data = json.loads(LOG.read_text(encoding="utf-8"))
    entries = {i["id"]: i for i in json.loads((ROOT / "docs/project-map/map.json").read_text(encoding="utf-8"))["items"]}
    used, on_map = set(), set()
    for name in ("Decision log", "Results log"):
        for r in table(section(doc, name, "doc")):
            row, print_ = f"{r[0]} | {r[1]}", sha(" | ".join(r).encode())[:12]
            hits = [k for k in data["rows"] if row.startswith(k)]
            if len(hits) != 1:
                bad(f"doc, {name}: {'not linked to the map' if not hits else 'matches more than one line in doc_log.json'}: {row[:90]}")
                continue
            line = data["rows"][hits[0]]
            used.add(hits[0])
            on_map.update(line["map"])
            for i in line["map"]:
                if i not in entries:
                    bad(f"doc_log.json: no map entry called {i}")
            if reviewed:
                line["seen"] = print_
            elif line.get("seen") != print_:
                bad(f"doc, {name}: this row is new or changed, check map entry {', '.join(line['map'])}, then run --reviewed: {row[:90]}")
    for k in data["rows"]:
        if k not in used:
            bad(f"doc_log.json lists a row the doc no longer has: {k}")
    for i in entries.values():
        if i["type"] in ("decision", "result") and i["id"] not in on_map | set(data["elsewhere"]):
            bad(f"map entry {i['id']} is a {i['type']} but no row in the doc's logs covers it")
    if reviewed:
        LOG.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def built_pages(args):
    build, out = ROOT / "docs/project-map/build_map.py", ROOT / "docs/project-map/data.json"
    before = out.read_bytes()
    run = subprocess.run([sys.executable, str(build)], capture_output=True, text=True)
    if run.returncode:
        bad(run.stderr.strip())
    elif out.read_bytes() != before:
        bad("map: data.json was out of date; it has been rebuilt, so commit it and update the live map")
    if args.live_map and args.live_map != sha(out.read_bytes()):
        bad("live map: its data.json is not the one in the repo, update the page")
    if args.live_dashboard:
        run = subprocess.run([sys.executable, str(ROOT / "results/dashboard/build_dashboard.py")], capture_output=True, text=True)
        page = ROOT / "results/dashboard/index.html"
        if run.returncode or args.live_dashboard != sha(page.read_bytes()):
            bad("live dashboard: not the page the repo builds, update it " + run.stderr.strip()[-200:])


def main():
    p = argparse.ArgumentParser(description="Check that every project source agrees.")
    p.add_argument("--doc", type=Path, help="fresh markdown export of the project doc")
    p.add_argument("--live-map")
    p.add_argument("--live-dashboard")
    p.add_argument("--reviewed", action="store_true")
    args = p.parse_args()
    if args.doc:
        text = args.doc.read_text(encoding="utf-8").replace("\r\n", "\n")
        if "## Decision log" not in text or "## Results log" not in text:
            sys.exit("That file doesn't look like the project doc (no decision or results log). Nothing changed.")
        COPY.write_text(BANNER + text.rstrip("\n") + "\n", encoding="utf-8")
    doc, status = COPY.read_text(encoding="utf-8"), (ROOT / "STATUS.md").read_text(encoding="utf-8")
    sets = [ROOT / "config/profiles" / f for f in ("BTC_trend.set", "ETH_trend.set", "US500_risk.set")]
    team = ROOT / "config/profiles/TeamC.set"
    steps(plain_lines(doc), status)
    grades(status)
    todo(doc, status)
    pass_bar(doc, status)
    tries(plain_lines(doc), status)
    compare_rules(table(section(doc, "Risk limits", "doc")), RISK, [*sets, team], "risk limits")
    compare_rules(table(section(doc, "BTC 4-hour trend breakout", "doc")), SPEC, [*sets[:2], team], "BTC rules (ETH and team C use the same)")
    profiles()
    logs(doc, args.reviewed)
    built_pages(args)
    if problems:
        sys.exit(f"OUT OF SYNC, {len(problems)} to fix:\n- " + "\n- ".join(problems))
    print("IN SYNC: project doc copy, STATUS.md, map, results, dashboard notes and bot settings agree.")


def plain_lines(text):
    """Drop bold marks but keep the lines, for searches that span formatting."""
    return text.replace("**", "")


if __name__ == "__main__":
    main()
