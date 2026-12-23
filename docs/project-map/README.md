# Project map

The page Rudolph uses to find anything: https://claude.ai/artifact/AsSBgVf5vT5aJky3Agf33d
(slug `4fecf4ec-02e4-4f57-9dea-c182bdebbe60`, private to Rudolph).

| File | What it is |
|---|---|
| `map.json` | The history: one entry per decision, result, document or explained topic. **Edit this.** |
| `build_map.py` | Joins `map.json` with STATUS.md and writes `data.json`. Refuses to build if something is missing |
| `data.json` | What the page loads. Generated, don't edit |
| `index.html` | The page. Only changes when the design changes |

The current step, state, blocker, Rudolph's to-do list and the tries count are read from STATUS.md. Fix them there, never here.

## Update it (Claude does this whenever STATUS.md changes)

1. Change rules, decisions and results in the project doc first, then update STATUS.md. Keep the table in section 1, the **Rudolph** list in section 6 and the tries line in their current form.
2. Add an entry to `map.json` for each new decision, result, document, or question answered in chat that Rudolph may look up
   later. Two or three plain sentences. If an old entry is no longer true, change it.
3. Run `python docs/project-map/build_map.py`. It stops if an entry has no source, a file or link id is wrong, a track is
   missing from STATUS.md, or a `results/*.md` file is not on the map.
4. Run the [sync check](../sync/README.md). It fails if the doc has a decision or result the map doesn't show.
5. Merge the docs PR, then publish `data.json` to the page: `publish_files` with the slug above, `base_version` from
   `get_artifact`, and one file, `{"as": "data.json", "path": "<repo>/docs/project-map/data.json"}`.

## Entry fields

`id` (short, unique, also the page address: `#btc-rollover`), `branch`, `type` (`decision`, `result`, `doc`, `topic`), `date`,
`title`, `text`, `src`, `rel` (ids it connects to), `tags` (extra search words). Results also need `verdict`: `pass`, `near`, `potential` or `fail` (`potential` = graded Potential in the [re-grade](../../results/2026-12-23_Three_Grades_regrade.md)).

Sources: `file:results/x.md`, `pr:14`, `doc:Decision log` (project doc), `url:https://...|Label`, or `chat:` plus the last 22
characters of the message id. A new strategy gets a branch with `"kind": "track"` and a `status_row` that matches the start of its
row in STATUS.md.

Each branch also has a `short` name (its bubble) and a `tiny` name (the mini map).
