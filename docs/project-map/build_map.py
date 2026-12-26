"""Build data.json for the project map page.

    python docs/project-map/build_map.py          check and write docs/project-map/data.json
    python docs/project-map/build_map.py --check  check only

The Teams bubble comes from race.json, the race's lock files, the 2026 test and results/paper-race-log.csv, so new scores need no typing.
"Now" (step, state, what blocks it, who has to act, tries) is read from STATUS.md, so it is never typed twice.
History (decisions, results, documents, topics) comes from map.json.
Stops with an error if an entry has no source or a broken link, or if a results file is missing from the map.
"""
import csv
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BLOB = "https://github.com/rudolphkritzinger/tradingbot1.0/blob/main/"
PULL = "https://github.com/rudolphkritzinger/tradingbot1.0/pull/"
DOC = "https://claude.ai/artifact/Ne2oDvAjyoK23rnCTkcdeB"
CHAT = "https://claude.ai/code/project/chan_01NdA4BeSFYfLwJrahp326M3?thread=cmsg_01NdA4BeSFYfLwJrahp326M3"
TYPES = {"decision", "result", "doc", "topic"}
FAQ_THEMES = {"money", "bots", "testing", "other", "work"}
GRADES = {"testing", "potential", "drop", "parked"}
VERDICTS = {"pass", "near", "potential", "fail"}
RACE_LOG = ROOT / "results" / "paper-race-log.csv"
STEPS = ["Ground rules", "Idea", "Data", "Research", "Strategy spec", "Backtest", "Stress test", "Build",
         "Demo test", "Small live test"]


def section(text, start):
    """Text from the heading that starts with `start` to the next ## heading."""
    m = re.search(rf"^## {re.escape(start)}.*?$(.*?)(?=^## |\Z)", text, re.M | re.S)
    if not m:
        sys.exit(f"STATUS.md: no section starting with '## {start}'")
    return m.group(1)


def rich(text):
    """Markdown to a list of [text] or [text, url] pieces, so the page never handles raw markup."""
    text = re.sub(r"\*\*|`", "", text.strip()).replace("Rudolph's", "your")
    text = text[:1].upper() + text[1:]
    out, pos = [], 0
    for m in re.finditer(r"\[([^\]]+)\]\(([^)]+)\)", text):
        if m.start() > pos:
            out.append([text[pos:m.start()]])
        url = m.group(2)
        out.append([m.group(1), url if url.startswith("https://") else BLOB + url])
        pos = m.end()
    if pos < len(text):
        out.append([text[pos:]])
    return out


def read_status(text):
    rows = {}
    for line in section(text, "1. ").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if line.startswith("|") and len(cells) == 4 and re.search(r"\d", cells[1]):
            rows[re.sub(r"\*", "", cells[0])] = cells
    updated = re.search(r"Last updated: \*\*(\d{4}-\d\d-\d\d)", text)
    waits = section(text, "6. ")
    mine = re.search(r"\*\*Rudolph\*\*\n(.*?)(?=\n\n|\Z)", waits, re.S)
    tries = re.search(r"\*\*(\d+) settings tried\*\*", text)
    if not (updated and mine and tries):
        sys.exit("STATUS.md: 'Last updated', the Rudolph list (section 6) or the tries count is missing")
    todo = [rich(x) for x in re.findall(r"^\d+\. (.*(?:\n {2,}.*)*)", mine.group(1), re.M)]
    return rows, updated.group(1), todo, int(tries.group(1))


