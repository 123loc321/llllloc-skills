# llllloc note: recipes and traps

Read when a task builds a table, writes table values, embeds a YouTube video, opens a page for him, or hits an API error. Linked from SKILL.md.

## RECIPES
- **Read-back proof.** After every write: `read_doc` (or `read_database`) and check the exact text or values are there. Report "checked, saved" with what was found.
- **A new table.** SiYuan has no API for "make a table". Append a block with `dataType: dom` holding `<div data-type="NodeAttributeView" data-av-id="<new id>" data-av-type="table"></div>`, call `/api/av/renderAttributeView` with `id`, `blockID` and `createIfNotExist: true`, then `/api/av/addAttributeViewKey` per column (types `text`, `number`, `date`, `select`, `mSelect`, `checkbox`). An id is `YYYYMMDDHHMMSS-` plus 7 lowercase letters or digits.
- **Table values.** `add_database_row` writes text, number, date (`YYYY-MM-DD`), select and checkbox. Select and multi-select are both stored in `mSelect` (the `select` field is ignored, tested). Relation, rollup and editing an existing row are not built yet: say so.
- **A YouTube video in a note.** Insert `<iframe ... src="https://www.youtube.com/embed/<id>" ...></iframe>` as Markdown (the add-on's sandbox line in its `index.js`). When he pastes a link himself, the add-on does it.
- **Open a page for him,** when he asks or a step needs his eyes: `open "siyuan://blocks/<id>"`.

## TRAPS (tested 8 Nov 2026)
- The SQL index lags writes. The connector flushes first (`/api/sqlite/flushTransaction`). A direct SQL read right after a write must flush too.
- `createDocWithMd` answers "document metadata is not ready" when the parent page does not exist yet (and sometimes just after a new page). The connector makes missing parents first and retries; a direct API call must do the same.
- A page he has open (like `*_To do/All to-dos`) keeps its old embed results: a new `- [ ]` to-do does not show, even after `open siyuan://blocks/<id>` (10 Nov 2026). After saving a to-do, reload that page: `/api/ui/reloadProtyle` with `{"id":"<page id>"}` (the field is `id`, not `rootID`), then check the embed block's `content` holds the new line.
- SQL text in `search` is one SELECT only. Ids are checked against the id pattern.
- `updateBlock` replaces the whole block: custom-* attributes and `fold="1"` are lost unless the new markdown carries them as an IAL, e.g. `- {: custom-q-id="Q2" fold="1"}[ ] text`. The block id and child ids are kept (tested 18 Nov 2026). A tick by hand keeps them.

## A NEW PAGE SYSTEM (18 Nov 2026, his 4 notes in 30 minutes)
Before the first version, list his patterns that fit and use them: one page per day (Inbox), cards on every page with sub pages, Claude's own pages inside `0_Claude`, finished lines leave the page at once.
