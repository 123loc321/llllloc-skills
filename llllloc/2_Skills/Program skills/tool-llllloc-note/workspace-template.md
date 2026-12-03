# llllloc note: the workspace template

His words, 9 Nov 2026: "save the folder structure in this current workplace for future workspace ... a new workspace called life ... it should follow similar structure to this." Built first in the workspace `creative`. Read this before making any new workspace. Linked from SKILL.md.

## The shape (same in every workspace)
```
*_Inbox            first: quick captures, one page per day /YYYY-MM-DD; daily notes are these pages
*_To do            second: one page "All to-dos", live lists of every to-do in the workspace
1_<Area>           numbered areas, one notebook each, two levels deep, never deeper
  0 Ideas            his own ideas for future tasks, first in every area (10 Nov 2026)
  1 Fundamentals     theory, the why
  2 How-to           step recipes
  3 Tools            one page per app or product, its notes under it
  4 References       saved examples, looks, pictures
  5 Resources        sites, files, presets, shops, lists
2_<Area> … 9_<Area>
_DELETE            last: set-aside pages, one page per day /YYYY-MM-DD
```
- Areas are his, named by him, numbered in his order. Ten at most (Johnny Decimal).
- The six sections (0 Ideas to 5 Resources) are the default. A workspace may rename them once, when it is made, if he asks; then they are the same in all its areas.
- One note per idea, the title says the answer. A video note gets its `transcript` sub page and a 4-second GIF card picture. A to-do is a `- [ ]` line under a `## To do` heading in its own note.
- Every section page, and every folder page that holds notes, shows its notes as gallery cards (cover = the note's first picture).

## The two workspaces
| Workspace | Folder | Areas |
|---|---|---|
| creative | `~/Desktop/MY STUFF/Note/creative` | 1_Design, 2_Motion, 3_Edit, 4_Color, 5_Sound, 6_3D, 7_AI, 8_Content writing |
| life (planned 9 Nov 2026) | `~/Desktop/MY STUFF/Note/life` | his list: to buy, travel, health, gym, cooking recipes, etc. Numbers and names to confirm with him |

## Build a new workspace (checklist)
```
- [ ] 1 Folder made in ~/Desktop/MY STUFF/Note/<name> through the app (his HIS RULES line, 8 Nov 2026)
- [ ] 2 Notebooks: *_Inbox, *_To do, numbered areas, _DELETE; order set (changeSortNotebook)
- [ ] 3 Six section pages in every area, 0 Ideas first, in order (changeSort)
- [ ] 4 A gallery on every section page (gallery(page) in the connector)
- [ ] 5 *_Inbox notebook conf: dailyNoteSavePath = /{{now | date "2006-01-02"}}
- [ ] 6 *_To do/All to-dos with the two SQL embeds (Open, Done last 50), breadcrumb attributes on
- [ ] 7 The connector knows the workspace (below), smoke test and library check pass
- [ ] 8 Read back: notebook order, one section page, one gallery, the to-do page
```
After each check that fails: fix it, then run the check again.

The recipes for steps 4 and 6 are the same API calls as in the creative build: see SKILL.md THE WORKSPACE MAP and `recipes.md`. The two SQL embeds, with this workspace's notebook ids:
- Open: `{{SELECT * FROM blocks WHERE type = 'i' AND subtype = 't' AND parent_id IN (SELECT id FROM blocks WHERE type = 'l' AND parent_id IN (SELECT id FROM blocks WHERE type = 'h' AND content = 'To do')) AND box NOT IN ('<inbox>', '<_DELETE>', '<to do>') AND markdown LIKE '%[ ]%' ORDER BY created}}`
- Done: the same with `(markdown LIKE '%[x]%' OR markdown LIKE '%[X]%') ORDER BY updated DESC LIMIT 50`.

## The connector and a second workspace (open question, 9 Nov 2026)
The connector reads the last entry of `~/.config/siyuan/workspace.json`, talks to port 6806, and keeps one `inbox_notebook` id in its `config.json`. So it serves one workspace at a time. Before life is made, decide with him and test:
- which workspace the quick box `llllloc inbox:` saves to (one Inbox for both, or `llllloc life:` for life),
- whether both workspaces stay open at once (each window runs its own engine and port) or he switches,
- `config.json` per workspace: `inbox_notebook` keyed by workspace folder.
Nothing about this is tested yet.
