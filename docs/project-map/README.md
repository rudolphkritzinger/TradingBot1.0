# Project map

The page Rudolph uses to find anything: https://claude.ai/artifact/AsSBgVf5vT5aJky3Agf33d
(slug `4fecf4ec-02e4-4f57-9dea-c182bdebbe60`, private to Rudolph).

| File | What it is |
|---|---|
| `map.json` | The history: one entry per decision, result, document or explained topic. **Edit this.** |
| `race.json` | Plain names and words for the Teams bubble. Edit when a runner joins, or at the 6 and 12 month verdicts |
| `build_map.py` | Joins `map.json` with STATUS.md and writes `data.json`. Refuses to build if something is missing |
| `data.json` | What the page loads. Generated, don't edit |
| `index.html` | The page. Only changes when the design changes |

The current step, state, blocker, Rudolph's to-do list and the tries count are read from STATUS.md. Fix them there, never here.

**Bubbles:** tested and parked ideas all live in the one **Ideas** bubble, so the map doesn't fill up (Rudolph's choice, 2026-12-24).
Their names and grades come from STATUS.md section 1b. An idea only gets its own bubble when it goes past step 4.

## Update it (Claude does this whenever STATUS.md changes)

1. Change rules, decisions and results in the project doc first, then update STATUS.md. Keep the table in section 1, the **Rudolph** list in section 6 and the tries line in their current form.
   A new idea, or a new grade, is one row in STATUS.md section 1b.
2. Add an entry to `map.json` for each new decision, result, document, or question answered in chat that Rudolph may look up
   later. Two or three plain sentences. If an old entry is no longer true, change it.
3. Run `python docs/project-map/build_map.py`. It stops if an entry has no source, a file or link id is wrong, a track is
   missing from STATUS.md, or a `results/*.md` file is not on the map.
4. Run the [sync check](../sync/README.md). It fails if the doc has a decision or result the map doesn't show.
5. Merge the docs PR, then publish `data.json` to the page: `publish_files` with the slug above, `base_version` from
   `get_artifact`, and one file, `{"as": "data.json", "path": "<repo>/docs/project-map/data.json"}`.

## Add a question to the FAQ bubble

Rudolph asked for this bubble on 2026-12-25. When they ask something they may want to look up again (how something works, why we did it, whether it
is possible), add it in the same piece of work as the answer. Skip "what's next", approvals and one-off setup steps.

1. **Is there already an entry that answers it?** Add `"faq": "<theme>"` to that entry, and `"q": "<the question>"` if its title isn't a question.
   It then shows in the FAQ and in its own section, from one text. Don't write a second copy.
2. **If not,** add an entry with `"branch": "faq"`, `"type": "topic"`, a `faq` theme, the question as `title`, two to five plain sentences as `text`,
   and `src` (the chat answer plus the file behind every number).
3. Themes: `money`, `bots`, `testing`, `other` (other strategies), `work` (how the project works).
4. If the answer can go out of date, add `"watch": "what would change it."`. The page shows it as "Could change", and `build_map.py` lists every such
   answer. Reread that list whenever a decision or result changes, and at the Monday check-in. Update the text and the `date` when the answer changes.

## Teams bubble

Rudolph asked for it on 2026-12-26: who races, who plays in which team, and where each stands. Nearly all of it is read from files, so nothing is typed twice:

| Shown | Read from |
|---|---|
| Members, the lines for "out", the chance to pass by luck | The race's lock files in `results/` |
| 2026 test | `results/2026-12-26_Four_teams_2026.json` |
| Scores, worst drop, standings, who is out by its drop | `results/paper-race-log.csv` |
| Plain names, one short text per runner, sources | `race.json` |

**Every month, after `research/paper_race_run.py` has added its lines to the log:**
1. Run `python docs/project-map/build_map.py`. The scores and the order fill in by themselves.
2. Read each runner's `text` in `race.json`. Change it if it is no longer true.
3. Merge `data.json` in the same PR as the log, then update the live page (step 5 above).

**From day 182 and day 365** the build stops until each runner in `race.json` has `"half": "in"` or `"out"`, and later `"year": "pass"` or `"missed"`. Copy
them from the verdict that `paper_race_run.py` prints. The map never works out these two itself.

**A new runner** needs its lock file listed in `race.json` under `locks`, and a name, text and sources under `runners`. A new player needs a plain name under
`players`. The build stops if something is missing.

**History:** add `"teams": true` to any entry about the teams or the race. It then also shows under "Results and decisions" in this bubble.

## Entry fields

`id` (short, unique, also the page address: `#btc-rollover`), `branch`, `type` (`decision`, `result`, `doc`, `topic`), `date`,
`title`, `text`, `src`, `rel` (ids it connects to), `tags` (extra search words). Results also need `verdict`: `pass`, `near`, `potential` or `fail` (`potential` = graded Potential in the [re-grade](../../results/2026-12-23_Three_Grades_regrade.md)).

Sources: `file:results/x.md`, `pr:14`, `doc:Decision log` (project doc), `url:https://...|Label`, or `chat:` plus the last 22
characters of the message id.

Anything about a tested or parked idea goes in branch `ideas` with `"idea": ["us500-gap-fade"]`: the idea's name in section 1b, in
lowercase with dashes (more than one is fine). Leave `idea` out for lists and general notes; a result must have it.
A strategy past step 4 gets its own branch with `"kind": "track"` and a `status_row` that matches the start of its row in STATUS.md
section 1; take it out of section 1b then.

A new bubble also needs a place in `PLACE`, an `ICON` and a colour in `index.html`; without a place, all bubbles are spread evenly, which gets crowded above six on a phone.

Each branch also has a `short` name (its bubble) and a `tiny` name (the mini map).
