# Sync check

Keeps the project doc, STATUS.md, the project map, the results files, the dashboard and the bot settings telling the same
story. Which source is the home of which fact: [STATUS.md, section 4c](../../STATUS.md).

| File | What it is |
|---|---|
| `check_sync.py` | The check. Lists every mismatch and fails if there is one |
| `project-doc-copy.md` | A copy of the [project doc](https://claude.ai/artifact/Ne2oDvAjyoK23rnCTkcdeB), only for checking. Never edit it |
| `doc_log.json` | Links every row of the doc's decision log and results log to the map |

GitHub runs the check on every PR, but it can't open the project doc, so there it uses the copy. Claude has to refresh the copy.

## Before every push

**A failed check on GitHub sends Rudolph an email,** even if the next push fixes it a minute later. So never push to find out. In a fresh clone, run this once:

`git config core.hooksPath .githooks`

After that, git runs the check before each push and refuses the push if something doesn't match or isn't committed.

## Run it in full (Claude does this after every update and at the Monday check-in)

1. Change a fact **in its home first**, then in the places that copy it.
2. Export the project doc as markdown (`Claude_Docs export`, doc `af3b89eb-de54-47a3-b54a-829f8f5c4f24`, tab `ca9cdb04-3d11`).
3. Get the sha256 of the live map's `data.json` (`list_files`, slug `4fecf4ec-02e4-4f57-9dea-c182bdebbe60`) and of the live
   dashboard's `index.html` (slug `5c7a0a2e-7abc-4a04-812e-5e9ab9f4e8e0`).
4. `python docs/sync/check_sync.py --doc <export.md> --live-map <sha> --live-dashboard <sha>`
5. Fix each line it prints:
   - **Row not linked to the map:** add or pick the map entry, then add the start of the row to `doc_log.json`.
   - **Row new or changed:** reread the map entries it names, correct them, then run again with `--reviewed`.
   - **Doc and STATUS.md differ:** correct the copy, not the home. If the home is wrong, that is a decision for Rudolph.
   - **Live page differs:** publish the file the repo builds.
6. Commit the copy, `doc_log.json` and `data.json` with the change. Tell Rudolph about any mismatch in a rule, limit or number.