def slug(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def read_ideas(text, problems):
    """Every idea and its grade, from the table in STATUS.md section 1b."""
    ideas = []
    for line in section(text, "1b. ").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if not line.startswith("|") or cells[0] == "Idea" or set(line) <= set("|-: "):
            continue
        if len(cells) != 6 or cells[2].lower() not in GRADES or not re.fullmatch(r"10|[1-9]", cells[3]):
            problems.append(f"STATUS.md section 1b: needs 6 columns, a grade from {sorted(GRADES)} and a step number: {line[:80]}")
            continue
        links = [p for p in rich(cells[5]) if len(p) == 2]
        if not links:
            problems.append(f"STATUS.md section 1b: no source link for {cells[0]} (source rule)")
        for _, url in links:
            if url.startswith(BLOB) and not (ROOT / url[len(BLOB):]).exists():
                problems.append(f"STATUS.md section 1b: file not found for {cells[0]}: {url[len(BLOB):]}")
        text_ = "".join(p[0] for p in rich(cells[4])).replace("by Rudolph", "by you")
        ideas.append({"id": slug(cells[0]), "name": cells[0], "market": cells[1], "grade": cells[2].lower(),
                      "step": int(cells[3]), "text": text_, "src": links})
    return ideas


def source(ref, date, problems, where):
    kind, _, rest = ref.partition(":")
    rest, _, label = rest.partition("|")
    if kind == "file":
        if not (ROOT / rest).exists():
            problems.append(f"{where}: file not found: {rest}")
        return [label or rest.split("/")[-1], BLOB + rest]
    if kind == "pr":
        return [f"PR {rest}", PULL + rest]
    if kind == "doc":
        return ["Project doc" + (f", {rest}" if rest else ""), DOC]
    if kind == "chat":
        if not re.fullmatch(r"\w{22}", rest):
            problems.append(f"{where}: chat id should be the last 22 characters of the message id: {rest}")
        return [label or f"Chat, {int(date[8:])} {'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()[int(date[5:7]) - 1]}",
                CHAT + rest]
    if kind == "url" and rest.startswith("https://"):
        return [label or rest, rest]
    problems.append(f"{where}: unknown source: {ref}")
    return [ref, DOC]


def read_race(race, problems):
    """The Teams bubble: who races, with which players and limits, and the newest score of each from the race log."""
    load = lambda f: json.loads((ROOT / f).read_text(encoding="utf-8"))  # noqa: E731
    locks = {k: v for f in race["locks"] for k, v in load(f)["runners"].items()}
    test = load(race["test_2026"])["teams"]
    log = {}
    if RACE_LOG.exists():
        with RACE_LOG.open(newline="") as f:
            for row in csv.DictReader(f):
                log.setdefault(row["runner"], []).append(row)
    if set(locks) != set(race["runners"]):
        problems.append(f"race.json: runners differ from the lock files: {sorted(set(locks) ^ set(race['runners']))}")
    if log and set(log) != set(locks):
        problems.append(f"race log: runners differ from the lock files: {sorted(set(log) ^ set(locks))}")
    out = []
    for key, words in race["runners"].items():
        lock = locks.get(key)
        if not lock:
            continue
        players = words.get("players") or lock["members"]
        for p in players:
            if p not in race["players"]:
                problems.append(f"race.json: no plain name for player '{p}' of {key}")
        r = {"id": "race-" + slug(key), "key": key, "name": words["name"], "text": words["text"], "players": players,
             "out_half": round(lock["out_at_six_months_below_pct"], 1), "out_drop": round(lock["out_at_any_time_drop_pct"], 1),
             "luck": int(lock["passes_pct"]["no_edge"] + .5),
             "src": [source(s, "2026-12-26", problems, f"race.json, {key}") for s in words["src"]]
             + [source("file:docs/paper-race.md", "2026-12-26", problems, "race.json")]}
        if key in test:
            t = test[key]
            r["test"] = {"passed": t["passed"], "total": round(t["locked_size_total_pct"], 1), "drop": round(t["locked_size_drop_pct"], 1),
                         "growth": round(t["growth_pct"], 1), "bot": round(t["bot"], 1)}
        weeks = sorted(log.get(key, []), key=lambda w: w["week_to"])
        state = "waiting"
        if weeks:
            now, gain = weeks[-1], [1 + float(w["total_pct"]) / 100 for w in weeks]
            days = int(now["days"])
            r["score"] = {"to": now["week_to"], "days": days, "total": round(float(now["total_pct"]), 1), "drop": round(float(now["worst_drop_pct"]), 1),
                          "month": round(100 * (gain[-1] / (gain[-5] if len(gain) > 4 else 1) - 1), 1)}
            state = "racing"
            for day, field, good in ((182, "half", ("in", "out")), (365, "year", ("pass", "missed"))):      # only the race program can tell
                if days >= day and state == "racing" and words.get("half") != "out" and words.get(field) not in good:
                    problems.append(f"race.json: {key} is past day {day}, so it needs \"{field}\": one of {good}, from the verdict that paper_race_run.py prints")
            if words.get("half") == "out" or float(now["worst_drop_pct"]) > lock["out_at_any_time_drop_pct"]:
                state = "out"
            elif words.get("year"):
                state = {"pass": "passed", "missed": "missed"}[words["year"]]
        r["state"] = state
        out.append(r)
    ids = {r["key"]: r["id"] for r in out}
    names = {k: {"name": n, "text": t} for k, (n, t) in race["players"].items()}
    return {"start": race["start"], "first_scores": race["first_scores"], "ends": race["ends"], "runners": out, "players": names,
            "teams": [ids[k] for k in race["teams"] if k in ids], "to": max((r["score"]["to"] for r in out if "score" in r), default=None),
            "src": [source(s, "2026-12-26", problems, "race.json") for s in ["file:docs/paper-race.md"] + (["file:" + race["log"]] if log and RACE_LOG == ROOT / race["log"] else [])]}


def main():
    status = (ROOT / "STATUS.md").read_text(encoding="utf-8")
    data = json.loads((HERE / "map.json").read_text(encoding="utf-8"))
    rows, updated, todo, tries = read_status(status)
    problems, items = [], []
    branch_ids = {b["id"] for b in data["branches"]}
    ideas = read_ideas(status, problems)
    idea_ids = [i["id"] for i in ideas]
    race = read_race(json.loads((HERE / "race.json").read_text(encoding="utf-8")), problems)
    ids = [i["id"] for i in data["items"]]
    every = ids + list(branch_ids) + idea_ids + [r["id"] for r in race["runners"]]
    for i in {x for x in every if every.count(x) > 1}:
        problems.append(f"id used twice: {i}")

    branches = []
    for b in data["branches"]:
        b = dict(b)
        prefix = b.pop("status_row", None)
        if b["kind"] == "track":
            hit = [c for name, c in rows.items() if prefix and name.startswith(prefix)]
            if len(hit) != 1:
                problems.append(f"track {b['id']}: {len(hit)} rows in STATUS.md section 1 start with '{prefix}'")
                continue
            _, step, state, blocking = hit[0]
            b.update(step=int(re.search(r"\d+", step).group()), stopped="stopped" in step.lower(),
                     state=rich(state), blocking=rich(blocking))
        branches.append(b)
    tracks = [b["status_row"] for b in data["branches"] if b["kind"] == "track"]
    for name, (_, step, *_) in rows.items():
        if "stopped" not in step.lower() and int(re.search(r"\d+", step).group()) >= 5 and not name.startswith(tuple(tracks)):
            problems.append(f"'{name}' is past step 4, so it needs its own bubble: add a track to map.json (README.md)")

    for i in data["items"]:
        where = f"item {i.get('id')}"
        for key in ("id", "branch", "type", "date", "title", "text"):
            if not i.get(key):
                problems.append(f"{where}: no {key}")
        if i.get("branch") not in branch_ids:
            problems.append(f"{where}: unknown branch. Tested and parked ideas go in branch 'ideas' (README.md)")
        for x in i.get("idea", []):
            if x not in idea_ids:
                problems.append(f"{where}: no idea '{x}' in STATUS.md section 1b")
        if i.get("branch") == "ideas" and i.get("type") == "result" and "idea" not in i:
            problems.append(f"{where}: a result needs \"idea\": the idea it belongs to")
        if i.get("type") not in TYPES:
            problems.append(f"{where}: type must be one of {sorted(TYPES)}")
        if i.get("type") == "result" and i.get("verdict") not in VERDICTS:
            problems.append(f"{where}: a result needs a verdict: {sorted(VERDICTS)}")
        if i.get("branch") == "faq" and i.get("type") != "topic":
            problems.append(f"{where}: entries in branch 'faq' have type 'topic'")
        if ("faq" in i or i.get("branch") == "faq") and i.get("faq") not in FAQ_THEMES:
            problems.append(f"{where}: faq must be one of {sorted(FAQ_THEMES)}")
        if not i.get("src"):
            problems.append(f"{where}: no source (source rule)")
        for r in i.get("rel", []):
            if r not in ids:
                problems.append(f"{where}: linked to unknown id {r}")
        items.append({**i, "src": [source(s, i["date"], problems, where) for s in i.get("src", [])]})

    cited = json.dumps(data["items"])
    for f in sorted((ROOT / "results").glob("20*.md")):
        if f"results/{f.name}" not in cited:
            problems.append(f"results/{f.name} is not on the map: add an entry to map.json")

    if problems:
        sys.exit("Project map NOT built:\n- " + "\n- ".join(problems))
    newest = max([updated] + [i["date"] for i in data["items"]] + [race["to"] or ""])
    out = {"updated": newest, "steps": STEPS, "todo": todo, "tries": tries, "branches": branches,
           "ideas": ideas, "race": race, "items": items}
    if "--check" not in sys.argv:
        (HERE / "data.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"OK: {len(branches)} branches, {len(ideas)} ideas, {len(items)} entries, updated {newest}")
    aging = [i for i in items if i.get("watch")]
    if aging:
        print("FAQ answers that can go out of date, reread them:")
        for i in aging:
            print(f"- {i['id']} ({i['date']}): {i['watch']}")


if __name__ == "__main__":
    main()
